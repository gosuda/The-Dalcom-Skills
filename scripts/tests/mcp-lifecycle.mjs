import assert from "node:assert/strict";
import { execFile, execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import {
  copyFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { setTimeout as pause } from "node:timers/promises";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const run = promisify(execFile);
const handshake = fileURLToPath(new URL("../check-mcp-handshake.mjs", import.meta.url));

function sandbox(t) {
  const dir = mkdtempSync(join(tmpdir(), "probe-test-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return dir;
}

async function waitFor(check) {
  const deadline = Date.now() + 45000;
  while (!check()) {
    if (Date.now() > deadline) assert.fail("Timed out waiting for " + check.name);
    await pause(10);
  }
}

function processes(dir) {
  return execFileSync("ps", ["-axww", "-o", "pid=,args="], { encoding: "utf8" })
    .split("\n").filter((line) => line.includes(dir) && /mock-server\.mjs|pipe-holder\.cjs|\/npx /.test(line))
    .map((line) => Number.parseInt(line.trimStart(), 10));
}

function cleanup(dir) {
  for (const pid of processes(dir)) {
    try {
      process.kill(pid, "SIGKILL");
    } catch (error) {
      if (error.code !== "ESRCH") throw error;
    }
  }
}

for (const [signal, code, setup] of [["SIGTERM", 143, true], ["SIGTERM", 143], ["SIGINT", 130]]) {
  test(`self-test handles ${signal} during ${setup ? "setup" : "a hanging probe"}`, async (t) => {
    const dir = sandbox(t);
    const child = spawn(process.execPath, [handshake, "--self-test"], {
      env: { ...process.env, TMPDIR: dir, NODE_DISABLE_COMPILE_CACHE: "1" },
      stdio: "inherit",
    });
    const exited = once(child, "exit");
    const timer = setTimeout(() => child.kill("SIGKILL"), 50000);
    try {
      let pids = [];
      await waitFor(function fixturesReady() {
        assert.equal(child.exitCode, null, "self-test exited before fixture startup");
        const suite = readdirSync(dir).find((file) => file.startsWith("mcp-handshake-self-test-"));
        if (!suite) return false;
        if (setup) return true;
        const files = ["wrapper-hang.pid", "descendant-hang.pid"].map((name) => join(dir, suite, name));
        if (!files.every(existsSync)) return false;
        pids = files.map((path) => Number(readFileSync(path, "utf8")));
        return pids.every((pid) => pid > 1);
      });
      if (!setup) assert.deepEqual(processes(dir).sort(), pids.sort());
      child.kill(signal);
      if (!setup) {
        await pause(30);
        child.kill(signal);
      }
      assert.deepEqual(await exited, [code, null]);
      assert.deepEqual(processes(dir), []);
      assert.deepEqual(readdirSync(dir), []);
    } finally {
      clearTimeout(timer);
      child.kill("SIGKILL");
      await exited;
      cleanup(dir);
    }
  });
}

for (const mode of ["interrupt", "timeout", "npx"]) {
  test(`${mode} closes inherited pipes and only terminates owned processes`, async (t) => {
    const dir = sandbox(t);
    const ready = join(dir, "ready");
    const fixture = join(dir, mode === "npx" ? "npx" : "pipe-holder.cjs");
    writeFileSync(fixture, `#!/usr/bin/env node
      const { spawn } = require("node:child_process");
      process.on("SIGTERM", () => {});
      if (process.argv[2] === "worker") {
        require("node:fs").writeFileSync(process.env.READY, String(process.pid));
      } else {
        spawn(process.execPath, [__filename, "worker"], {
          detached: process.env.DETACHED === "yes", stdio: "inherit",
        });
      }
      setTimeout(() => process.exit(1), 30000);
    `, { mode: 0o755 });
    const manifest = join(dir, "mcp.json");
    writeFileSync(manifest, JSON.stringify({
      mcpServers: { local: { command: process.execPath, args: [fixture] } },
    }));
    const args = mode === "npx" ? ["--self-test"] :
      ["--mcp-file", manifest, "--timeout", mode === "timeout" ? "10000" : "30000"];
    const child = spawn(process.execPath, [handshake, ...args], {
      env: {
        ...process.env, TMPDIR: dir, NODE_DISABLE_COMPILE_CACHE: "1",
        PATH: dir + ":" + process.env.PATH, READY: ready, DETACHED: mode === "npx" ? "no" : "yes",
      },
      stdio: "inherit",
    });
    const exited = once(child, "exit");
    let timer;
    try {
      await waitFor(function workerReady() {
        assert.equal(child.exitCode, null, "probe exited before worker startup");
        return existsSync(ready) && Number(readFileSync(ready, "utf8")) > 1;
      });
      const worker = Number(readFileSync(ready, "utf8"));
      assert(processes(dir).includes(worker));
      if (mode !== "timeout") child.kill(mode === "npx" ? "SIGTERM" : "SIGINT");
      timer = setTimeout(() => child.kill("SIGKILL"), mode === "timeout" ? 15000 : 5000);
      const expected = { interrupt: 130, timeout: 1, npx: 143 };
      assert.deepEqual(await exited, [expected[mode], null]);
      assert.deepEqual(processes(dir), mode === "npx" ? [] : [worker]);
      assert(!readdirSync(dir).some((name) => name.startsWith("mcp-handshake-")));
    } finally {
      clearTimeout(timer);
      child.kill("SIGKILL");
      await exited;
      cleanup(dir);
    }
  });
}

test("manifest errors exclude unstarted probes and timer overflow is a usage error", async (t) => {
  const root = sandbox(t);
  const scripts = join(root, "scripts");
  mkdirSync(scripts);
  for (const file of ["check-mcp-handshake.mjs", "plugin-surfaces.mjs"]) {
    copyFileSync(new URL("../" + file, import.meta.url), join(scripts, file));
  }
  const cli = join(scripts, "check-mcp-handshake.mjs");
  const started = join(root, "started");
  const peer = {
    command: process.execPath,
    args: ["-e", `
      require("node:fs").writeFileSync(process.argv[1], "started");
      process.stdin.once("data", () => console.log(JSON.stringify({
        jsonrpc: "2.0", id: 1,
        result: { protocolVersion: "2024-11-05", capabilities: {}, serverInfo: { name: "local", version: "1" } }
      })));
    `, started],
  };
  const manifests = {
    good: { mcpServers: { local: peer } },
    empty: { mcpServers: {} },
    malformed: {},
  };
  const entries = Object.entries(manifests).map(([id, doc], index) => {
    const directory = "plugins/" + id;
    mkdirSync(join(root, directory), { recursive: true });
    writeFileSync(join(root, directory, "mcp.json"), JSON.stringify(doc));
    return { id, directory, index: index + 1 };
  });
  mkdirSync(join(root, "catalog"));
  writeFileSync(join(root, "catalog/plugins.json"), JSON.stringify({
    schema: "odin-plugin-catalog/v1", releaseVersion: "1.0.0", entries,
  }));
  const good = join(root, "plugins/good/mcp.json");
  const single = ["--mcp-file", good, "--timeout"];
  await assert.rejects(run(process.execPath, [cli, ...single, "2147483648"]), { code: 2 });
  assert(!existsSync(started));
  await run(process.execPath, [cli, ...single, "2147483647"], { timeout: 30000 });
  assert(existsSync(started));
  const failure = async (args, probes, errors) => {
    await assert.rejects(run(process.execPath, [cli, ...args]), (error) => {
      assert.equal(error.code, 1);
      assert.match(error.stderr, new RegExp(probes + " MCP handshake probe"));
      assert.match(error.stderr, new RegExp(errors + " manifest error"));
      return true;
    });
  };
  await failure([], "0/1", 2);
  await failure(["--mcp-file", join(root, "plugins/empty/mcp.json")], "0/0", 1);
  writeFileSync(good, JSON.stringify({ mcpServers: { missingCommand: { args: [] } } }));
  await failure(["--mcp-file", good], "0/0", 1);
  writeFileSync(good, JSON.stringify({ mcpServers: { failed: { command: process.execPath, args: ["-e", "process.exit(9)"] } } }));
  await failure(["--mcp-file", good], "1/1", 0);
});
