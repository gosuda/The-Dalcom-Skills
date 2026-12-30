# Review evidence mechanics

Grounded 2026-12-12 against official docs and CLI builds (`d2 v0.11.0+`, `vhs v2.0.0`, `playwright v1.66.0`, `gh v2.107.0` [`--attach` since `v2.99.0`], `glab 1.138.0`, GitLab 19.6+).

## 1. D2 diagrams rendered to SVG (never Mermaid or raw `.d2` alone)

```shell
d2 validate --max-warnings 0 diagram.d2 && d2 fmt --check diagram.d2
d2 --layout=elk --theme=0 --dark-theme=200 --pad=24 --sketch=false diagram.d2 diagram.svg
test -s diagram.svg && python3 -c "import sys, xml.etree.ElementTree as ET; tag = ET.parse(sys.argv[1]).getroot().tag; assert tag == 'svg' or tag.endswith('}svg'), tag" diagram.svg
```

- Single-file light+dark (default, GitHub & GitLab): `--theme=0 --dark-theme=200` embeds `prefers-color-scheme: dark` CSS and works with Markdown `![Flow](./diagram.svg)` and `gh --attach` (`--title`/`--description` supported on `d2 v0.11.0+`).
- Dual-SVG `<picture>` (GitHub only; unconfirmed on GitLab): `gh --attach` does not rewrite HTML `<picture>`/`<source>`/`<img>` paths, so commit `--theme=0` and `--theme=200` SVGs under `docs/pr-evidence/` and reference `../blob/<commit-sha>/docs/pr-evidence/<name>.svg?raw=true` (never `raw.githubusercontent.com`, which fails Camo auth on private repos).

## 2. Capturing short recordings and screenshots

- Terminal: Charmbracelet `vhs` (`v2.0.0`, built-in CVT emulator, zero Chrome/`ttyd` deps) from a `.tape` script -> `.mp4`, `.webm`, `.gif`, or `.png`.
- Browser: Playwright (`v1.66.0`) via `page.screencast.start({ path: 'clip.mp4' })` / `stop()` (Chromium built-in AV1 MP4 or cross-browser VP9 `.webm`), `newContext({ recordVideo: { dir } })`, or `page.screenshot({ path: 'state.png' })` (H.264 `.mp4` has widest GitHub playback; verify non-empty output).

## 3. GitHub PR uploads (`gh pr create|edit|comment --attach`)

- Limits: up to 50 files/command; `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.svg` (`<=10 MB`); `.mp4`, `.mov`, `.webm` (`<=10 MB` free, `<=100 MB` paid/org). Non-media files fail with HTTP 422 (`cli/cli#15025`). Cannot combine with `--web` or `--dry-run`.
- Rewriting: reference `./diagram.svg` via `![Alt](./diagram.svg)` and videos as a standalone paragraph `![](./clip.mp4)` (no video alt text or `[ref]` links; relative paths resolve from `--body-file` dir then `cwd`; unreferenced `--attach` files append at end). Partial failures halt remaining uploads after printing the PR URL with non-zero exit; unlinking does not delete `user-attachments`.
- Host/auth limits (`cli/cli#14302`): GitHub.com and GHE.com data-residency only, requiring `WRITE`/`MAINTAIN`/`ADMIN` on target repo (`READ`/fork PRs, GHES, and unsupported App tokens fail with 404).
- Fallbacks when `--attach` is unavailable: commit rendered `.svg` under `docs/pr-evidence/` linked via `../blob/<commit-sha>/...?raw=true`; for videos/screenshots, insert `<!-- attach ./clip.mp4 in the GitHub PR editor -->` and give the user the local path (never commit untracked video binaries or claim unrun uploads).

## 4. GitLab MR uploads and step-9 record

Upload to the target project (even from forks; across distinct projects rewrite `url` to `https://<host><full_path>`) before `glab mr create|update --description-file "$BODY_FILE"` (prefer REST `/uploads` over experimental append-only `glab --attach`):

```shell
glab api --method POST "projects/<url-encoded-target-project>/uploads" --form "file=@./diagram.svg"
```

Paste returned `.markdown` (`![alt](/uploads/<secret>/<file>)`) into `"$BODY_FILE"` (`<=100 MB` default; `10,240 MB/24h` on GitLab.com 19.6+ else `429`; archived/deleting returns `403`; `.mp4`/`.m4v`/`.mov`/`.webm`/`.ogv` render video players; `.svg` requires viewer auth on private/internal projects and Banzai sanitization). Use the same committed-SVG or user-editor placeholder fallbacks if blocked.

Record every file in step 9 alongside byte length and SHA-256:
`- diagram.svg (18 KB) -> GitHub user-attachments via gh --attach (## Architecture)`
