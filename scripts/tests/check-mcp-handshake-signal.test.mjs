import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const SCRIPT_PATH = resolve(
  dirname(fileURLToPath(import.meta.url)),
  "..",
  "check-mcp-handshake.mjs",
);

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function readPidFile(path) {
  try {
    const raw = readFileSync(path, "utf8").trim();
    if (!/^\d+$/.test(raw)) return null;
    const pid = Number.parseInt(raw, 10);
    return Number.isInteger(pid) && pid > 0 ? pid : null;
  } catch {
    return null;
  }
}

function isPidAlive(pid) {
  if (!Number.isInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
  } catch (err) {
    return err?.code !== "ESRCH";
  }
  try {
    const stat = readFileSync(`/proc/${pid}/stat`, "utf8");
    const closeParen = stat.lastIndexOf(")");
    if (closeParen !== -1) {
      const state = stat.slice(closeParen + 2).trim().split(/\s+/)[0];
      if (state === "Z" || state === "X") return false;
    }
  } catch {
  }
  return true;
}

function findSelfTestDirs(rootDir) {
  try {
    return readdirSync(rootDir)
      .filter((name) => name.startsWith("mcp-handshake-self-test-"))
      .map((name) => join(rootDir, name));
  } catch {
    return [];
  }
}

function listRemainingTempEntries(rootDir) {
  try {
    return readdirSync(rootDir).filter(
      (name) =>
        name.startsWith("mcp-handshake-self-test-") || name.startsWith("mcp-handshake-"),
    );
  } catch {
    return [];
  }
}

async function waitForHangPids(rootDir, child, isClosed, timeoutMs = 15000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline && !isClosed()) {
    for (const dir of findSelfTestDirs(rootDir)) {
      const wrapperPid = readPidFile(join(dir, "wrapper-hang.pid"));
      const descendantPid = readPidFile(join(dir, "descendant-hang.pid"));
      if (wrapperPid !== null && descendantPid !== null) {
        return { selfTestDir: dir, wrapperPid, descendantPid };
      }
    }
    await sleep(10);
  }
  return null;
}

async function waitForSelfTestDir(rootDir, isClosed, timeoutMs = 10000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline && !isClosed()) {
    const dirs = findSelfTestDirs(rootDir);
    if (dirs.length > 0) return dirs[0];
    await sleep(5);
  }
  return null;
}

function spawnSelfTest(tempRoot) {
  const child = spawn(process.execPath, [SCRIPT_PATH, "--self-test"], {
    stdio: ["ignore", "pipe", "pipe"],
    env: {
      ...process.env,
      TMPDIR: tempRoot,
      TMP: tempRoot,
      TEMP: tempRoot,
    },
  });
  let stdout = "";
  let stderr = "";
  let closed = false;
  let exitCode = null;
  let exitSignal = null;
  child.stdout.on("data", (chunk) => {
    stdout += chunk.toString("utf8");
  });
  child.stderr.on("data", (chunk) => {
    stderr += chunk.toString("utf8");
  });
  const closePromise = new Promise((resolveClose) => {
    child.once("close", (code, sig) => {
      closed = true;
      exitCode = code;
      exitSignal = sig;
      resolveClose();
    });
  });
  return {
    child,
    closePromise,
    isClosed: () => closed,
    getResult: () => ({ exitCode, exitSignal, stdout, stderr }),
  };
}

async function awaitCloseWithTimeout(proc, timeoutMs = 10000) {
  const timer = setTimeout(() => {
    if (!proc.isClosed()) {
      try {
        proc.child.kill("SIGKILL");
      } catch {
      }
    }
  }, timeoutMs);
  try {
    await proc.closePromise;
  } finally {
    clearTimeout(timer);
  }
}

async function runInterruptScenario(signal, expectedCode, { repeat = false } = {}) {
  const tempRoot = mkdtempSync(join(tmpdir(), "mcp-selftest-signal-case-"));
  const proc = spawnSelfTest(tempRoot);
  let recordedPids = [];
  try {
    const found = await waitForHangPids(tempRoot, proc.child, proc.isClosed);
    const resultBefore = proc.getResult();
    assert.ok(
      found !== null,
      `${signal}: timed out waiting for wrapper-hang.pid and descendant-hang.pid (stdout=${resultBefore.stdout} stderr=${resultBefore.stderr})`,
    );
    recordedPids = [found.descendantPid, found.wrapperPid];
    assert.notEqual(
      found.wrapperPid,
      found.descendantPid,
      `${signal}: wrapper and descendant recorded identical PIDs`,
    );
    assert.ok(isPidAlive(found.wrapperPid), `${signal}: wrapper PID ${found.wrapperPid} not alive before signal`);
    assert.ok(isPidAlive(found.descendantPid), `${signal}: descendant PID ${found.descendantPid} not alive before signal`);

    proc.child.kill(signal);
    if (repeat) {
      await sleep(10);
      if (!proc.isClosed()) {
        try {
          proc.child.kill(signal);
        } catch {
        }
      }
      await sleep(10);
      if (!proc.isClosed()) {
        try {
          proc.child.kill(signal === "SIGINT" ? "SIGTERM" : "SIGINT");
        } catch {
        }
      }
    }

    await awaitCloseWithTimeout(proc);
    const { exitCode, exitSignal, stdout, stderr } = proc.getResult();
    assert.equal(
      exitCode,
      expectedCode,
      `${signal}: expected exit ${expectedCode}, got code=${exitCode} signal=${exitSignal} (stdout=${stdout} stderr=${stderr})`,
    );
    assert.equal(exitSignal, null, `${signal}: expected exit signal null, got ${exitSignal}`);

    for (const pid of recordedPids) {
      assert.ok(!isPidAlive(pid), `${signal}: recorded PID ${pid} remained alive after exit`);
    }

    const leftover = listRemainingTempEntries(tempRoot);
    assert.deepEqual(
      leftover,
      [],
      `${signal}: temporary directories were not cleaned up: ${leftover.join(", ")}`,
    );
  } finally {
    if (!proc.isClosed()) {
      try {
        proc.child.kill("SIGKILL");
      } catch {
      }
      await proc.closePromise;
    }
    for (const pid of recordedPids) {
      if (isPidAlive(pid)) {
        try {
          process.kill(pid, "SIGKILL");
        } catch {
        }
      }
    }
    if (existsSync(tempRoot)) {
      rmSync(tempRoot, { recursive: true, force: true });
    }
  }
}

test("self-test cleans up detached fixture tree and temp dirs on SIGINT", async () => {
  await runInterruptScenario("SIGINT", 130);
});

test("self-test cleans up detached fixture tree and temp dirs on SIGTERM", async () => {
  await runInterruptScenario("SIGTERM", 143);
});

test("self-test handles repeated signals idempotently and preserves first exit code", async () => {
  await runInterruptScenario("SIGINT", 130, { repeat: true });
});

test("self-test cleans up temp dir when interrupted during setup", async () => {
  const tempRoot = mkdtempSync(join(tmpdir(), "mcp-selftest-signal-setup-"));
  const proc = spawnSelfTest(tempRoot);
  let recordedPids = [];
  try {
    const selfTestDir = await waitForSelfTestDir(tempRoot, proc.isClosed);
    const before = proc.getResult();
    assert.ok(
      selfTestDir !== null,
      `setup interrupt: self-test temp dir was not created (stdout=${before.stdout} stderr=${before.stderr})`,
    );
    proc.child.kill("SIGTERM");
    await awaitCloseWithTimeout(proc);

    const { exitCode, exitSignal, stdout, stderr } = proc.getResult();
    assert.equal(
      exitCode,
      143,
      `setup interrupt: expected exit 143, got code=${exitCode} signal=${exitSignal} (stdout=${stdout} stderr=${stderr})`,
    );
    assert.equal(exitSignal, null, `setup interrupt: expected exit signal null, got ${exitSignal}`);

    for (const name of ["wrapper-hang.pid", "descendant-hang.pid", "wrapper-ok.pid", "descendant-ok.pid"]) {
      const pid = readPidFile(join(selfTestDir, name));
      if (pid !== null) recordedPids.push(pid);
    }
    for (const pid of recordedPids) {
      assert.ok(!isPidAlive(pid), `setup interrupt: PID ${pid} remained alive after exit`);
    }

    const leftover = listRemainingTempEntries(tempRoot);
    assert.deepEqual(
      leftover,
      [],
      `setup interrupt: temporary directories were not cleaned up: ${leftover.join(", ")}`,
    );
  } finally {
    if (!proc.isClosed()) {
      try {
        proc.child.kill("SIGKILL");
      } catch {
      }
      await proc.closePromise;
    }
    for (const pid of recordedPids) {
      if (isPidAlive(pid)) {
        try {
          process.kill(pid, "SIGKILL");
        } catch {
        }
      }
    }
    if (existsSync(tempRoot)) {
      rmSync(tempRoot, { recursive: true, force: true });
    }
  }
});
