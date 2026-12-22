#!/usr/bin/env node
import { execFileSync, spawn } from "node:child_process"
import fs from "node:fs"
import http from "node:http"
import path from "node:path"
import { fileURLToPath } from "node:url"

const scriptPath = fileURLToPath(import.meta.url)
const DEFAULT_HOST = "127.0.0.1"
const DEFAULT_URL_HOST = "localhost"
const IDLE_TIMEOUT_MS = Number(process.env.DSTACK_VISUAL_PROBE_IDLE_TIMEOUT_MS) || 30 * 60 * 1000
const LIFECYCLE_CHECK_MS = Number(process.env.DSTACK_VISUAL_PROBE_LIFECYCLE_CHECK_MS) || 60 * 1000

function usage() {
  return [
    "Usage:",
    "  node visual-probe-server.js start --root <dir> [--host 127.0.0.1] [--port 0] [--foreground] [--owner-pid <pid>]",
    "  node visual-probe-server.js stop --root <dir>",
    "  node visual-probe-server.js status --root <dir>",
  ].join("\n")
}

function parseArgs(argv) {
  const command = argv[2]
  const options = {
    command,
    host: DEFAULT_HOST,
    port: 0,
    foreground: false,
  }

  for (let i = 3; i < argv.length; i++) {
    const arg = argv[i]
    if (arg === "--root") {
      options.root = argv[++i]
    } else if (arg === "--host") {
      options.host = argv[++i]
    } else if (arg === "--port") {
      options.port = Number(argv[++i])
    } else if (arg === "--foreground") {
      options.foreground = true
    } else if (arg === "--owner-pid") {
      options.ownerPid = Number(argv[++i])
    } else {
      throw new Error(`Unknown argument: ${arg}`)
    }
  }

  if (!["start", "serve", "stop", "status"].includes(command)) {
    throw new Error(usage())
  }
  if (!options.root) {
    throw new Error("--root is required")
  }
  if (!Number.isInteger(options.port) || options.port < 0 || options.port > 65535) {
    throw new Error("--port must be an integer from 0 to 65535")
  }
  if (options.ownerPid !== undefined && (!Number.isInteger(options.ownerPid) || options.ownerPid <= 1)) {
    throw new Error("--owner-pid must be an integer greater than 1")
  }

  options.root = path.resolve(options.root)
  options.screensDir = path.join(options.root, "screens")
  options.stateDir = path.join(options.root, "state")
  options.claimDir = path.join(options.stateDir, "server-owner")
  options.pidFile = path.join(options.stateDir, "server.pid")
  options.infoFile = path.join(options.stateDir, "display-info.json")
  options.logFile = path.join(options.stateDir, "server.log")
  return options
}

function ensureDirs(options) {
  fs.mkdirSync(options.screensDir, { recursive: true })
  fs.mkdirSync(options.stateDir, { recursive: true })
}

function jsonOut(value) {
  process.stdout.write(`${JSON.stringify(value)}\n`)
}

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, "utf8"))
}

function processAlive(pid) {
  if (!pid || !Number.isInteger(pid)) return false
  try {
    process.kill(pid, 0)
    if (process.platform === "linux" && fs.existsSync("/proc/self/stat")) {
      const stat = fs.readFileSync(`/proc/${pid}/stat`, "utf8")
      return !["Z", "X"].includes(stat[stat.lastIndexOf(")") + 2])
    }
    return true
  } catch (error) {
    if (error.code === "ESRCH" || error.code === "ENOENT") return false
    if (error.code === "EPERM" || error.code === "EACCES") return true
    throw error
  }
}

function processArgs(pid) {
  try {
    return execFileSync("ps", ["-ww", "-p", String(pid), "-o", "args="], {
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
    }).trim()
  } catch {
    return null
  }
}

function ownsServerProcess(options, pid, allowLauncher = false) {
  const claimed = fs.existsSync(path.join(options.claimDir, String(pid)))
  if (!claimed && fs.existsSync(options.claimDir)) return false
  const args = processArgs(pid)
  if (args === null) return claimed
  if (claimed && args.includes(`${path.basename(scriptPath)} start `) && (allowLauncher || args.includes("--foreground"))) return true
  return args.includes(`${scriptPath} serve --root ${options.root} --host `)
}

function resolveOwnerPid() {
  const parentPid = process.ppid
  if (!parentPid || parentPid <= 1) return null
  try {
    const grandparent = Number(execFileSync("ps", ["-o", "ppid=", "-p", String(parentPid)], {
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
    }).trim())
    if (Number.isInteger(grandparent) && grandparent > 1) return grandparent
  } catch {
    // Fall back to the direct parent when grandparent lookup is unavailable.
  }
  return parentPid
}

function readPid(options) {
  try {
    const pid = Number(fs.readFileSync(options.pidFile, "utf8").trim())
    return Number.isInteger(pid) && pid > 1 && pid <= 2_147_483_647 ? pid : null
  } catch (error) {
    if (error.code === "ENOENT") return null
    throw error
  }
}

function getRunningInfo(options) {
  const pid = readPid(options)
  if (!processAlive(pid)) return null
  if (!ownsServerProcess(options, pid)) return null
  let info
  try {
    info = readJson(options.infoFile)
  } catch (error) {
    if (error.code === "ENOENT" || error instanceof SyntaxError) return null
    throw error
  }
  if (info?.pid !== pid || info.root !== options.root || info.status !== "running" ||
      info.state_dir !== options.stateDir || info.screen_dir !== options.screensDir ||
      typeof info.host !== "string" || !info.host ||
      !Number.isInteger(info.port) || info.port <= 0 || info.port > 65535 ||
      info.url !== `http://${DEFAULT_URL_HOST}:${info.port}`) return null
  return info
}

function newestScreen(options) {
  if (!fs.existsSync(options.screensDir)) return null
  const files = fs.readdirSync(options.screensDir)
    .filter((file) => file.endsWith(".html"))
    .map((file) => {
      const filePath = path.join(options.screensDir, file)
      return { filePath, mtimeMs: fs.statSync(filePath).mtimeMs }
    })
    .sort((a, b) => b.mtimeMs - a.mtimeMs)
  return files[0]?.filePath ?? null
}

function isFullDocument(html) {
  const trimmed = html.trimStart().toLowerCase()
  return trimmed.startsWith("<!doctype") || trimmed.startsWith("<html")
}

// The version holds only numeric file identity, so the newest screen's file
// name, which may hold markup, never reaches the served HTML.
function screenVersion(options) {
  const screen = newestScreen(options)
  if (!screen) return { version: "none" }
  const { dev, ino, mtimeMs } = fs.statSync(screen)
  return { version: `${dev}-${ino}-${mtimeMs}` }
}

function refreshScript(options) {
  const currentVersion = screenVersion(options).version
  return `<script>
(function(){
  var currentVersion = "${currentVersion}";
  async function checkForVisualProbeUpdate() {
    try {
      var response = await fetch("/version", { cache: "no-store" });
      if (!response.ok) return;
      var nextVersion = await response.json();
      if (nextVersion.version !== currentVersion) {
        window.location.reload();
      }
    } catch (error) {
      // Keep the current sketch visible if the transient version check fails.
    }
  }
  setInterval(checkForVisualProbeUpdate, 1000);
})();
</script>`
}

function wrapFragment(options, content) {
  return `<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>DStack Brainstorm Visual Probe</title>
  <style>
    body { margin: 0; font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif; background: #f7f7f8; color: #1f2328; }
    header { padding: 10px 18px; border-bottom: 1px solid #d8dee4; background: #fff; color: #57606a; font-size: 13px; }
    main { padding: 24px; }
  </style>
</head>
<body>
  <header>DStack Brainstorm Visual Probe - directional sketch, reply in chat</header>
  <main>${content}</main>
  ${refreshScript(options)}
</body>
</html>`
}

function injectRefresh(options, html) {
  if (html.includes("</body>")) {
    return html.replace("</body>", `${refreshScript(options)}\n</body>`)
  }
  return `${html}\n${refreshScript(options)}`
}

function renderPage(options) {
  const screen = newestScreen(options)
  if (!screen) {
    return wrapFragment(options, "<h1>Waiting for a visual probe...</h1><p>The agent will update this page when a sketch is ready.</p>")
  }
  const html = fs.readFileSync(screen, "utf8")
  return isFullDocument(html) ? injectRefresh(options, html) : wrapFragment(options, html)
}

function safeFileResponse(options, req, res) {
  let name
  try {
    name = decodeURIComponent(req.url.slice("/files/".length))
  } catch {
    res.writeHead(400)
    res.end("Bad request")
    return
  }
  const filePath = path.join(options.screensDir, path.basename(name))
  if (!fs.existsSync(filePath)) {
    res.writeHead(404)
    res.end("Not found")
    return
  }
  res.writeHead(200, { "Content-Type": contentType(filePath) })
  res.end(fs.readFileSync(filePath))
}

function contentType(filePath) {
  const ext = path.extname(filePath).toLowerCase()
  if (ext === ".svg") return "image/svg+xml"
  if (ext === ".png") return "image/png"
  if (ext === ".jpg" || ext === ".jpeg") return "image/jpeg"
  if (ext === ".gif") return "image/gif"
  if (ext === ".html") return "text/html; charset=utf-8"
  if (ext === ".css") return "text/css; charset=utf-8"
  if (ext === ".js") return "text/javascript; charset=utf-8"
  return "application/octet-stream"
}

function publish(file, text) {
  const pending = `${file}.${process.pid}.tmp`
  fs.writeFileSync(pending, text)
  fs.renameSync(pending, file)
}

async function claimServer(options) {
  const candidate = fs.mkdtempSync(path.join(options.stateDir, "claim-"))
  try {
    fs.writeFileSync(path.join(candidate, String(process.pid)), "")
    const deadline = Date.now() + 5000
    while (Date.now() < deadline) {
      const running = getRunningInfo(options)
      if (running) return running
      try {
        fs.renameSync(candidate, options.claimDir)
        return null
      } catch (error) {
        if (!["EEXIST", "ENOTEMPTY", "EPERM"].includes(error.code)) throw error
      }
      try {
        const [marker] = fs.readdirSync(options.claimDir)
        const pid = Number(marker)
        if (!marker || (/^\d+$/.test(marker) && (!processAlive(pid) || !ownsServerProcess(options, pid, true)))) {
          if (marker) fs.rmSync(path.join(options.claimDir, marker), { force: true })
          fs.rmdirSync(options.claimDir)
          continue
        }
      } catch (error) {
        if (!["ENOENT", "ENOTEMPTY", "EEXIST"].includes(error.code)) throw error
      }
      await new Promise((resolve) => setTimeout(resolve, 50))
    }
    throw new Error(`Timed out waiting for server owner in ${options.stateDir}`)
  } finally {
    fs.rmSync(candidate, { recursive: true, force: true })
  }
}

async function start(options) {
  ensureDirs(options)
  options.ownerPid = options.ownerPid ?? resolveOwnerPid()
  const running = await claimServer(options)
  if (running) {
    jsonOut({ ...running, status: "running" })
    return
  }

  fs.rmSync(options.pidFile, { force: true })
  fs.rmSync(options.infoFile, { force: true })

  if (options.foreground) {
    await serve(options)
    return
  }

  const logFd = fs.openSync(options.logFile, "a")
  const child = spawn(process.execPath, [
    scriptPath,
    "serve",
    "--root",
    options.root,
    "--host",
    options.host,
    "--port",
    String(options.port),
    ...(options.ownerPid ? ["--owner-pid", String(options.ownerPid)] : []),
  ], {
    detached: true,
    stdio: ["ignore", logFd, logFd],
  })
  child.unref()
  fs.closeSync(logFd)

  const started = await waitForInfo(options, child.pid)
  if (!started) {
    child.kill()
    throw new Error(`Server failed to start. See ${options.logFile}`)
  }
  jsonOut({ ...started, status: "started" })
}

async function waitForInfo(options, pid) {
  for (let i = 0; i < 100; i++) {
    if (!processAlive(pid)) return null
    const info = getRunningInfo(options)
    if (info?.pid === pid) return info
    await new Promise((resolve) => setTimeout(resolve, 50))
  }
  return null
}

async function serve(options) {
  ensureDirs(options)
  if (options.command === "serve") {
    fs.renameSync(
      path.join(options.claimDir, String(process.ppid)),
      path.join(options.claimDir, String(process.pid)),
    )
  }

  let lastActivity = Date.now()
  const touch = () => {
    lastActivity = Date.now()
  }

  const server = http.createServer((req, res) => {
    if (req.method === "GET" && req.url === "/") {
      touch()
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" })
      res.end(renderPage(options))
      return
    }
    if (req.method === "GET" && req.url === "/version") {
      touch()
      res.writeHead(200, {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "no-store",
      })
      res.end(`${JSON.stringify(screenVersion(options))}\n`)
      return
    }
    if (req.method === "GET" && req.url.startsWith("/files/")) {
      touch()
      safeFileResponse(options, req, res)
      return
    }
    res.writeHead(404)
    res.end("Not found")
  })

  server.listen(options.port, options.host, () => {
    const address = server.address()
    const port = typeof address === "object" && address ? address.port : options.port
    const info = {
      status: "running",
      root: options.root,
      host: options.host,
      port,
      url: `http://${DEFAULT_URL_HOST}:${port}`,
      screen_dir: options.screensDir,
      state_dir: options.stateDir,
      pid: process.pid,
      owner_pid: options.ownerPid ?? null,
    }
    publish(options.pidFile, `${process.pid}\n`)
    publish(options.infoFile, `${JSON.stringify(info, null, 2)}\n`)
    console.log(JSON.stringify(info))
  })

  const idleTimer = setInterval(() => {
    if (options.ownerPid && !processAlive(options.ownerPid)) {
      server.close(() => process.exit(0))
    } else if (Date.now() - lastActivity > IDLE_TIMEOUT_MS) {
      server.close(() => process.exit(0))
    }
  }, LIFECYCLE_CHECK_MS)
  idleTimer.unref()
}

async function stop(options) {
  const pid = readPid(options)
  if (!processAlive(pid)) {
    fs.rmSync(options.pidFile, { force: true })
    jsonOut({ status: "stopped", root: options.root })
    return
  }
  if (!ownsServerProcess(options, pid)) {
    fs.rmSync(options.pidFile, { force: true })
    jsonOut({ status: "stopped", root: options.root })
    return
  }

  process.kill(pid)
  for (let i = 0; i < 20; i++) {
    if (!processAlive(pid)) break
    await new Promise((resolve) => setTimeout(resolve, 100))
  }
  if (processAlive(pid)) {
    try {
      process.kill(pid, "SIGKILL")
    } catch {
      // Process may have exited between the liveness check and kill.
    }
  }

  fs.rmSync(options.pidFile, { force: true })
  jsonOut({ status: "stopped", root: options.root })
}

function status(options) {
  const info = getRunningInfo(options)
  if (!info) {
    jsonOut({ status: "stopped", root: options.root })
    return
  }
  jsonOut({ ...info, status: "running" })
}

async function main() {
  try {
    const options = parseArgs(process.argv)
    if (options.command === "start") await start(options)
    else if (options.command === "serve") await serve(options)
    else if (options.command === "stop") await stop(options)
    else if (options.command === "status") status(options)
  } catch (error) {
    console.error(error.message)
    process.exit(1)
  }
}

await main()
