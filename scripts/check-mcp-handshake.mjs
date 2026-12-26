#!/usr/bin/env node
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import {
  chmodSync,
  copyFileSync,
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
const MAX_TIMEOUT_MS = 2147483647;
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
const activeProbes = new Set();

function usage() {
  process.stderr.write(
    "usage: node scripts/check-mcp-handshake.mjs [--timeout <ms>] [--mcp-file <path>] | --self-test\n",
  );
  process.exit(2);
}

function isPlainObject(value) {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function hasOwn(obj, key) {
  return Object.prototype.hasOwnProperty.call(obj, key);
}

function classifyMcpMessage(msg, expectedId) {
  if (!isPlainObject(msg)) {
    return { kind: "ignore" };
  }
  const hasMethod = hasOwn(msg, "method");
  const hasId = hasOwn(msg, "id");
  const hasResult = hasOwn(msg, "result");
  const hasError = hasOwn(msg, "error");
  if (hasMethod) {
    if ((hasResult || hasError) && hasId && msg.id === expectedId) {
      return {
        kind: "invalid-response",
        reason: "message mixes request method and response fields",
      };
    }
    return hasId ? { kind: "request" } : { kind: "notification" };
  }
  if (!hasId) {
    return { kind: "ignore" };
  }
  if (msg.id !== expectedId) {
    return { kind: "other-response" };
  }
  if (msg.jsonrpc !== "2.0") {
    return {
      kind: "invalid-response",
      reason: `expected jsonrpc "2.0", got ${JSON.stringify(msg.jsonrpc)}`,
    };
  }
  if (hasResult === hasError) {
    return {
      kind: "invalid-response",
      reason: hasResult
        ? "response must not contain both result and error"
        : "response must contain either result or error",
    };
  }
  if (hasError) {
    return { kind: "error-response", error: msg.error };
  }
  return { kind: "result-response", result: msg.result };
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

export function validateTimeoutMs(timeoutMs) {
  if (!Number.isSafeInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > MAX_TIMEOUT_MS) {
    throw new Error(
      `timeout must be an integer between 1 and ${MAX_TIMEOUT_MS}ms, got ${timeoutMs}`,
    );
  }
}

export async function probeServer(label, config, timeoutMs = DEFAULT_TIMEOUT_MS) {
  validateServerConfig(label, config);
  validateTimeoutMs(timeoutMs);
  const sandboxDir = mkdtempSync(join(tmpdir(), "mcp-handshake-"));
  let cleanupPromise = null;
  const entry = {
    child: null,
    abort: () => {},
    cleanup: () => {
      if (cleanupPromise === null) {
        cleanupPromise = (async () => {
          try {
            if (entry.child !== null) {
              if (entry.child.stdin?.writable) {
                try {
                  entry.child.stdin.end();
                } catch {
                }
              }
              await terminateProcessTree(entry.child);
            }
          } finally {
            try {
              rmSync(sandboxDir, { recursive: true, force: true });
            } finally {
              activeProbes.delete(entry);
            }
          }
        })();
      }
      return cleanupPromise;
    },
  };
  activeProbes.add(entry);
  try {
    const cacheDir = join(sandboxDir, "cache");
    const workDir = join(sandboxDir, "work");
    mkdirSync(cacheDir);
    mkdirSync(workDir);
    const child = spawn(config.command, config.args, {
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
    entry.child = child;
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
        if (err) rejectResult(err);
        else resolveResult(value);
      }
      entry.abort = (err) => finish(err ?? new Error(`${label}: aborted`));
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
          const classified = classifyMcpMessage(msg, 1);
          if (classified.kind === "invalid-response") {
            finish(
              new Error(
                `${label}: invalid MCP initialize envelope (${classified.reason}): ${JSON.stringify(msg)}`,
              ),
            );
            return;
          }
          if (classified.kind === "error-response") {
            finish(
              new Error(
                `${label}: MCP initialize returned error: ${JSON.stringify(classified.error)}`,
              ),
            );
            return;
          }
          if (classified.kind !== "result-response") continue;
          const res = classified.result;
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
    await entry.cleanup();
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

function createSignalController() {
  let shuttingDown = false;
  let shutdownSignal = null;
  let shutdownCode = null;
  let shutdownPromise = null;
  const cleanupCallbacks = new Set();

  const isShuttingDown = () => shuttingDown;
  const registerCleanup = (fn) => {
    cleanupCallbacks.add(fn);
    return () => cleanupCallbacks.delete(fn);
  };

  const runCleanup = async () => {
    const probes = [...activeProbes];
    for (const entry of probes) {
      entry.abort(new Error(`interrupted by ${shutdownSignal}`));
    }
    await Promise.allSettled(probes.map((entry) => entry.cleanup()));
    const callbacks = [...cleanupCallbacks].reverse();
    cleanupCallbacks.clear();
    for (const cb of callbacks) {
      try {
        await cb();
      } catch {
      }
    }
  };

  const handleSignal = (signal, code) => {
    if (shuttingDown) return;
    shuttingDown = true;
    shutdownSignal = signal;
    shutdownCode = code;
    shutdownPromise = (async () => {
      try {
        await runCleanup();
      } finally {
        process.exit(code);
      }
    })();
  };

  const onSigint = () => handleSignal("SIGINT", 130);
  const onSigterm = () => handleSignal("SIGTERM", 143);

  return {
    isShuttingDown,
    getSignal: () => shutdownSignal,
    getCode: () => shutdownCode,
    registerCleanup,
    waitForShutdown: () => shutdownPromise,
    install() {
      process.on("SIGINT", onSigint);
      process.on("SIGTERM", onSigterm);
    },
    dispose() {
      process.off("SIGINT", onSigint);
      process.off("SIGTERM", onSigterm);
    },
  };
}

async function runSelfTest(signalController = null) {
  const isShuttingDown = () => Boolean(signalController?.isShuttingDown());
  const checkCancelled = () => {
    if (isShuttingDown()) {
      throw new Error(`interrupted by ${signalController.getSignal()}`);
    }
  };
  const runProbe = (...args) => {
    checkCancelled();
    return probeServer(...args);
  };
  const registerCleanup = (fn) =>
    signalController ? signalController.registerCleanup(fn) : () => {};

  const nonce = () => randomBytes(6).toString("hex");
  const dir = mkdtempSync(join(tmpdir(), "mcp-handshake-self-test-"));
  const removeSelfTestDir = () => {
    rmSync(dir, { recursive: true, force: true });
  };
  const unregisterDirCleanup = registerCleanup(removeSelfTestDir);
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
    const sendMessages = (msgs, encoding, splitMode = "coalesced") => {
      const encode = (m) => {
        const bodyBuf = Buffer.from(JSON.stringify(m), "utf8");
        if (encoding === "framed") {
          return Buffer.concat([
            Buffer.from("Content-Length: " + bodyBuf.length + "\\r\\n\\r\\n", "utf8"),
            bodyBuf,
          ]);
        }
        return Buffer.concat([bodyBuf, Buffer.from("\\n", "utf8")]);
      };
      const combined = Buffer.concat(msgs.map(encode));
      if (splitMode === "split") {
        let offset = 0;
        const step = () => {
          if (offset >= combined.length) return;
          const end = Math.min(offset + 7, combined.length);
          process.stdout.write(combined.subarray(offset, end));
          offset = end;
          if (offset < combined.length) setTimeout(step, 5);
        };
        step();
        return;
      }
      process.stdout.write(combined);
    };
    if (mode === "envelope-case") {
      const encoding = arg1;
      const scenario = arg2;
      const validResult = {
        protocolVersion: process.env.MOCK_PROTOCOL_VERSION ?? "2024-11-05",
        serverInfo: { name: process.env.MOCK_SERVER_NAME ?? "mock-srv", version: "1.0.0" },
      };
      if (scenario === "missing-jsonrpc") {
        sendMessages([{ id: req.id, result: validResult }], encoding);
        return;
      }
      if (scenario === "wrong-jsonrpc") {
        sendMessages([{ jsonrpc: "1.0", id: req.id, result: validResult }], encoding);
        return;
      }
      if (scenario === "both-result-and-error") {
        sendMessages(
          [{ jsonrpc: "2.0", id: req.id, result: validResult, error: { code: -32000, message: "dup" } }],
          encoding,
        );
        return;
      }
      if (scenario === "ping-then-valid-coalesced") {
        sendMessages(
          [
            { jsonrpc: "2.0", id: req.id, method: "ping" },
            { jsonrpc: "2.0", id: req.id, result: validResult },
          ],
          encoding,
          "coalesced",
        );
        return;
      }
      if (scenario === "ping-then-valid-split") {
        sendMessages(
          [
            { jsonrpc: "2.0", id: req.id, method: "ping" },
            { jsonrpc: "2.0", id: req.id, result: validResult },
          ],
          encoding,
          "split",
        );
        return;
      }
      if (scenario === "ping-only") {
        sendMessages([{ jsonrpc: "2.0", id: req.id, method: "ping" }], encoding);
        setInterval(() => {}, 10000);
        return;
      }
      if (scenario === "decoy-id-then-valid") {
        sendMessages(
          [
            { jsonrpc: "2.0", id: req.id + 98, result: { protocolVersion: "decoy", serverInfo: { name: "decoy" } } },
            { jsonrpc: "2.0", id: req.id, result: validResult },
          ],
          encoding,
          "split",
        );
        return;
      }
      if (scenario === "rpc-error") {
        sendMessages(
          [{ jsonrpc: "2.0", id: req.id, error: { code: -32601, message: "rejected" } }],
          encoding,
        );
        return;
      }
      process.exit(24);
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
    checkCancelled();
    const ndjsonProto = `proto-${nonce()}`;
    const ndjsonName = `srv-${nonce()}`;
    const parentCache = join(dir, "parent-npm-cache");
    mkdirSync(parentCache);
    const savedParentCache = process.env.NPM_CONFIG_CACHE;
    process.env.NPM_CONFIG_CACHE = parentCache;
    let ndjsonRes;
    try {
      ndjsonRes = await runProbe("self/ndjson", {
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
    const framedRes = await runProbe("self/framed", {
      command: process.execPath,
      args: [mockPath, "framed"],
      env: { MOCK_PROTOCOL_VERSION: framedProto, MOCK_SERVER_NAME: framedName },
    });
    assert(framedRes.protocolVersion === framedProto, "framed protocolVersion mismatch");
    assert(framedRes.serverInfo.name === framedName, "framed UTF-8 server name mismatch");

    await expectRejection(
      runProbe("self/bad-result", {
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
      runProbe("self/rpc-error", { command: process.execPath, args: [mockPath, "rpc-error"] }),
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
      runProbe("self/crash", {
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
      runProbe(
        "self/wrapper-hang",
        { command: process.execPath, args: [mockPath, "wrapper-hang", wrapperHangPidFile, descendantHangPidFile] },
        600,
      ),
      "wrapper-hang",
      (err) => {
        assert(
          err.message.includes("timed out after 600ms"),
          `wrapper-hang error lacked expected timeout detail: ${err.message}`,
        );
      },
    );
    assert(Date.now() - startedAt >= 500, "wrapper-hang rejected before timeout elapsed");
    const hungWrapperPid = Number.parseInt(readFileSync(wrapperHangPidFile, "utf8").trim(), 10);
    const hungDescendantPid = Number.parseInt(readFileSync(descendantHangPidFile, "utf8").trim(), 10);
    assert(Number.isInteger(hungWrapperPid) && hungWrapperPid > 0, "wrapper-hang did not record wrapper pid");
    assert(Number.isInteger(hungDescendantPid) && hungDescendantPid > 0, "wrapper-hang did not record descendant pid");
    assert(hungWrapperPid !== hungDescendantPid, "wrapper-hang recorded same pid for wrapper and descendant");
    assert(!isPidAlive(hungWrapperPid), `wrapper pid ${hungWrapperPid} remained alive after timeout`);
    assert(!isPidAlive(hungDescendantPid), `descendant pid ${hungDescendantPid} remained alive after timeout`);

    const okProto = `proto-${nonce()}`;
    const okName = `srv-${nonce()}`;
    const okTreeRes = await runProbe("self/wrapper-ok", {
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
    checkCancelled();
    const directStub = spawnSync("npx", ["-y", "dstack-local-stub-mcp@1.0.0"], {
      cwd: stubProject,
      input: INITIALIZE_REQUEST,
      encoding: "utf8",
      env: {
        ...process.env,
        npm_config_cache: directStubCache,
        NPM_CONFIG_CACHE: directStubCache,
        npm_config_offline: "true",
        npm_config_prefer_offline: "true",
        npm_config_loglevel: "error",
        NPM_CONFIG_LOGLEVEL: "error",
      },
      timeout: 5000,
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
        runProbe(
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

    checkCancelled();
    const badCli = spawnSync(
      process.execPath,
      [fileURLToPath(import.meta.url), "--self-test", "--timeout", "1000"],
      { encoding: "utf8" },
    );
    assert(badCli.status === 2, `expected exit 2 on bad CLI combination, got ${badCli.status}`);
    assert(badCli.stderr.includes("usage:"), `expected usage on bad CLI combination, got stderr: ${badCli.stderr}`);

    const testCliInterrupt = async (signal, expectedCode) => {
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
      const cleanupInterruptCase = async () => {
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
      };
      const unregisterInterruptCleanup = registerCleanup(cleanupInterruptCase);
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
        unregisterInterruptCleanup();
        await cleanupInterruptCase();
      }
    };

    for (const encoding of ["ndjson", "framed"]) {
      checkCancelled();
      const proto = `proto-${nonce()}`;
      const name = `srv-${nonce()}`;

      await expectRejection(
        runProbe(`self/${encoding}/missing-jsonrpc`, {
          command: process.execPath,
          args: [mockPath, "envelope-case", encoding, "missing-jsonrpc"],
          env: { MOCK_PROTOCOL_VERSION: proto, MOCK_SERVER_NAME: name },
        }),
        `${encoding}/missing-jsonrpc`,
        (err) => {
          assert(
            err.message.includes("invalid MCP initialize envelope") &&
              err.message.includes("jsonrpc"),
            `${encoding}/missing-jsonrpc error lacked expected detail: ${err.message}`,
          );
        },
      );

      await expectRejection(
        runProbe(`self/${encoding}/wrong-jsonrpc`, {
          command: process.execPath,
          args: [mockPath, "envelope-case", encoding, "wrong-jsonrpc"],
          env: { MOCK_PROTOCOL_VERSION: proto, MOCK_SERVER_NAME: name },
        }),
        `${encoding}/wrong-jsonrpc`,
        (err) => {
          assert(
            err.message.includes("invalid MCP initialize envelope") &&
              err.message.includes('"1.0"'),
            `${encoding}/wrong-jsonrpc error lacked expected detail: ${err.message}`,
          );
        },
      );

      await expectRejection(
        runProbe(`self/${encoding}/both-result-and-error`, {
          command: process.execPath,
          args: [mockPath, "envelope-case", encoding, "both-result-and-error"],
          env: { MOCK_PROTOCOL_VERSION: proto, MOCK_SERVER_NAME: name },
        }),
        `${encoding}/both-result-and-error`,
        (err) => {
          assert(
            err.message.includes("invalid MCP initialize envelope") &&
              err.message.includes("both result and error"),
            `${encoding}/both-result-and-error error lacked expected detail: ${err.message}`,
          );
        },
      );

      for (const variant of ["ping-then-valid-coalesced", "ping-then-valid-split"]) {
        const res = await runProbe(`self/${encoding}/${variant}`, {
          command: process.execPath,
          args: [mockPath, "envelope-case", encoding, variant],
          env: { MOCK_PROTOCOL_VERSION: proto, MOCK_SERVER_NAME: name },
        });
        assert(res.protocolVersion === proto, `${encoding}/${variant} protocolVersion mismatch`);
        assert(res.serverInfo.name === name, `${encoding}/${variant} server name mismatch`);
      }

      const pingOnlyStart = Date.now();
      await expectRejection(
        runProbe(
          `self/${encoding}/ping-only`,
          {
            command: process.execPath,
            args: [mockPath, "envelope-case", encoding, "ping-only"],
          },
          400,
        ),
        `${encoding}/ping-only`,
        (err) => {
          assert(
            err.message.includes("timed out after 400ms"),
            `${encoding}/ping-only error lacked expected timeout detail: ${err.message}`,
          );
        },
      );
      assert(Date.now() - pingOnlyStart >= 350, `${encoding}/ping-only rejected before timeout elapsed`);

      const decoyRes = await runProbe(`self/${encoding}/decoy-id-then-valid`, {
        command: process.execPath,
        args: [mockPath, "envelope-case", encoding, "decoy-id-then-valid"],
        env: { MOCK_PROTOCOL_VERSION: proto, MOCK_SERVER_NAME: name },
      });
      assert(decoyRes.protocolVersion === proto, `${encoding}/decoy-id-then-valid protocolVersion mismatch`);
      assert(decoyRes.serverInfo.name === name, `${encoding}/decoy-id-then-valid server name mismatch`);

      await expectRejection(
        runProbe(`self/${encoding}/rpc-error`, {
          command: process.execPath,
          args: [mockPath, "envelope-case", encoding, "rpc-error"],
        }),
        `${encoding}/rpc-error`,
        (err) => {
          assert(
            err.message.includes("MCP initialize returned error") &&
              err.message.includes("-32601"),
            `${encoding}/rpc-error error lacked expected detail: ${err.message}`,
          );
        },
      );
    }

    checkCancelled();
    await testCliInterrupt("SIGINT", 130);
    checkCancelled();
    await testCliInterrupt("SIGTERM", 143);
    checkCancelled();

    // Regression: separate manifest errors from attempted/failed probe counts
    const catalogRoot = join(dir, "synthetic-catalog");
    mkdirSync(join(catalogRoot, "scripts"), { recursive: true });
    mkdirSync(join(catalogRoot, "catalog"), { recursive: true });
    copyFileSync(
      fileURLToPath(import.meta.url),
      join(catalogRoot, "scripts", "check-mcp-handshake.mjs"),
    );
    copyFileSync(
      join(dirname(fileURLToPath(import.meta.url)), "plugin-surfaces.mjs"),
      join(catalogRoot, "scripts", "plugin-surfaces.mjs"),
    );
    const catalogEntries = [
      { index: 1, id: "good", directory: "plugins/good" },
      { index: 2, id: "bad-json", directory: "plugins/bad-json" },
      { index: 3, id: "bad-shape", directory: "plugins/bad-shape" },
    ];
    for (const entry of catalogEntries) {
      mkdirSync(join(catalogRoot, entry.directory), { recursive: true });
    }
    writeFileSync(
      join(catalogRoot, "catalog", "plugins.json"),
      JSON.stringify({ schema: "odin-plugin-catalog/v1", releaseVersion: "1.0.0", entries: catalogEntries }),
    );
    const goodProto = `proto-${nonce()}`;
    const goodName = `srv-${nonce()}`;
    writeFileSync(
      join(catalogRoot, "plugins", "good", "mcp.json"),
      JSON.stringify({
        mcpServers: {
          local: {
            command: process.execPath,
            args: [mockPath, "ndjson"],
            env: { MOCK_PROTOCOL_VERSION: goodProto, MOCK_SERVER_NAME: goodName },
          },
        },
      }),
    );
    writeFileSync(join(catalogRoot, "plugins", "bad-json", "mcp.json"), "{not valid json");
    writeFileSync(join(catalogRoot, "plugins", "bad-shape", "mcp.json"), "{}");
    const mixedCatalogRun = spawnSync(
      process.execPath,
      [join(catalogRoot, "scripts", "check-mcp-handshake.mjs")],
      { encoding: "utf8" },
    );
    assert(
      mixedCatalogRun.status === 1,
      `mixed catalog: expected exit 1, got ${mixedCatalogRun.status} (stderr=${mixedCatalogRun.stderr})`,
    );
    assert(
      mixedCatalogRun.stdout.includes("ok good/local:"),
      `mixed catalog: expected passing good/local output, got stdout=${mixedCatalogRun.stdout}`,
    );
    assert(
      mixedCatalogRun.stderr.includes("fail bad-json:") &&
        mixedCatalogRun.stderr.includes("fail bad-shape:"),
      `mixed catalog: expected both manifest failures in stderr, got ${mixedCatalogRun.stderr}`,
    );
    assert(
      mixedCatalogRun.stderr.includes("0/1 MCP handshake probe(s) failed; 2 manifest error(s)"),
      `mixed catalog: unexpected summary in stderr: ${mixedCatalogRun.stderr}`,
    );

    // Regression: invalid manifest alone reports zero attempted probes
    const emptyManifestPath = join(dir, "empty-mcp.json");
    writeFileSync(emptyManifestPath, JSON.stringify({ mcpServers: {} }));
    const emptyManifestRun = spawnSync(
      process.execPath,
      [fileURLToPath(import.meta.url), "--mcp-file", emptyManifestPath],
      { encoding: "utf8" },
    );
    assert(
      emptyManifestRun.status === 1,
      `empty manifest: expected exit 1, got ${emptyManifestRun.status}`,
    );
    assert(
      emptyManifestRun.stderr.includes("0/0 MCP handshake probe(s) failed; 1 manifest error(s)"),
      `empty manifest: unexpected summary in stderr: ${emptyManifestRun.stderr}`,
    );

    // Regression: single real failing peer is counted exactly once
    const crashManifestPath = join(dir, "crash-mcp.json");
    writeFileSync(
      crashManifestPath,
      JSON.stringify({
        mcpServers: {
          broken: { command: process.execPath, args: [mockPath, "crash"] },
        },
      }),
    );
    const crashManifestRun = spawnSync(
      process.execPath,
      [fileURLToPath(import.meta.url), "--mcp-file", crashManifestPath],
      { encoding: "utf8" },
    );
    assert(
      crashManifestRun.status === 1,
      `crash manifest: expected exit 1, got ${crashManifestRun.status}`,
    );
    assert(
      crashManifestRun.stderr.includes("1/1 MCP handshake probe(s) failed; 0 manifest error(s)"),
      `crash manifest: unexpected summary in stderr: ${crashManifestRun.stderr}`,
    );

    // Regression: out-of-range/invalid --timeout exits 2 before launching any child
    const timeoutMarkerFile = join(dir, "timeout-should-not-start.pid");
    const markerManifestPath = join(dir, "marker-mcp.json");
    writeFileSync(
      markerManifestPath,
      JSON.stringify({
        mcpServers: {
          marker: {
            command: process.execPath,
            args: [mockPath, "mark-started", timeoutMarkerFile],
          },
        },
      }),
    );
    for (const badTimeout of ["0", "-1", "2147483648", "99999999999999999999", "1.5", "abc"]) {
      const badTimeoutRun = spawnSync(
        process.execPath,
        [fileURLToPath(import.meta.url), "--mcp-file", markerManifestPath, "--timeout", badTimeout],
        { encoding: "utf8" },
      );
      assert(
        badTimeoutRun.status === 2,
        `timeout ${badTimeout}: expected exit 2, got ${badTimeoutRun.status}`,
      );
      assert(
        badTimeoutRun.stderr.includes("usage:"),
        `timeout ${badTimeout}: expected usage in stderr, got ${badTimeoutRun.stderr}`,
      );
      assert(
        !existsSync(timeoutMarkerFile),
        `timeout ${badTimeout}: child process started despite invalid timeout`,
      );
    }
    await expectRejection(
      probeServer(
        "self/overflow-timeout",
        { command: process.execPath, args: [mockPath, "mark-started", timeoutMarkerFile] },
        MAX_TIMEOUT_MS + 1,
      ),
      "overflow-timeout",
      (err) => {
        assert(
          err.message.includes(String(MAX_TIMEOUT_MS)),
          `overflow-timeout error lacked max bound: ${err.message}`,
        );
      },
    );
    assert(
      !existsSync(timeoutMarkerFile),
      "overflow-timeout: child process started despite invalid timeout",
    );

    // Regression: largest valid setTimeout value (2147483647ms) works without TimeoutOverflowWarning
    const maxTimeoutProto = `proto-${nonce()}`;
    const maxTimeoutName = `srv-${nonce()}`;
    const maxTimeoutManifestPath = join(dir, "max-timeout-mcp.json");
    writeFileSync(
      maxTimeoutManifestPath,
      JSON.stringify({
        mcpServers: {
          fast: {
            command: process.execPath,
            args: [mockPath, "ndjson"],
            env: { MOCK_PROTOCOL_VERSION: maxTimeoutProto, MOCK_SERVER_NAME: maxTimeoutName },
          },
        },
      }),
    );
    checkCancelled();
    const maxTimeoutRun = spawnSync(
      process.execPath,
      [fileURLToPath(import.meta.url), "--mcp-file", maxTimeoutManifestPath, "--timeout", String(MAX_TIMEOUT_MS)],
      { encoding: "utf8" },
    );
    assert(
      maxTimeoutRun.status === 0,
      `max timeout: expected exit 0, got ${maxTimeoutRun.status} (stderr=${maxTimeoutRun.stderr})`,
    );
    assert(
      maxTimeoutRun.stdout.includes(`ok max-timeout-mcp.json/fast: ${maxTimeoutName}`),
      `max timeout: expected ok output, got stdout=${maxTimeoutRun.stdout}`,
    );
    assert(
      !maxTimeoutRun.stderr.includes("TimeoutOverflowWarning"),
      `max timeout: unexpected TimeoutOverflowWarning in stderr: ${maxTimeoutRun.stderr}`,
    );

    process.stdout.write("check-mcp-handshake self-test: 34/34 cases passed\n");
  } finally {
    unregisterDirCleanup();
    if (!isShuttingDown()) {
      removeSelfTestDir();
    }
  }
}

async function main() {
  const argv = process.argv.slice(2);
  const isSelfTest = argv.includes("--self-test");
  if (isSelfTest && argv.length !== 1) usage();

  let timeoutMs = DEFAULT_TIMEOUT_MS;
  let mcpFile = null;
  if (!isSelfTest) {
    for (let i = 0; i < argv.length; i += 1) {
      const arg = argv[i];
      if (arg === "--timeout") {
        if (i + 1 >= argv.length) usage();
        const raw = argv[i + 1];
        if (!/^[1-9]\d*$/.test(raw)) usage();
        timeoutMs = Number(raw);
        if (!Number.isSafeInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > MAX_TIMEOUT_MS) {
          process.stderr.write(
            `invalid --timeout ${raw}: must be an integer between 1 and ${MAX_TIMEOUT_MS}ms\n`,
          );
          usage();
        }
        i += 1;
      } else if (arg === "--mcp-file") {
        if (i + 1 >= argv.length || !argv[i + 1]) usage();
        mcpFile = argv[i + 1];
        i += 1;
      } else {
        usage();
      }
    }
  }

  const controller = createSignalController();
  controller.install();

  try {
    if (isSelfTest) {
      try {
        await runSelfTest(controller);
      } catch (err) {
        if (!controller.isShuttingDown()) throw err;
      }
      if (controller.isShuttingDown()) {
        await controller.waitForShutdown();
      }
      return;
    }

    const targets = collectManifestTargets(mcpFile);
    const manifestErrors = [];
    const probeFailures = [];
    let attempted = 0;
    for (const target of targets) {
      if (controller.isShuttingDown()) break;
      let servers;
      try {
        servers = parseManifestServers(target.pluginId, target.path);
      } catch (err) {
        manifestErrors.push(err.message);
        continue;
      }
      for (const server of servers) {
        if (controller.isShuttingDown()) break;
        attempted += 1;
        try {
          const res = await probeServer(server.label, server.config, timeoutMs);
          if (controller.isShuttingDown()) break;
          const versionSuffix =
            typeof res.serverInfo.version === "string" && res.serverInfo.version.length > 0
              ? ` ${res.serverInfo.version}`
              : "";
          process.stdout.write(
            `ok ${res.label}: ${res.serverInfo.name}${versionSuffix} (protocol ${res.protocolVersion})\n`,
          );
        } catch (err) {
          if (controller.isShuttingDown()) break;
          probeFailures.push(err.message);
        }
      }
    }

    if (controller.isShuttingDown()) {
      await controller.waitForShutdown();
      return;
    }

    if (manifestErrors.length > 0 || probeFailures.length > 0) {
      for (const err of manifestErrors) {
        process.stderr.write(`fail ${err}\n`);
      }
      for (const err of probeFailures) {
        process.stderr.write(`fail ${err}\n`);
      }
      process.stderr.write(
        `${probeFailures.length}/${attempted} MCP handshake probe(s) failed; ${manifestErrors.length} manifest error(s)\n`,
      );
      process.exit(1);
    }
  } finally {
    controller.dispose();
  }
}

main().catch((err) => {
  process.stderr.write(`${err.message}\n`);
  process.exit(1);
});
