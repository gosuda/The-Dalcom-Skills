#!/usr/bin/env node
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { once } from "node:events";
import {
  chmodSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  realpathSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { ROOT, loadCatalog } from "./plugin-surfaces.mjs";

const DEFAULT_TIMEOUT_MS = 60000;
const SEMVER_PIN_RE =
  /^(?:@[a-z0-9._-]+\/)?[a-z0-9._-]+@\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$/i;
const NPX_VALUE_FLAGS = new Set([
  "-c",
  "--call",
  "--shell",
  "--userconfig",
  "--cache",
  "--registry",
]);
const INITIALIZE_REQUEST = `${JSON.stringify({
  jsonrpc: "2.0",
  id: 1,
  method: "initialize",
  params: {
    protocolVersion: "2024-11-05",
    capabilities: {},
    clientInfo: { name: "dstack-mcp-handshake", version: "1.0.0" },
  },
})}\n`;
const cancellation = new AbortController();
const { signal } = cancellation;

function usage() {
  process.stderr.write(
    "usage: node scripts/check-mcp-handshake.mjs [--timeout <ms>] [--mcp-file <path>] | --self-test\n",
  );
  process.exit(2);
}

function isPlainObject(value) {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function formatStderr(stderrTail) {
  const trimmed = stderrTail.trim();
  return trimmed ? `\nstderr:\n${trimmed}` : "";
}

function extractNpxPackages(args) {
  const explicitPackages = [];
  let positionalPackage = null;
  for (let i = 0; i < args.length; i += 1) {
    const arg = args[i];
    if (arg === "--") break;
    if (arg === "-p" || arg === "--package") {
      if (i + 1 >= args.length) {
        throw new Error(`npx flag ${arg} is missing a package specifier`);
      }
      explicitPackages.push(args[i + 1]);
      i += 1;
      continue;
    }
    if (arg.startsWith("--package=")) {
      const spec = arg.slice("--package=".length);
      if (!spec) throw new Error("npx --package= requires a non-empty specifier");
      explicitPackages.push(spec);
      continue;
    }
    if (NPX_VALUE_FLAGS.has(arg)) {
      i += 1;
      continue;
    }
    if (arg.startsWith("-")) continue;
    if (explicitPackages.length === 0 && positionalPackage === null) {
      positionalPackage = arg;
    }
  }
  if (explicitPackages.length > 0) return explicitPackages;
  if (positionalPackage !== null) return [positionalPackage];
  throw new Error("npx invocation does not specify a package");
}

export function validateServerConfig(label, config) {
  if (!isPlainObject(config)) {
    throw new Error(`${label}: server entry must be an object`);
  }
  if (typeof config.command !== "string" || config.command.length === 0) {
    throw new Error(`${label}: command must be a non-empty string`);
  }
  if (!Array.isArray(config.args) || !config.args.every((a) => typeof a === "string")) {
    throw new Error(`${label}: args must be an array of strings`);
  }
  if (config.env !== undefined) {
    if (
      !isPlainObject(config.env) ||
      !Object.values(config.env).every((v) => typeof v === "string")
    ) {
      throw new Error(`${label}: env must map keys to strings`);
    }
  }
  const cmdName = basename(config.command);
  if (cmdName === "npx" || cmdName === "npx.cmd") {
    let packages;
    try {
      packages = extractNpxPackages(config.args);
    } catch (err) {
      throw new Error(`${label}: ${err.message}`);
    }
    for (const pkg of packages) {
      if (!SEMVER_PIN_RE.test(pkg)) {
        throw new Error(`${label}: npx package ${JSON.stringify(pkg)} must be pinned to an exact semver version`);
      }
    }
  }
}

function drainMessages(bufferRef) {
  const messages = [];
  while (bufferRef.buf.length > 0) {
    const head = bufferRef.buf
      .subarray(0, Math.min(bufferRef.buf.length, 512))
      .toString("utf8");
    const framedStart =
      /^(?:\r?\n)*(?:[A-Za-z0-9-]+:[^\r\n]*\r\n)*Content-Length:/i.test(head) ||
      /^(?:\r?\n)*Content-Type:[^\r\n]*\r\n/i.test(head);
    if (framedStart) {
      const sepIdx = bufferRef.buf.indexOf("\r\n\r\n");
      if (sepIdx === -1) break;
      const headerText = bufferRef.buf.subarray(0, sepIdx).toString("utf8");
      const match = /Content-Length:\s*(\d+)/i.exec(headerText);
      if (!match) throw new Error(`malformed Content-Length header: ${headerText}`);
      const contentLength = Number.parseInt(match[1], 10);
      const bodyStart = sepIdx + 4;
      if (bufferRef.buf.length < bodyStart + contentLength) break;
      const payload = bufferRef.buf
        .subarray(bodyStart, bodyStart + contentLength)
        .toString("utf8");
      bufferRef.buf = bufferRef.buf.subarray(bodyStart + contentLength);
      messages.push(JSON.parse(payload));
      continue;
    }
    const nlIdx = bufferRef.buf.indexOf(0x0a);
    if (nlIdx === -1) break;
    const line = bufferRef.buf
      .subarray(0, nlIdx)
      .toString("utf8")
      .replace(/\r$/, "")
      .trim();
    bufferRef.buf = bufferRef.buf.subarray(nlIdx + 1);
    if (!line.startsWith("{")) continue;
    try {
      messages.push(JSON.parse(line));
    } catch {
    }
  }
  return messages;
}

function readProcStateAndGroup(pid) {
  try {
    const stat = readFileSync(`/proc/${pid}/stat`, "utf8");
    const closeParen = stat.lastIndexOf(")");
    if (closeParen === -1) return null;
    const fields = stat.slice(closeParen + 2).trim().split(/\s+/);
    if (fields.length < 3) return null;
    return { state: fields[0], pgrp: Number.parseInt(fields[2], 10) };
  } catch {
    return null;
  }
}

function isPidAlive(pid) {
  const canSignal = () => {
    try {
      process.kill(pid, 0);
      return true;
    } catch (err) {
      return err?.code !== "ESRCH";
    }
  };
  if (!canSignal()) return false;
  const info = readProcStateAndGroup(pid);
  if (info === null) {
    return canSignal();
  }
  return info.state !== "Z" && info.state !== "X";
}

function isGroupAlive(pgid) {
  try {
    process.kill(-pgid, 0);
  } catch (err) {
    return err?.code !== "ESRCH";
  }
  try {
    if (!existsSync("/proc/self/stat")) return true;
    const entries = readdirSync("/proc");
    for (const entry of entries) {
      if (!/^\d+$/.test(entry)) continue;
      const info = readProcStateAndGroup(entry);
      if (info === null || info.pgrp !== pgid) continue;
      if (info.state !== "Z" && info.state !== "X") {
        return true;
      }
    }
    return false;
  } catch {
    return true;
  }
}

async function waitUntil(predicate, child, timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  while (!predicate() && Date.now() < deadline) {
    await new Promise((resolveStep) => {
      let stepTimer;
      const wake = () => {
        clearTimeout(stepTimer);
        child.off("exit", wake);
        resolveStep();
      };
      if (child.exitCode === null && child.signalCode === null) {
        child.once("exit", wake);
      }
      stepTimer = setTimeout(wake, 20);
    });
  }
}

async function terminateProcessTree(child) {
  child.stdin.destroy();
  child.stdout.destroy();
  child.stderr.destroy();
  const pid = child.pid;
  if (!Number.isInteger(pid) || pid <= 0) return;
  if (process.platform === "win32") {
    spawnSync("taskkill", ["/PID", String(pid), "/T", "/F"], { stdio: "ignore" });
    if (child.exitCode === null && child.signalCode === null) {
      await waitUntil(() => child.exitCode !== null || child.signalCode !== null, child, 2000);
    }
    return;
  }
  const isTreeGone = () =>
    (child.exitCode !== null || child.signalCode !== null) && !isGroupAlive(pid);
  if (isTreeGone()) return;
  const signalTree = (signal) => {
    try {
      process.kill(-pid, signal);
    } catch {
    }
    if (child.exitCode === null && child.signalCode === null) {
      try {
        child.kill(signal);
      } catch {
      }
    }
  };
  signalTree("SIGTERM");
  await waitUntil(isTreeGone, child, 300);
  if (!isTreeGone()) {
    signalTree("SIGKILL");
    await waitUntil(isTreeGone, child, 2000);
  }
}

export async function probeServer(label, config, timeoutMs = DEFAULT_TIMEOUT_MS) {
  validateServerConfig(label, config);
  return probeValidatedServer(label, config, timeoutMs);
}

async function probeValidatedServer(label, config, timeoutMs) {
  signal.throwIfAborted();
  const sandboxDir = mkdtempSync(join(tmpdir(), "mcp-handshake-"));
  let child;
  try {
    const cacheDir = join(sandboxDir, "cache");
    const workDir = join(sandboxDir, "work");
    mkdirSync(cacheDir);
    mkdirSync(workDir);
    child = spawn(config.command, config.args, {
      cwd: workDir,
      detached: process.platform !== "win32",
      stdio: ["pipe", "pipe", "pipe"],
      env: {
        ...process.env,
        ...(config.env ?? {}),
        npm_config_cache: cacheDir,
        NPM_CONFIG_CACHE: cacheDir,
        XDG_CACHE_HOME: cacheDir,
      },
    });
    const bufferRef = { buf: Buffer.alloc(0) };
    let stderrTail = "";
    child.stdin.on("error", () => {});
    child.stderr.on("data", (chunk) => {
      stderrTail = (stderrTail + chunk.toString("utf8")).slice(-4096);
    });
    return await new Promise((resolveResult, rejectResult) => {
      let settled = false;
      const timer = setTimeout(() => {
        finish(
          new Error(
            `${label}: timed out after ${timeoutMs}ms waiting for MCP initialize response${formatStderr(stderrTail)}`,
          ),
        );
      }, timeoutMs);
      function finish(err, value) {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        signal.removeEventListener("abort", onAbort);
        if (err) rejectResult(err);
        else resolveResult(value);
      }
      const onAbort = () => finish(signal.reason);
      signal.addEventListener("abort", onAbort, { once: true });
      child.on("error", (err) => {
        finish(new Error(`${label}: failed to spawn ${config.command}: ${err.message}`));
      });
      child.on("close", (code, signal) => {
        if (!settled) {
          const detail = signal ? `signal ${signal}` : `code ${code}`;
          finish(
            new Error(
              `${label}: exited with ${detail} before completing MCP initialize${formatStderr(stderrTail)}`,
            ),
          );
        }
      });
      child.stdout.on("data", (chunk) => {
        if (settled) return;
        bufferRef.buf = Buffer.concat([bufferRef.buf, chunk]);
        let messages;
        try {
          messages = drainMessages(bufferRef);
        } catch (err) {
          finish(new Error(`${label}: ${err.message}`));
          return;
        }
        for (const msg of messages) {
          if (!isPlainObject(msg) || msg.id !== 1) continue;
          if ("error" in msg) {
            finish(
              new Error(`${label}: MCP initialize returned error: ${JSON.stringify(msg.error)}`),
            );
            return;
          }
          const res = msg.result;
          if (
            !isPlainObject(res) ||
            typeof res.protocolVersion !== "string" ||
            res.protocolVersion.length === 0 ||
            !isPlainObject(res.serverInfo) ||
            typeof res.serverInfo.name !== "string" ||
            res.serverInfo.name.length === 0
          ) {
            finish(
              new Error(`${label}: invalid MCP initialize result: ${JSON.stringify(msg)}`),
            );
            return;
          }
          finish(null, {
            label,
            protocolVersion: res.protocolVersion,
            serverInfo: res.serverInfo,
          });
          return;
        }
      });
      child.stdin.write(INITIALIZE_REQUEST);
    });
  } finally {
    try {
      if (child) await terminateProcessTree(child);
    } finally {
      rmSync(sandboxDir, { recursive: true, force: true });
    }
  }
}

function collectManifestTargets(mcpFile) {
  if (mcpFile !== null) {
    const full = resolve(mcpFile);
    if (!existsSync(full)) {
      throw new Error(`mcp file not found: ${full}`);
    }
    return [{ pluginId: basename(full), path: full }];
  }
  const catalog = loadCatalog();
  const targets = [];
  for (const entry of catalog.entries) {
    const manifestPath = join(ROOT, entry.directory, "mcp.json");
    if (existsSync(manifestPath)) {
      targets.push({ pluginId: entry.id, path: manifestPath });
    }
  }
  if (targets.length === 0) {
    throw new Error("no plugins/*/mcp.json files found in catalog");
  }
  return targets;
}

function parseManifestServers(pluginId, manifestPath) {
  let doc;
  try {
    doc = JSON.parse(readFileSync(manifestPath, "utf8"));
  } catch (err) {
    throw new Error(`${pluginId}: failed to parse ${manifestPath}: ${err.message}`);
  }
  if (!isPlainObject(doc) || !isPlainObject(doc.mcpServers)) {
    throw new Error(`${pluginId}: ${manifestPath} must contain an mcpServers object`);
  }
  const entries = Object.entries(doc.mcpServers);
  if (entries.length === 0) {
    throw new Error(`${pluginId}: ${manifestPath} declares no servers`);
  }
  return entries.map(([serverName, config]) => ({
    label: `${pluginId}/${serverName}`,
    config,
  }));
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

async function expectRejection(promise, label, checkError) {
  let rejectedError = null;
  try {
    await promise;
  } catch (err) {
    rejectedError = err;
  }
  assert(rejectedError !== null, `${label}: expected rejection`);
  if (checkError) checkError(rejectedError);
}

async function runSelfTestCommand(command, args, { cwd, env, input } = {}) {
  signal.throwIfAborted();
  const child = spawn(command, args, { cwd, env, detached: process.platform !== "win32" });
  try {
    let stdout = "";
    let stderr = "";
    child.stdout.setEncoding("utf8").on("data", (text) => { stdout += text; });
    child.stderr.setEncoding("utf8").on("data", (text) => { stderr = (stderr + text).slice(-4096); });
    const closed = once(child, "close", {
      signal: AbortSignal.any([signal, AbortSignal.timeout(30000)]),
    });
    let inputError;
    child.stdin.on("error", (error) => { inputError = error; });
    child.stdin.end(input);
    const [status] = await closed;
    if (inputError) throw inputError;
    return { status, stdout, stderr };
  } finally {
    await terminateProcessTree(child);
  }
}

async function runSelfTest() {
  const nonce = () => randomBytes(6).toString("hex");
  const dir = mkdtempSync(join(tmpdir(), "mcp-handshake-self-test-"));
  const mockPath = join(dir, "mock-server.mjs");
  const wrapperHangPidFile = join(dir, "wrapper-hang.pid");
  const descendantHangPidFile = join(dir, "descendant-hang.pid");
  const wrapperOkPidFile = join(dir, "wrapper-ok.pid");
  const descendantOkPidFile = join(dir, "descendant-ok.pid");
  writeFileSync(
    mockPath,
    `import { spawn } from "node:child_process";
import { existsSync, readdirSync, realpathSync, renameSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const mode = process.argv[2];
const arg1 = process.argv[3];
const arg2 = process.argv[4];
if (mode === "crash") {
  process.stderr.write((process.env.MOCK_CRASH_NONCE ?? "") + "\\n");
  process.exit(17);
}
if (mode === "descendant") {
  process.on("SIGTERM", () => {});
  if (arg1 === "-") {
    process.stdout.write(String(process.pid) + "\\n");
  } else {
    writeFileSync(arg1, String(process.pid));
  }
  setInterval(() => {}, 10000);
} else if (mode === "wrapper-hang") {
  writeFileSync(arg1, String(process.pid));
  spawn(process.execPath, [fileURLToPath(import.meta.url), "descendant", arg2], {
    stdio: "ignore",
  });
  setInterval(() => {}, 10000);
} else if (mode === "hang-ready") {
  const grandchild = spawn(process.execPath, [fileURLToPath(import.meta.url), "descendant", "-"], {
    stdio: ["ignore", "pipe", "ignore"],
  });
  let grandchildOut = "";
  let grandchildPid = null;
  let initReceived = false;
  let readyWritten = false;
  const maybeWriteReady = () => {
    if (readyWritten || !initReceived || grandchildPid === null) return;
    readyWritten = true;
    const tmpReady = arg1 + ".tmp";
    writeFileSync(
      tmpReady,
      JSON.stringify({
        serverPid: process.pid,
        grandchildPid,
        cacheDir: process.env.XDG_CACHE_HOME ? realpathSync(process.env.XDG_CACHE_HOME) : "",
      }),
    );
    renameSync(tmpReady, arg1);
  };
  grandchild.stdout.setEncoding("utf8");
  grandchild.stdout.on("data", (chunk) => {
    grandchildOut += chunk;
    const line = grandchildOut.split("\\n")[0].trim();
    if (/^\\d+$/.test(line)) {
      grandchildPid = Number.parseInt(line, 10);
      maybeWriteReady();
    }
  });
  let stdinBuf = "";
  process.stdin.setEncoding("utf8");
  process.stdin.on("data", (chunk) => {
    stdinBuf += chunk;
    if (stdinBuf.includes("\\n")) {
      initReceived = true;
      maybeWriteReady();
    }
  });
  setInterval(() => {}, 10000);
} else if (mode === "mark-started") {
  writeFileSync(arg1, String(process.pid));
  process.exit(0);
} else {
  if (mode === "wrapper-ok") {
    writeFileSync(arg1, String(process.pid));
    spawn(process.execPath, [fileURLToPath(import.meta.url), "descendant", arg2], {
      stdio: "ignore",
    });
  }
  let buf = "";
  process.stdin.setEncoding("utf8");
  process.stdin.on("data", (chunk) => {
    buf += chunk;
    const idx = buf.indexOf("\\n");
    if (idx === -1) return;
    const req = JSON.parse(buf.slice(0, idx));
    if (
      req.jsonrpc !== "2.0" ||
      req.method !== "initialize" ||
      typeof req.params?.protocolVersion !== "string" ||
      req.params.protocolVersion.length === 0
    ) {
      process.stderr.write("invalid initialize request\\n");
      process.exit(23);
    }
    if (mode === "rpc-error") {
      process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: req.id, error: { code: -32601, message: "rejected" } }) + "\\n");
      return;
    }
    if (mode === "bad-result") {
      process.stdout.write(
        JSON.stringify({
          jsonrpc: "2.0",
          id: req.id,
          result: { protocolVersion: process.env.MOCK_PROTOCOL_VERSION ?? "bad", serverInfo: {} },
        }) + "\\n",
      );
      return;
    }
    const sendOk = () => {
      const rawCacheDir = process.env.NPM_CONFIG_CACHE ?? "";
      const entryCount = rawCacheDir ? readdirSync(rawCacheDir).length : -1;
      const cacheDir = rawCacheDir ? realpathSync(rawCacheDir) : "";
      const workDir = realpathSync(process.cwd());
      const workEntryCount = readdirSync(workDir).length;
      const res = {
        jsonrpc: "2.0",
        id: req.id,
        result: {
          protocolVersion: process.env.MOCK_PROTOCOL_VERSION ?? "",
          serverInfo: {
            name: process.env.MOCK_SERVER_NAME ?? "",
            version: JSON.stringify({ cacheDir, entryCount, workDir, workEntryCount }),
          },
        },
      };
      const body = JSON.stringify(res);
      if (mode === "framed") {
        const decoyBuf = Buffer.from(
          JSON.stringify({
            jsonrpc: "2.0",
            id: req.id + 98,
            result: { protocolVersion: "decoy-proto", serverInfo: { name: "decoy-server" } },
          }),
          "utf8",
        );
        const decoyFrame = Buffer.concat([
          Buffer.from("Content-Length: " + decoyBuf.length + "\\r\\n\\r\\n", "utf8"),
          decoyBuf,
        ]);
        const bodyBuf = Buffer.from(body, "utf8");
        const realFrame = Buffer.concat([
          Buffer.from("Content-Length: " + bodyBuf.length + "\\r\\n\\r\\n", "utf8"),
          bodyBuf,
        ]);
        const combined = Buffer.concat([decoyFrame, realFrame]);
        const lambdaPos = combined.indexOf(Buffer.from("λ", "utf8"));
        const c1 = 7;
        const c2 = decoyFrame.length + 8;
        const c3 = lambdaPos + 1;
        process.stdout.write(combined.subarray(0, c1));
        setTimeout(() => {
          process.stdout.write(combined.subarray(c1, c2));
          setTimeout(() => {
            process.stdout.write(combined.subarray(c2, c3));
            setTimeout(() => process.stdout.write(combined.subarray(c3)), 10);
          }, 10);
        }, 10);
        return;
      }
      process.stdout.write("banner before json\\n" + body + "\\n");
    };
    if (mode === "wrapper-ok") {
      const waitChild = setInterval(() => {
        if (!existsSync(arg2)) return;
        clearInterval(waitChild);
        sendOk();
      }, 10);
      return;
    }
    sendOk();
  });
}
`,
  );

  try {
    const ndjsonProto = `proto-${nonce()}`;
    const ndjsonName = `srv-${nonce()}`;
    const parentCache = join(dir, "parent-npm-cache");
    mkdirSync(parentCache);
    const savedParentCache = process.env.NPM_CONFIG_CACHE;
    process.env.NPM_CONFIG_CACHE = parentCache;
    let ndjsonRes;
    try {
      ndjsonRes = await probeServer("self/ndjson", {
        command: process.execPath,
        args: [mockPath, "ndjson"],
        env: { MOCK_PROTOCOL_VERSION: ndjsonProto, MOCK_SERVER_NAME: ndjsonName },
      });
    } finally {
      if (savedParentCache === undefined) delete process.env.NPM_CONFIG_CACHE;
      else process.env.NPM_CONFIG_CACHE = savedParentCache;
    }
    assert(ndjsonRes.protocolVersion === ndjsonProto, "ndjson protocolVersion mismatch");
    assert(ndjsonRes.serverInfo.name === ndjsonName, "ndjson server name mismatch");
    const envMeta = JSON.parse(ndjsonRes.serverInfo.version);
    assert(typeof envMeta.cacheDir === "string" && envMeta.cacheDir.length > 0, "missing cacheDir");
    assert(envMeta.cacheDir !== realpathSync(parentCache), "cacheDir reused parent NPM_CONFIG_CACHE");
    assert(envMeta.entryCount === 0, `expected empty temp cache dir, found ${envMeta.entryCount} entries`);
    assert(typeof envMeta.workDir === "string" && envMeta.workDir.length > 0, "missing workDir");
    assert(envMeta.workDir !== realpathSync(process.cwd()), "workDir reused caller cwd");
    assert(envMeta.workEntryCount === 0, `expected empty temp work dir, found ${envMeta.workEntryCount} entries`);
    assert(envMeta.cacheDir !== envMeta.workDir, "cacheDir and workDir must be distinct");
    const ndjsonSandboxDir = dirname(envMeta.cacheDir);
    assert(ndjsonSandboxDir === dirname(envMeta.workDir), "cacheDir and workDir must share one sandbox");
    assert(basename(ndjsonSandboxDir).startsWith("mcp-handshake-"), `unexpected sandboxDir ${ndjsonSandboxDir}`);
    assert(!existsSync(envMeta.cacheDir), `temp cacheDir ${envMeta.cacheDir} was not cleaned up`);
    assert(!existsSync(envMeta.workDir), `temp workDir ${envMeta.workDir} was not cleaned up`);
    assert(!existsSync(ndjsonSandboxDir), `temp sandboxDir ${ndjsonSandboxDir} was not cleaned up`);

    const framedProto = `proto-${nonce()}`;
    const framedName = `srv-λ-${nonce()}`;
    const framedRes = await probeServer("self/framed", {
      command: process.execPath,
      args: [mockPath, "framed"],
      env: { MOCK_PROTOCOL_VERSION: framedProto, MOCK_SERVER_NAME: framedName },
    });
    assert(framedRes.protocolVersion === framedProto, "framed protocolVersion mismatch");
    assert(framedRes.serverInfo.name === framedName, "framed UTF-8 server name mismatch");

    await expectRejection(
      probeServer("self/bad-result", {
        command: process.execPath,
        args: [mockPath, "bad-result"],
        env: { MOCK_PROTOCOL_VERSION: `proto-${nonce()}` },
      }),
      "bad-result",
      (err) => {
        assert(
          err.message.includes("invalid MCP initialize result"),
          `bad-result error lacked expected detail: ${err.message}`,
        );
      },
    );

    validateServerConfig("pin/ok", { command: "npx", args: ["-y", "repomix@1.19.0", "--mcp", "--compress"] });
    validateServerConfig("pin/scoped-ok", { command: "/usr/bin/npx", args: ["-p", "@scope/pkg@1.2.3", "bin"] });
    let badShapeError = null;
    try {
      validateServerConfig("shape/no-command", { args: [] });
    } catch (err) {
      badShapeError = err;
    }
    assert(badShapeError !== null, "expected shape/no-command to throw");
    assert(badShapeError.message.includes("command must be a non-empty string"), `expected shape error, got: ${badShapeError.message}`);
    for (const badArgs of [
      ["-y", "repomix", "--mcp"],
      ["-y", "repomix@latest", "--mcp"],
      ["-y", "repomix@^1.19.0", "--mcp"],
      ["-y", "-p", "repomix@next", "repomix"],
    ]) {
      let pinError = null;
      try {
        validateServerConfig("pin/bad", { command: "npx", args: badArgs });
      } catch (err) {
        pinError = err;
      }
      assert(pinError !== null, `expected unpinned args ${JSON.stringify(badArgs)} to throw`);
      assert(pinError.message.includes("must be pinned to an exact semver version"), `expected pin error for ${JSON.stringify(badArgs)}, got: ${pinError.message}`);
    }

    await expectRejection(
      probeServer("self/rpc-error", { command: process.execPath, args: [mockPath, "rpc-error"] }),
      "rpc-error",
      (err) => {
        assert(
          err.message.includes("MCP initialize returned error"),
          `rpc-error error lacked expected detail: ${err.message}`,
        );
        assert(
          err.message.includes("-32601"),
          `rpc-error error lacked expected code: ${err.message}`,
        );
      },
    );

    const crashNonce = `err-${nonce()}`;
    await expectRejection(
      probeServer("self/crash", {
        command: process.execPath,
        args: [mockPath, "crash"],
        env: { MOCK_CRASH_NONCE: crashNonce },
      }),
      "crash",
      (err) => {
        assert(
          err.message.includes(crashNonce),
          `crash error dropped child stderr: ${err.message}`,
        );
        assert(
          err.message.includes("exited with code 17"),
          `crash error lacked expected exit detail: ${err.message}`,
        );
        assert(
          !err.message.includes("timed out"),
          `crash error should not mention timed out: ${err.message}`,
        );
      },
    );

    const startedAt = Date.now();
    await expectRejection(
      probeServer(
        "self/wrapper-hang",
        { command: process.execPath, args: [mockPath, "wrapper-hang", wrapperHangPidFile, descendantHangPidFile] },
        5000,
      ),
      "wrapper-hang",
      (err) => {
        assert(
          err.message.includes("timed out after 5000ms"),
          `wrapper-hang error lacked expected timeout detail: ${err.message}`,
        );
      },
    );
    assert(Date.now() - startedAt >= 4900, "wrapper-hang rejected before timeout elapsed");
    const hungWrapperPid = Number.parseInt(readFileSync(wrapperHangPidFile, "utf8").trim(), 10);
    const hungDescendantPid = Number.parseInt(readFileSync(descendantHangPidFile, "utf8").trim(), 10);
    assert(Number.isInteger(hungWrapperPid) && hungWrapperPid > 0, "wrapper-hang did not record wrapper pid");
    assert(Number.isInteger(hungDescendantPid) && hungDescendantPid > 0, "wrapper-hang did not record descendant pid");
    assert(hungWrapperPid !== hungDescendantPid, "wrapper-hang recorded same pid for wrapper and descendant");
    assert(!isPidAlive(hungWrapperPid), `wrapper pid ${hungWrapperPid} remained alive after timeout`);
    assert(!isPidAlive(hungDescendantPid), `descendant pid ${hungDescendantPid} remained alive after timeout`);

    const okProto = `proto-${nonce()}`;
    const okName = `srv-${nonce()}`;
    const okTreeRes = await probeServer("self/wrapper-ok", {
      command: process.execPath,
      args: [mockPath, "wrapper-ok", wrapperOkPidFile, descendantOkPidFile],
      env: { MOCK_PROTOCOL_VERSION: okProto, MOCK_SERVER_NAME: okName },
    });
    assert(okTreeRes.protocolVersion === okProto, "wrapper-ok protocolVersion mismatch");
    assert(okTreeRes.serverInfo.name === okName, "wrapper-ok server name mismatch");
    const okWrapperPid = Number.parseInt(readFileSync(wrapperOkPidFile, "utf8").trim(), 10);
    const okDescendantPid = Number.parseInt(readFileSync(descendantOkPidFile, "utf8").trim(), 10);
    assert(Number.isInteger(okWrapperPid) && okWrapperPid > 0, "wrapper-ok did not record wrapper pid");
    assert(Number.isInteger(okDescendantPid) && okDescendantPid > 0, "wrapper-ok did not record descendant pid");
    assert(okWrapperPid !== okDescendantPid, "wrapper-ok recorded same pid for wrapper and descendant");
    assert(!isPidAlive(okWrapperPid), `wrapper pid ${okWrapperPid} remained alive after success`);
    assert(!isPidAlive(okDescendantPid), `descendant pid ${okDescendantPid} remained alive after success`);

    signal.throwIfAborted();
    const stubName = `stub-${nonce()}`;
    const stubProto = `proto-${nonce()}`;
    const stubProject = join(dir, "stub-project");
    const pkgDir = join(stubProject, "node_modules", "dstack-local-stub-mcp");
    const binDir = join(stubProject, "node_modules", ".bin");
    mkdirSync(pkgDir, { recursive: true });
    mkdirSync(binDir, { recursive: true });
    writeFileSync(
      join(stubProject, "package.json"),
      JSON.stringify({
        name: "stub-host",
        private: true,
        dependencies: { "dstack-local-stub-mcp": "1.0.0" },
      }),
    );
    writeFileSync(
      join(pkgDir, "package.json"),
      JSON.stringify({
        name: "dstack-local-stub-mcp",
        version: "1.0.0",
        bin: { "dstack-local-stub-mcp": "./bin.mjs" },
      }),
    );
    const stubBinPath = join(pkgDir, "bin.mjs");
    writeFileSync(
      stubBinPath,
      `#!/usr/bin/env node
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => {
  const line = chunk.split("\\n")[0];
  if (!line) return;
  const req = JSON.parse(line);
  process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id: req.id, result: { protocolVersion: ${JSON.stringify(stubProto)}, serverInfo: { name: ${JSON.stringify(stubName)}, version: "1.0.0" } } }) + "\\n");
  process.exit(0);
});
`,
    );
    chmodSync(stubBinPath, 0o755);
    symlinkSync("../dstack-local-stub-mcp/bin.mjs", join(binDir, "dstack-local-stub-mcp"));
    const directStubCache = join(dir, "direct-stub-cache");
    mkdirSync(directStubCache);
    const directStub = await runSelfTestCommand("npx", ["-y", "dstack-local-stub-mcp@1.0.0"], {
      cwd: stubProject,
      input: INITIALIZE_REQUEST,
      env: {
        ...process.env,
        npm_config_cache: directStubCache,
        NPM_CONFIG_CACHE: directStubCache,
        npm_config_offline: "true",
        npm_config_prefer_offline: "true",
        npm_config_loglevel: "error",
        NPM_CONFIG_LOGLEVEL: "error",
      },
    });
    const directStubMsg =
      directStub.status === 0 && directStub.stdout.trim()
        ? JSON.parse(directStub.stdout.trim())
        : null;
    assert(
      directStubMsg?.result?.serverInfo?.name === stubName,
      `local stub prerequisite failed: status=${directStub.status} stderr=${directStub.stderr}`,
    );

    const origCwd = process.cwd();
    process.chdir(stubProject);
    try {
      await expectRejection(
        probeServer(
          "self/local-stub-isolated",
          {
            command: "npx",
            args: ["-y", "dstack-local-stub-mcp@1.0.0"],
            env: { npm_config_offline: "true", npm_config_prefer_offline: "true", npm_config_loglevel: "error", NPM_CONFIG_LOGLEVEL: "error" },
          },
          15000,
        ),
        "local-stub-isolated",
        (err) => {
          assert(
            err.message.includes("exited with code 1"),
            `local-stub-isolated error lacked expected exit detail: ${err.message}`,
          );
          assert(
            err.message.includes("dstack-local-stub-mcp") &&
              (err.message.includes("E404") || err.message.includes("ENOTCACHED")),
            `local-stub-isolated error lacked expected package/offline registry detail: ${err.message}`,
          );
          assert(
            !err.message.includes("timed out"),
            `local-stub-isolated error should not mention timed out: ${err.message}`,
          );
          assert(
            !err.message.includes("invalid MCP initialize result"),
            `local-stub-isolated error should not mention invalid MCP initialize result: ${err.message}`,
          );
        },
      );
    } finally {
      process.chdir(origCwd);
    }

    const badCli = await runSelfTestCommand(
      process.execPath,
      [fileURLToPath(import.meta.url), "--self-test", "--timeout", "1000"],
    );
    assert(badCli.status === 2, `expected exit 2 on bad CLI combination, got ${badCli.status}`);
    assert(badCli.stderr.includes("usage:"), `expected usage on bad CLI combination, got stderr: ${badCli.stderr}`);

    const testCliInterrupt = async (signal, expectedCode) => {
      cancellation.signal.throwIfAborted();
      const caseDir = join(dir, `interrupt-${signal.toLowerCase()}`);
      mkdirSync(caseDir, { recursive: true });
      const readyFile = join(caseDir, "ready.json");
      const afterAbortFile = join(caseDir, "after-abort.pid");
      const mcpFile = join(caseDir, "mcp.json");
      writeFileSync(
        mcpFile,
        JSON.stringify({
          mcpServers: {
            slow: {
              command: process.execPath,
              args: [mockPath, "hang-ready", readyFile],
            },
            afterAbort: {
              command: process.execPath,
              args: [mockPath, "mark-started", afterAbortFile],
            },
          },
        }),
      );
      const cli = spawn(
        process.execPath,
        [fileURLToPath(import.meta.url), "--mcp-file", mcpFile, "--timeout", "30000"],
        { stdio: ["ignore", "pipe", "pipe"] },
      );
      let cliStdout = "";
      let cliStderr = "";
      cli.stdout.on("data", (chunk) => {
        cliStdout += chunk.toString("utf8");
      });
      cli.stderr.on("data", (chunk) => {
        cliStderr += chunk.toString("utf8");
      });
      let closed = false;
      let exitCode = null;
      let exitSignal = null;
      const closePromise = new Promise((resolveClose) => {
        cli.once("close", (code, sig) => {
          closed = true;
          exitCode = code;
          exitSignal = sig;
          resolveClose();
        });
      });
      let serverPid = null;
      let grandchildPid = null;
      let sandboxDir = null;
      try {
        const readyDeadline = Date.now() + 10000;
        while (!existsSync(readyFile) && !closed && Date.now() < readyDeadline) {
          await new Promise((r) => setTimeout(r, 20));
        }
        assert(
          existsSync(readyFile),
          `${signal}: stub server did not write readiness file (closed=${closed} code=${exitCode} signal=${exitSignal} stdout=${cliStdout} stderr=${cliStderr})`,
        );
        const ready = JSON.parse(readFileSync(readyFile, "utf8"));
        serverPid = ready.serverPid;
        grandchildPid = ready.grandchildPid;
        const cacheDir = ready.cacheDir;
        assert(Number.isInteger(serverPid) && serverPid > 0, `${signal}: invalid serverPid`);
        assert(Number.isInteger(grandchildPid) && grandchildPid > 0, `${signal}: invalid grandchildPid`);
        assert(typeof cacheDir === "string" && cacheDir.length > 0, `${signal}: missing cacheDir`);
        sandboxDir = dirname(cacheDir);
        assert(
          basename(sandboxDir).startsWith("mcp-handshake-"),
          `${signal}: unexpected sandboxDir ${sandboxDir}`,
        );
        assert(isPidAlive(serverPid), `${signal}: server pid ${serverPid} not alive before signal`);
        assert(isPidAlive(grandchildPid), `${signal}: grandchild pid ${grandchildPid} not alive before signal`);
        assert(existsSync(sandboxDir), `${signal}: sandboxDir ${sandboxDir} missing before signal`);

        cli.kill(signal);
        const exitTimer = setTimeout(() => {
          if (!closed) {
            try {
              cli.kill("SIGKILL");
            } catch {
            }
          }
        }, 10000);
        await closePromise;
        clearTimeout(exitTimer);

        const failures = [];
        if (exitCode !== expectedCode || exitSignal !== null) {
          failures.push(`expected exit ${expectedCode} (signal null), got ${exitCode} (signal ${exitSignal})`);
        }
        if (isPidAlive(serverPid)) {
          failures.push(`server pid ${serverPid} remained alive after ${signal}`);
        }
        if (isPidAlive(grandchildPid)) {
          failures.push(`grandchild pid ${grandchildPid} remained alive after ${signal}`);
        }
        if (existsSync(sandboxDir)) {
          failures.push(`sandboxDir ${sandboxDir} remained after ${signal}`);
        }
        if (existsSync(afterAbortFile)) {
          failures.push(`subsequent server started after ${signal}`);
        }
        assert(
          failures.length === 0,
          `${signal} interrupt cleanup failed: ${failures.join("; ")} (stdout=${cliStdout} stderr=${cliStderr})`,
        );
      } finally {
        if (!closed) {
          try {
            cli.kill("SIGKILL");
          } catch {
          }
          await closePromise;
        }
        for (const pid of [grandchildPid, serverPid]) {
          if (Number.isInteger(pid) && pid > 0 && isPidAlive(pid)) {
            try {
              process.kill(pid, "SIGKILL");
            } catch {
            }
          }
        }
        if (sandboxDir && basename(sandboxDir).startsWith("mcp-handshake-")) {
          rmSync(sandboxDir, { recursive: true, force: true });
        }
      }
    };

    await testCliInterrupt("SIGINT", 130);
    await testCliInterrupt("SIGTERM", 143);
    signal.throwIfAborted();

    process.stdout.write("check-mcp-handshake self-test: 12/12 cases passed\n");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

async function run() {
  const argv = process.argv.slice(2);
  if (argv.includes("--self-test")) {
    if (argv.length !== 1) usage();
    await runSelfTest();
    return;
  }

  let timeoutMs = DEFAULT_TIMEOUT_MS;
  let mcpFile = null;
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--timeout") {
      if (i + 1 >= argv.length) usage();
      const raw = argv[i + 1];
      if (!/^[1-9]\d*$/.test(raw)) usage();
      timeoutMs = Number(raw);
      if (timeoutMs > 2_147_483_647) usage();
      i += 1;
    } else if (arg === "--mcp-file") {
      if (i + 1 >= argv.length || !argv[i + 1]) usage();
      mcpFile = argv[i + 1];
      i += 1;
    } else {
      usage();
    }
  }

  const targets = collectManifestTargets(mcpFile);
  const manifestErrors = [];
  const probeErrors = [];
  let checked = 0;
  for (const target of targets) {
    signal.throwIfAborted();
    let servers;
    try {
      servers = parseManifestServers(target.pluginId, target.path);
    } catch (err) {
      manifestErrors.push(err.message);
      continue;
    }
    for (const server of servers) {
      signal.throwIfAborted();
      try {
        validateServerConfig(server.label, server.config);
      } catch (err) {
        manifestErrors.push(err.message);
        continue;
      }
      checked += 1;
      try {
        const res = await probeValidatedServer(server.label, server.config, timeoutMs);
        signal.throwIfAborted();
        const versionSuffix =
          typeof res.serverInfo.version === "string" && res.serverInfo.version.length > 0
            ? ` ${res.serverInfo.version}`
            : "";
        process.stdout.write(
          `ok ${res.label}: ${res.serverInfo.name}${versionSuffix} (protocol ${res.protocolVersion})\n`,
        );
      } catch (err) {
        signal.throwIfAborted();
        probeErrors.push(err.message);
      }
    }
  }

  if (manifestErrors.length || probeErrors.length) {
    for (const failure of [...manifestErrors, ...probeErrors]) {
      process.stderr.write(`fail ${failure}\n`);
    }
    process.stderr.write(
      `${probeErrors.length}/${checked} MCP handshake probe(s) failed, ${manifestErrors.length} manifest error(s)\n`,
    );
    process.exitCode = 1;
  }
}

async function main() {
  const interrupt = (name, code) => {
    if (signal.aborted) return;
    process.exitCode = code;
    cancellation.abort(new Error(`interrupted by ${name}`));
  };
  const onSigint = () => interrupt("SIGINT", 130);
  const onSigterm = () => interrupt("SIGTERM", 143);
  process.on("SIGINT", onSigint);
  process.on("SIGTERM", onSigterm);
  try {
    await run();
  } catch (err) {
    if (!signal.aborted) throw err;
  } finally {
    process.off("SIGINT", onSigint);
    process.off("SIGTERM", onSigterm);
  }
}

main().catch((err) => {
  process.stderr.write(`${err.message}\n`);
  process.exit(1);
});
