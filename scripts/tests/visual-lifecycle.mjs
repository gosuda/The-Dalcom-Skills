import assert from "node:assert/strict";
import { execFile, execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import {
  existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync,
} from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { setTimeout as pause } from "node:timers/promises";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const run = promisify(execFile);
const visual = fileURLToPath(new URL(
  "../../plugins/dstack-core/skills/brainstorm/scripts/visual-probe-server.js", import.meta.url,
));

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
    .split("\n").filter((line) => line.includes(dir) && /mock-server\.mjs|visual-probe-server\.js/.test(line))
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

test("two launchers share one reachable server per root", async (t) => {
  const dir = sandbox(t);
  const root = join(dir, "shared");
  const other = join(dir, "other");
  const env = {
    ...process.env, DSTACK_VISUAL_PROBE_IDLE_TIMEOUT_MS: "60000", DSTACK_VISUAL_PROBE_LIFECYCLE_CHECK_MS: "100",
  };
  const invoke = async (action, target, ...args) => {
    const { stdout } = await run(process.execPath, [visual, action, "--root", target, ...args], { env, timeout: 30000 });
    return JSON.parse(stdout);
  };
  const start = (target, ...args) => invoke("start", target, "--owner-pid", String(process.pid), ...args);
  const barrier = join(dir, "barrier.mjs");
  writeFileSync(barrier, `
    import {existsSync, writeFileSync} from "node:fs";
    import {setTimeout as pause} from "node:timers/promises";
    if (process.argv[2] === process.env.HOLD) {
      writeFileSync(process.env.READY, "");
      while (!existsSync(process.env.GO)) await pause(10);
    }
  `);
  const go = join(dir, "go");
  const ready = [join(dir, "one"), join(dir, "two")];
  const callers = ready.map((file) => run(process.execPath,
    ["--import", barrier, visual, "start", "--root", root, "--owner-pid", String(process.pid)],
    { env: { ...env, HOLD: "start", READY: file, GO: go }, timeout: 50000 }));
  try {
    await waitFor(function barrierReady() { return ready.every(existsSync); });
    writeFileSync(go, "");
    const [one, two] = (await Promise.all(callers)).map(({ stdout }) => JSON.parse(stdout));
    assert.equal(one.url, two.url);
    assert.equal(one.pid, two.pid);
    assert.deepEqual(processes(root), [one.pid]);
    assert.equal((await fetch(one.url)).status, 200);
    const separate = await start(other);
    assert.notEqual(separate.pid, one.pid);
    assert.equal((await fetch(separate.url)).status, 200);
    const infoFile = join(root, "state/display-info.json");
    for (const record of ["{", JSON.stringify({ ...one, status: "running", pid: separate.pid })]) {
      writeFileSync(infoFile, record);
      assert.equal((await invoke("status", root)).status, "stopped");
    }
    await invoke("stop", root);
    assert.deepEqual(processes(root), []);
    assert.equal((await invoke("status", other)).pid, separate.pid);
    await invoke("stop", other);
    assert.deepEqual(processes(other), []);
    const reused = join(dir, "reused");
    const claim = join(reused, "state/server-owner");
    mkdirSync(claim, { recursive: true });
    writeFileSync(join(claim, String(process.pid)), "");
    const replacement = await start(reused);
    assert.notEqual(replacement.pid, process.pid);
    assert.equal((await fetch(replacement.url)).status, 200);
    await invoke("stop", reused);
    const blocker = createServer().listen(0, "127.0.0.1");
    await once(blocker, "listening");
    try {
      await assert.rejects(start(root, "--port", String(blocker.address().port)), { code: 1 });
    } finally {
      blocker.close();
    }
    const held = join(dir, "held");
    const release = join(dir, "release");
    const launcher = spawn(process.execPath, [visual, "start", "--root", root], {
      env: { ...env, NODE_OPTIONS: "--import=" + barrier, HOLD: "serve", READY: held, GO: release },
    });
    const exited = once(launcher, "exit");
    await waitFor(function childStarted() { return existsSync(held); });
    launcher.kill("SIGKILL");
    await exited;
    writeFileSync(release, "");
    await waitFor(function childGone() { return processes(root).length === 0; });
    writeFileSync(infoFile, "{");
    const restarted = await start(root);
    assert.equal((await fetch(restarted.url)).status, 200);
    await invoke("stop", root);
  } finally {
    cleanup(dir);
    await Promise.allSettled(callers);
  }
});
