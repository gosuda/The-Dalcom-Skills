# Visual companion (interactive)

Use only in `visual` mode after user approval for interactive browser selection (`model+human`; offer once). Use `references/visual-probes.md` for display-only chat feedback. Requires exact Bun `1.4.5` (`zero` npm dependencies).

## Procedure

1. Runtime & managed-process gate: require `bun --version` == `1.4.5` and a host managed-process primitive supporting named launch, readiness output, status, and stop (never shell `&`, `nohup`, PID files, `/proc`, or ad hoc signals); otherwise return `runtime-unavailable` with no session.
2. Create a never-reused `0700` project-local session (rejecting symlinks, non-dirs, and parent escapes; retain all created session data and never recursively delete `/tmp` or `.dstack`):

```sh
IDLE_TIMEOUT_MINUTES="${IDLE_TIMEOUT_MINUTES:-240}"
case "$IDLE_TIMEOUT_MINUTES" in
  ''|*[!0-9]*) printf '%s\n' 'idle timeout must be an integer from 1 through 1440' >&2; exit 1 ;;
esac
if [ "$IDLE_TIMEOUT_MINUTES" -lt 1 ] || [ "$IDLE_TIMEOUT_MINUTES" -gt 1440 ]; then
  printf '%s\n' 'idle timeout must be an integer from 1 through 1440' >&2
  exit 1
fi
SESSION_ID="$(bun -e 'import { randomBytes } from "node:crypto"; process.stdout.write(randomBytes(12).toString("hex"))')"
case "$SESSION_ID" in (*[!0-9a-f]*|'') printf '%s\n' 'session ID generation failed' >&2; exit 1;; esac
PROCESS_NAME="visual-brainstorm-companion-$SESSION_ID"
IDLE_TIMEOUT_MS="$((IDLE_TIMEOUT_MINUTES * 60000))"
umask 077
if ! SESSION_DIR="$(PROJECT_DIR="$PROJECT_DIR" SESSION_ID="$SESSION_ID" bun -e '
  import { lstat, mkdir, realpath } from "node:fs/promises";
  import { basename, dirname, join, resolve } from "node:path";

  const projectInput = process.env.PROJECT_DIR;
  const sessionId = process.env.SESSION_ID;
  if (!projectInput) throw new Error("PROJECT_DIR is required");
  if (!sessionId || !/^[0-9a-f]{24}$/.test(sessionId)) throw new Error("invalid session ID");

  const projectDir = await realpath(resolve(projectInput));
  const projectStat = await lstat(projectDir);
  if (!projectStat.isDirectory() || projectStat.isSymbolicLink()) throw new Error("invalid project directory");

  async function secureContainer(parent: string, name: string): Promise<string> {
 const candidate = join(parent, name);
 try {
   await mkdir(candidate, { mode: 0o700 });
 } catch (error) {
   if (!error || typeof error !== "object" || !("code" in error) || error.code !== "EEXIST") throw error;
 }
 const stat = await lstat(candidate);
 if (!stat.isDirectory() || stat.isSymbolicLink()) throw new Error(`${name} must be a real directory`);
 const canonical = await realpath(candidate);
 if (dirname(canonical) !== parent || basename(canonical) !== name) throw new Error(`${name} escapes its direct parent`);
 return canonical;
  }

 const dstackDir = await secureContainer(projectDir, ".dstack");
 const brainstormDir = await secureContainer(dstackDir, "brainstorm");
  const sessionName = `session-${sessionId}`;
  const sessionDir = join(brainstormDir, sessionName);
  await mkdir(sessionDir, { mode: 0o700 });
  const canonicalSession = await realpath(sessionDir);
  if (dirname(canonicalSession) !== brainstormDir || basename(canonicalSession) !== sessionName) throw new Error("session escapes brainstorm directory");
  await mkdir(join(canonicalSession, "screens"), { mode: 0o700 });
  await mkdir(join(canonicalSession, "state"), { mode: 0o700 });
  process.stdout.write(canonicalSession);
')"; then
  printf '%s\n' 'secure project-local session creation failed' >&2
  exit 1
fi

```

3. Run `<skill-dir>/scripts/visual-companion-server.ts` in place without copying/editing, and write `$SESSION_DIR/publish-fragment.ts` and `$SESSION_DIR/read-events.ts` via file-creation tool (never shell interpolation):

`$SESSION_DIR/publish-fragment.ts`:

```ts
import { constants } from "node:fs";
import { lstat, open, realpath, rename } from "node:fs/promises";
import { basename, dirname, join, resolve } from "node:path";
import { TextDecoder } from "node:util";

const MAX_INFO = 16 * 1024;
const MAX_FRAGMENT = 1024 * 1024;
const decoder = new TextDecoder("utf-8", { fatal: true });

async function readBounded(path: string, maximum: number): Promise<string> {
  const handle = await open(path, constants.O_RDONLY | constants.O_NOFOLLOW);
  try {
 const before = await handle.stat({ bigint: true });
 if (!before.isFile() || before.nlink !== 1n || before.size > BigInt(maximum)) throw new Error("file rejected");
 const length = Number(before.size);
 const bytes = Buffer.alloc(length + 1);
 let offset = 0;
 while (offset < bytes.byteLength) {
   const result = await handle.read(bytes, offset, bytes.byteLength - offset, offset);
   if (result.bytesRead === 0) break;
   offset += result.bytesRead;
 }
 const after = await handle.stat({ bigint: true });
 if (
   offset !== length ||
   !after.isFile() ||
   after.nlink !== 1n ||
   after.dev !== before.dev ||
   after.ino !== before.ino ||
   after.size !== before.size ||
   after.mtimeNs !== before.mtimeNs ||
   after.ctimeNs !== before.ctimeNs
 ) throw new Error("file changed during read");
 return decoder.decode(bytes.subarray(0, length));
  } finally {
 await handle.close();
  }
}

const [sessionArgument, temporaryName, finalName] = process.argv.slice(2);
if (!sessionArgument || !temporaryName || !finalName) {
  throw new Error("usage: bun publish-fragment.ts SESSION_DIR TEMP_NAME FINAL_NAME");
}
if (basename(temporaryName) !== temporaryName || basename(finalName) !== finalName) throw new Error("direct names required");
if (!/^[A-Za-z0-9][A-Za-z0-9._-]{0,126}\.tmp$/.test(temporaryName)) throw new Error("invalid temporary name");
if (!/^[A-Za-z0-9][A-Za-z0-9._-]{0,126}\.html$/.test(finalName)) throw new Error("invalid final name");
if (temporaryName.slice(0, -4) !== finalName.slice(0, -5)) throw new Error("temporary and final names must share one fresh base");

const sessionDir = await realpath(resolve(sessionArgument));
const screenDir = await realpath(join(sessionDir, "screens"));
const stateDir = await realpath(join(sessionDir, "state"));
if (dirname(screenDir) !== sessionDir || dirname(stateDir) !== sessionDir) throw new Error("invalid session layout");
const info = JSON.parse(await readBounded(join(stateDir, "server-info.json"), MAX_INFO)) as Record<string, unknown>;
if (info.session_dir !== sessionDir || info.screen_dir !== screenDir || info.state_dir !== stateDir) throw new Error("server info does not match session");
if (typeof info.origin !== "string" || typeof info.key !== "string" || !/^[0-9a-f]{64}$/.test(info.key)) throw new Error("invalid server info");
const originUrl = new URL(info.origin);
if (originUrl.protocol !== "http:" || originUrl.hostname !== "127.0.0.1" || !originUrl.port || originUrl.origin !== info.origin) {
  throw new Error("invalid loopback origin");
}
const authorization = `Bearer ${info.key}`;

const health = await fetch(`${info.origin}/health`, { headers: { authorization } });
if (!health.ok) throw new Error(`authenticated health failed: ${health.status}`);
const healthValue = await health.json() as Record<string, unknown>;
if (healthValue.ok !== true) throw new Error("authenticated health failed");

const temporaryPath = join(screenDir, temporaryName);
const finalPath = join(screenDir, finalName);
try {
  await lstat(finalPath);
  throw new Error("final fragment already exists");
} catch (error) {
  if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
}
const handle = await open(temporaryPath, constants.O_RDWR | constants.O_NOFOLLOW);
try {
  const before = await handle.stat({ bigint: true });
  if (!before.isFile() || before.nlink !== 1n || before.size > BigInt(MAX_FRAGMENT)) throw new Error("temporary fragment rejected");
  await handle.chmod(0o600);
  await handle.sync();
  const after = await handle.stat({ bigint: true });
  if (
 !after.isFile() ||
 !after.nlink !== 1n ||
 after.dev !== before.dev ||
 after.ino !== before.ino ||
 after.size !== before.size ||
 after.mtimeNs !== before.mtimeNs
  ) throw new Error("temporary fragment changed before publication");
} finally {
  await handle.close();
}
await rename(temporaryPath, finalPath);
const directory = await open(screenDir, constants.O_RDONLY | constants.O_DIRECTORY);
try {
  await directory.sync();
} finally {
  await directory.close();
}

const response = await fetch(`${info.origin}/publish`, {
  method: "POST",
  headers: {
 authorization,
 origin: info.origin,
 "content-type": "application/json",
  },
  body: JSON.stringify({ screen: finalName }),
});
if (!response.ok) throw new Error(`publish failed after atomic fragment publication: ${response.status} ${await response.text()}`);
const result = await response.json() as Record<string, unknown>;
if (result.ok !== true || result.screen !== finalName || !Number.isSafeInteger(result.generation)) {
  throw new Error("invalid publish response");
}
console.log(JSON.stringify(result));

```

`$SESSION_DIR/read-events.ts`:

```ts
import { randomBytes } from "node:crypto";
import { constants } from "node:fs";
import { open, realpath, rename, unlink } from "node:fs/promises";
import { basename, dirname, join, resolve } from "node:path";
import { TextDecoder } from "node:util";

const MAX_EVENTS = 256 * 1024;
const MAX_CURSOR = 64;
const decoder = new TextDecoder("utf-8", { fatal: true });

async function writeAll(handle: Awaited<ReturnType<typeof open>>, bytes: Uint8Array): Promise<void> {
  let offset = 0;
  while (offset < bytes.byteLength) {
 const result = await handle.write(bytes, offset, bytes.byteLength - offset, offset);
 if (result.bytesWritten < 1) throw new Error("short write");
 offset += result.bytesWritten;
  }
}

async function atomicCursor(path: string, cursor: number): Promise<void> {
  const temporary = join(dirname(path), `.${basename(path)}.${randomBytes(12).toString("hex")}.tmp`);
  const handle = await open(
 temporary,
 constants.O_WRONLY | constants.O_CREAT | constants.O_EXCL | constants.O_NOFOLLOW,
 0o600,
  );
  let renamed = false;
  try {
 await writeAll(handle, Buffer.from(`${cursor}\n`, "utf8"));
 await handle.sync();
 await handle.close();
 await rename(temporary, path);
 renamed = true;
 const directory = await open(dirname(path), constants.O_RDONLY | constants.O_DIRECTORY);
 try {
   await directory.sync();
 } finally {
   await directory.close();
 }
  } finally {
 await handle.close().catch(() => undefined);
 if (!renamed) await unlink(temporary).catch(() => undefined);
  }
}

async function readCursor(path: string): Promise<number> {
  let handle: Awaited<ReturnType<typeof open>>;
  try {
 handle = await open(path, constants.O_RDONLY | constants.O_NOFOLLOW);
  } catch (error) {
 if ((error as NodeJS.ErrnoException).code === "ENOENT") return 0;
 throw error;
  }
  try {
 const before = await handle.stat({ bigint: true });
 if (!before.isFile() || before.nlink !== 1n || before.size > BigInt(MAX_CURSOR)) throw new Error("cursor rejected");
 const bytes = Buffer.alloc(Number(before.size) + 1);
 let offset = 0;
 while (offset < bytes.byteLength) {
   const result = await handle.read(bytes, offset, bytes.byteLength - offset, cursor + offset);
   if (result.bytesRead === 0) break;
   offset += result.bytesRead;
 }
 const after = await handle.stat({ bigint: true });
 if (
   offset !== Number(before.size) ||
   after.dev !== before.dev ||
   after.ino !== before.ino ||
   after.size !== before.size ||
   after.mtimeNs !== before.mtimeNs ||
   after.ctimeNs !== before.ctimeNs
 ) throw new Error("cursor changed during read");
 const text = decoder.decode(bytes.subarray(0, offset)).trim();
 if (!/^(0|[1-9][0-9]*)$/.test(text)) throw new Error("invalid cursor");
 const value = Number(text);
 if (!Number.isSafeInteger(value)) throw new Error("invalid cursor");
 return value;
  } finally {
 await handle.close();
  }
}

function validEvent(value: unknown): value is {
  event_id: string;
  type: "choice";
  choice: string;
  label: string;
  screen: string;
  generation: number;
  timestamp: number;
} {
  if (!value || typeof value !== "object" || Array.isArray(value)) return false;
  const event = value as Record<string, unknown>;
  const keys = Object.keys(event).sort().join(",");
  return keys === "choice,event_id,generation,label,screen,timestamp,type" &&
 typeof event.event_id === "string" && /^[0-9a-f]{32}$/.test(event.event_id) &&
 event.type === "choice" &&
 typeof event.choice === "string" && event.choice.length > 0 && event.choice.length <= 256 &&
 typeof event.label === "string" && event.label.length > 0 && event.label.length <= 512 &&
 typeof event.screen === "string" && event.screen.length > 0 && event.screen.length <= 132 &&
 Number.isSafeInteger(event.generation) && (event.generation as number) >= 1 &&
 Number.isSafeInteger(event.timestamp) && (event.timestamp as number) >= 0;
}

const [stateArgument, expectedScreen, generationArgument] = process.argv.slice(2);
if (!stateArgument || !expectedScreen || !generationArgument) {
  throw new Error("usage: bun read-events.ts STATE_DIR EXPECTED_SCREEN EXPECTED_GENERATION");
}
if (!/^[A-Za-z0-9][A-Za-z0-9._-]{0,126}\.html$/.test(expectedScreen)) throw new Error("invalid expected screen");
const expectedGeneration = Number(generationArgument);
if (!Number.isSafeInteger(expectedGeneration) || expectedGeneration < 1) throw new Error("invalid expected generation");

const stateDir = await realpath(resolve(stateArgument));
if (basename(stateDir) !== "state") throw new Error("invalid state directory");
const eventsPath = join(stateDir, "events.jsonl");
const cursorPath = join(stateDir, "events.cursor");
const cursor = await readCursor(cursorPath);
const handle = await open(eventsPath, constants.O_RDONLY | constants.O_NOFOLLOW);
try {
  const before = await handle.stat({ bigint: true });
  if (!before.isFile() || before.nlink !== 1n || before.size > BigInt(MAX_EVENTS)) throw new Error("event log rejected");
  const snapshotSize = Number(before.size);
  if (cursor > snapshotSize) throw new Error("cursor exceeds event log");
  const bytes = Buffer.alloc(snapshotSize - cursor);
  let offset = 0;
  while (offset < bytes.byteLength) {
 const result = await handle.read(bytes, offset, bytes.byteLength - offset, cursor + offset);
 if (result.bytesRead === 0) throw new Error("event log truncated during read");
 offset += result.bytesRead;
  }
  const after = await handle.stat({ bigint: true });
  if (
 !after.isFile() ||
 after.nlink !== 1n ||
 after.dev !== before.dev ||
 after.ino !== before.ino ||
 after.size < before.size ||
 after.size > BigInt(MAX_EVENTS)
  ) throw new Error("event log changed unsafely during read");

  const lastNewline = bytes.lastIndexOf(0x0a);
  if (lastNewline < 0) {
 console.log("[]");
  } else {
 const complete = bytes.subarray(0, lastNewline + 1);
 const matches: unknown[] = [];
 for (const line of decoder.decode(complete).split("\n")) {
   if (!line) continue;
   try {
     const value: unknown = JSON.parse(line);
     if (validEvent(value) && value.screen === expectedScreen && value.generation === expectedGeneration) {
       matches.push(value);
     }
   } catch {
     throw new Error("malformed complete event record");
   }
 }
 await atomicCursor(cursorPath, cursor + lastNewline + 1);
 console.log(JSON.stringify(matches));
  }
} finally {
  await handle.close();
}

```

4. Launch `bun "<skill-directory>/scripts/visual-companion-server.ts"` via the managed-process primitive as `$PROCESS_NAME` with env `SESSION_DIR`, `PROCESS_NAME`, `IDLE_TIMEOUT_MS`. Wait `<=10s` for `READY {...}` (else `server-start-failure`: read output, stop named process, retain session). Read `0600` `$SESSION_DIR/state/server-info.json`, verify `process_name`/`session_dir`/`screen_dir`/`state_dir`/`origin` match `READY` plus 64-hex `key`, never log `key`/`url`, share keyed `url` only with the approving user, and open browser only when host-supported and user-approved.
5. Escape all external text (`&` -> `&amp;`, `<` -> `&lt;`, `>` -> `&gt;`; attributes also `"` -> `&quot;`, `'` -> `&#39;`; never interpolate external values into tag/attr names, CSS, URLs, scripts, or `data-choice` IDs). Emit semantic HTML fragments `<=1 MiB` using only shell classes `v-grid`, `v-row`, `v-card`, `v-frame`, `v-choice`, `v-muted` plus `data-choice="agent-id"` and escaped `data-label` (zero `<style>`, `style=`, scripts, forms, frames, media, or external URLs). Write fresh `name.$SESSION_ID.tmp` and publish once per never-reused final `.html` name:

```sh
bun "$SESSION_DIR/publish-fragment.ts" "$SESSION_DIR" "layout-1.$SESSION_ID.tmp" "layout-1.$SESSION_ID.html"
```

6. Share the keyed URL, summarize the screen, and collect the terminal reply. On the next turn read matching screen/generation clicks as inert data (terminal reply remains primary):

```sh
bun "$SESSION_DIR/read-events.ts" "$SESSION_DIR/state" "$CURRENT_SCREEN" "$CURRENT_GENERATION"
```

7. Publish new screens under fresh names via step 5. On completion, stop `$PROCESS_NAME` via the managed primitive (or leave to idle timeout; never signal PIDs), retaining `$SESSION_DIR` screens/events/cursor/stop records.

## Failure classes and output

- `runtime-unavailable` (Bun != `1.4.5` or missing managed primitive -> create nothing), `session-setup-failure` (bad root/symlink/escape -> abort before runtime files, retain partial dirs), `server-start-failure` (exit/no `READY` in 10s -> stop named process, retain session), `browser-unreachable` (share loopback URL or continue in terminal), `health-failure` (`/health` fails -> do not publish; start fresh session only after old process stops), `fragment-rejected` (linked/non-regular/mutated/non-UTF-8/`>1 MiB` -> fresh temp+final files), `publish-failure` (renamed but `/publish` failed -> retain file, use fresh name), `event-log-full` (`>256 KiB` -> HTTP 413; use recorded events/terminal without truncating log), `event-read-failure` (ignore browser events, trust terminal, retain files), `managed-stop-failure` (report failure, leave idle timeout armed, never signal PID).
- Return keyed loopback URL, retained session/screen/state paths, current `screen` + `generation`, merged answer, stop/timeout state, and project-local retention notice.
