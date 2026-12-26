import assert from "node:assert/strict"
import { execFile, spawn } from "node:child_process"
import fs from "node:fs"
import http from "node:http"
import os from "node:os"
import path from "node:path"
import { afterEach, test } from "node:test"
import { fileURLToPath } from "node:url"

const SCRIPT_PATH = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
  "..",
  "plugins",
  "dstack-core",
  "skills",
  "brainstorm",
  "scripts",
  "visual-probe-server.js",
)

const tempRoots = []

function makeRoot(name) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), `visual-probe-test-${name}-`))
  tempRoots.push(root)
  return root
}

function runCli(args, env = {}) {
  return new Promise((resolve) => {
    const child = execFile(
      process.execPath,
      [SCRIPT_PATH, ...args],
      {
        env: {
          ...process.env,
          DSTACK_VISUAL_PROBE_IDLE_TIMEOUT_MS: "15000",
          DSTACK_VISUAL_PROBE_LIFECYCLE_CHECK_MS: "1000",
          ...env,
        },
        timeout: 15000,
      },
      (error, stdout, stderr) => {
        resolve({
          code: error ? error.code ?? 1 : 0,
          stdout: stdout.trim(),
          stderr: stderr.trim(),
        })
      },
    )
    child.on("error", () => {})
  })
}

function spawnStart(args, env = {}) {
  return new Promise((resolve) => {
    const child = spawn(process.execPath, [SCRIPT_PATH, "start", ...args], {
      env: {
        ...process.env,
        DSTACK_VISUAL_PROBE_IDLE_TIMEOUT_MS: "15000",
        DSTACK_VISUAL_PROBE_LIFECYCLE_CHECK_MS: "1000",
        ...env,
      },
      stdio: ["ignore", "pipe", "pipe"],
    })
    let stdout = ""
    let stderr = ""
    child.stdout.on("data", (chunk) => {
      stdout += chunk
    })
    child.stderr.on("data", (chunk) => {
      stderr += chunk
    })
    child.on("close", (code) => {
      resolve({ code, stdout: stdout.trim(), stderr: stderr.trim() })
    })
  })
}

function processAlive(pid) {
  if (!Number.isInteger(pid) || pid <= 0) return false
  try {
    process.kill(pid, 0)
    return true
  } catch (error) {
    return error?.code === "EPERM"
  }
}

async function waitForExit(pid, timeoutMs = 3000) {
  const deadline = Date.now() + timeoutMs
  while (Date.now() < deadline) {
    if (!processAlive(pid)) return true
    await new Promise((r) => setTimeout(r, 25))
  }
  return !processAlive(pid)
}

function httpGetStatus(url) {
  return new Promise((resolve, reject) => {
    const req = http.get(url, (res) => {
      res.resume()
      res.on("end", () => resolve(res.statusCode))
    })
    req.on("error", reject)
    req.setTimeout(3000, () => {
      req.destroy(new Error("Request timed out"))
    })
  })
}

afterEach(async () => {
  while (tempRoots.length > 0) {
    const root = tempRoots.pop()
    await runCli(["stop", "--root", root])
    fs.rmSync(root, { recursive: true, force: true })
  }
})

test("concurrent starts on the same empty root share one server", async () => {
  for (let trial = 0; trial < 3; trial++) {
    const root = makeRoot(`concurrent-${trial}`)
    const [a, b] = await Promise.all([
      spawnStart(["--root", root, "--owner-pid", String(process.pid)]),
      spawnStart(["--root", root, "--owner-pid", String(process.pid)]),
    ])

    assert.equal(a.code, 0, `caller A failed: ${a.stderr}`)
    assert.equal(b.code, 0, `caller B failed: ${b.stderr}`)

    const infoA = JSON.parse(a.stdout)
    const infoB = JSON.parse(b.stdout)

    assert.equal(infoA.pid, infoB.pid, `expected same PID on trial ${trial}`)
    assert.equal(infoA.port, infoB.port, `expected same port on trial ${trial}`)
    assert.equal(infoA.url, infoB.url, `expected same URL on trial ${trial}`)
    assert.ok(processAlive(infoA.pid), "server PID should be alive")

    const statuses = [infoA.status, infoB.status].sort()
    assert.deepEqual(statuses, ["running", "started"])

    const httpStatus = await httpGetStatus(`${infoA.url}/version`)
    assert.equal(httpStatus, 200)

    const logPath = path.join(root, "state", "server.log")
    const logLines = fs
      .readFileSync(logPath, "utf8")
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean)
    const startedPids = logLines
      .map((line) => {
        try {
          return JSON.parse(line).pid
        } catch {
          return null
        }
      })
      .filter((pid) => Number.isInteger(pid))
    assert.deepEqual(
      startedPids,
      [infoA.pid],
      `expected exactly one server started in server.log on trial ${trial}, got: ${logLines.join(" | ")}`,
    )

    const stopRes = await runCli(["stop", "--root", root])
    assert.equal(stopRes.code, 0, stopRes.stderr)
    assert.equal(await waitForExit(infoA.pid), true, "server PID should exit after stop")

    const statusRes = await runCli(["status", "--root", root])
    assert.equal(statusRes.code, 0)
    assert.equal(JSON.parse(statusRes.stdout).status, "stopped")
  }
})

test("two separate roots start independently", async () => {
  const rootA = makeRoot("separate-a")
  const rootB = makeRoot("separate-b")

  const [resA, resB] = await Promise.all([
    spawnStart(["--root", rootA, "--owner-pid", String(process.pid)]),
    spawnStart(["--root", rootB, "--owner-pid", String(process.pid)]),
  ])

  assert.equal(resA.code, 0, resA.stderr)
  assert.equal(resB.code, 0, resB.stderr)

  const infoA = JSON.parse(resA.stdout)
  const infoB = JSON.parse(resB.stdout)

  assert.notEqual(infoA.pid, infoB.pid)
  assert.notEqual(infoA.port, infoB.port)
  assert.equal(await httpGetStatus(`${infoA.url}/version`), 200)
  assert.equal(await httpGetStatus(`${infoB.url}/version`), 200)

  await runCli(["stop", "--root", rootA])
  assert.equal(await waitForExit(infoA.pid), true)
  assert.equal(processAlive(infoB.pid), true)
  assert.equal(await httpGetStatus(`${infoB.url}/version`), 200)

  await runCli(["stop", "--root", rootB])
  assert.equal(await waitForExit(infoB.pid), true)
})

test("stale or partially written readiness records cannot count as success", async () => {
  const root = makeRoot("stale-record")
  const stateDir = path.join(root, "state")
  fs.mkdirSync(stateDir, { recursive: true })

  fs.writeFileSync(path.join(stateDir, "server.pid"), "999999\n")
  fs.writeFileSync(path.join(stateDir, "display-info.json"), '{"pid": 999999, "port":')

  const statusBefore = await runCli(["status", "--root", root])
  assert.equal(statusBefore.code, 0)
  assert.equal(JSON.parse(statusBefore.stdout).status, "stopped")

  const startRes = await runCli(["start", "--root", root, "--owner-pid", String(process.pid)])
  assert.equal(startRes.code, 0, startRes.stderr)
  const info = JSON.parse(startRes.stdout)
  assert.equal(info.status, "started")
  assert.equal(info.root, root)
  assert.notEqual(info.pid, 999999)
  assert.equal(await httpGetStatus(`${info.url}/version`), 200)
})

test("restart succeeds after a failed bind", async () => {
  const root = makeRoot("failed-bind")
  const blocker = http.createServer((_req, res) => {
    res.writeHead(200)
    res.end("busy")
  })
  await new Promise((resolve) => blocker.listen(0, "127.0.0.1", resolve))
  const busyPort = blocker.address().port

  try {
    const failed = await runCli([
      "start",
      "--root",
      root,
      "--port",
      String(busyPort),
      "--owner-pid",
      String(process.pid),
    ])
    assert.notEqual(failed.code, 0, "expected start to fail when port is busy")
    assert.equal(
      fs.existsSync(path.join(root, "state", "start.lock")),
      false,
      "startup lock should be released after failed bind",
    )
  } finally {
    await new Promise((resolve) => blocker.close(resolve))
  }

  const retry = await runCli([
    "start",
    "--root",
    root,
    "--port",
    String(busyPort),
    "--owner-pid",
    String(process.pid),
  ])
  assert.equal(retry.code, 0, retry.stderr)
  const info = JSON.parse(retry.stdout)
  assert.equal(info.port, busyPort)
  assert.equal(await httpGetStatus(`${info.url}/version`), 200)
})

test("restart reclaims an abandoned startup lock from a dead owner", async () => {
  const root = makeRoot("abandoned-lock")
  const stateDir = path.join(root, "state")
  fs.mkdirSync(stateDir, { recursive: true })
  fs.writeFileSync(
    path.join(stateDir, "start.lock"),
    `${JSON.stringify({
      pid: 999999,
      child_pid: 999998,
      token: "abandoned-test-token",
      started_at: Date.now() - 10_000,
    })}\n`,
  )

  const startRes = await runCli(["start", "--root", root, "--owner-pid", String(process.pid)])
  assert.equal(startRes.code, 0, startRes.stderr)
  const info = JSON.parse(startRes.stdout)
  assert.equal(info.status, "started")
  assert.equal(await httpGetStatus(`${info.url}/version`), 200)
  assert.equal(
    fs.existsSync(path.join(stateDir, "start.lock")),
    false,
    "startup lock should be cleaned up after restart",
  )
})
