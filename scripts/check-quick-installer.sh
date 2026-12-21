#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readme="$repo_root/README.md"

workdir="$(mktemp -d)"
trap 'rm -rf -- "$workdir"' EXIT

extract_shell_snippet() {
  local index="$1"
  python3 - "$readme" "$index" <<'PY'
import re
import sys

path, idx_str = sys.argv[1], sys.argv[2]
idx = int(idx_str)
text = open(path, encoding="utf-8").read()
section = re.search(r"^### Scripted install for seven CLIs\n(.*?)(?=^### |\Z)", text, re.M | re.S)
if not section:
    raise SystemExit("missing section: ### Scripted install for seven CLIs")
blocks = re.findall(r"```shell\n(.*?)```", section.group(1), re.S)
if len(blocks) < 2:
    raise SystemExit(f"expected at least 2 shell blocks in quick-start section, found {len(blocks)}")
sys.stdout.write(blocks[idx])
PY
}

extract_ps_snippet() {
  local index="$1"
  python3 - "$readme" "$index" <<'PY'
import re
import sys

path, idx_str = sys.argv[1], sys.argv[2]
idx = int(idx_str)
text = open(path, encoding="utf-8").read()
section = re.search(r"^### Scripted install for seven CLIs\n(.*?)(?=^### |\Z)", text, re.M | re.S)
if not section:
    raise SystemExit("missing section: ### Scripted install for seven CLIs")
blocks = re.findall(r"```powershell\n(.*?)```", section.group(1), re.S)
if len(blocks) < 2:
    raise SystemExit(f"expected at least 2 powershell blocks in quick-start section, found {len(blocks)}")
sys.stdout.write(blocks[idx])
PY
}

default_snippet="$(extract_shell_snippet 0)"
selected_snippet="$(extract_shell_snippet 1)"
pinned_snippet="${default_snippet/\/main\/install.sh/\/0123456789abcdef0123456789abcdef01234567\/install.sh}"

if [ "$pinned_snippet" = "$default_snippet" ]; then
  printf 'FAIL: could not substitute commit SHA in default snippet\n' >&2
  exit 1
fi

default_ps="$(extract_ps_snippet 0)"
selected_ps="$(extract_ps_snippet 1)"
for ps_label_and_body in "default:$default_ps" "selected:$selected_ps"; do
  label="${ps_label_and_body%%:*}"
  body="${ps_label_and_body#*:}"
  if printf '%s' "$body" | grep -Eq '\birm\b.*\|\s*iex\b'; then
    printf 'FAIL: PowerShell %s snippet still pipes irm into iex\n' "$label" >&2
    exit 1
  fi
  for needle in 'GetTempFileName' 'Invoke-WebRequest' '-OutFile' 'finally' 'Remove-Item' 'IsNullOrWhiteSpace'; do
    if ! printf '%s' "$body" | grep -Fq -- "$needle"; then
      printf 'FAIL: PowerShell %s snippet missing %s\n' "$label" "$needle" >&2
      exit 1
    fi
  done
done

stub_bin="$workdir/bin"
mkdir -p "$stub_bin"

cat >"$stub_bin/curl" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
out=""
url=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    -o)
      out="$2"
      shift 2
      ;;
    -*)
      shift
      ;;
    *)
      url="$1"
      shift
      ;;
  esac
done

if [ -n "${STUB_URL_LOG:-}" ]; then
  printf '%s\n' "$url" >>"$STUB_URL_LOG"
fi

if [ -n "${STUB_CURL_BODY:-}" ] && [ -n "$out" ]; then
  printf '%s\n' "$STUB_CURL_BODY" >"$out"
fi

exit "${STUB_CURL_EXIT:-0}"
SH
chmod +x "$stub_bin/curl"

assert_no_leftovers() {
  local tmpdir="$1" case_name="$2"
  local count
  count="$(find "$tmpdir" -mindepth 1 | wc -l | tr -d ' ')"
  if [ "$count" != "0" ]; then
    printf 'FAIL: %s left %s temp file(s) in %s\n' "$case_name" "$count" "$tmpdir" >&2
    exit 1
  fi
}

run_case() {
  local case_name="$1" snippet="$2" curl_exit="$3" curl_body="$4" expect_exit="$5" expect_marker="$6" expect_url="$7" expect_plugins="$8" expect_agents="$9"
  local case_dir="$workdir/$case_name"
  local case_tmp="$case_dir/tmp"
  local marker="$case_dir/marker"
  local url_log="$case_dir/urls"
  local env_log="$case_dir/env"
  mkdir -p "$case_tmp"

  local status=0
  env \
    PATH="$stub_bin:$PATH" \
    TMPDIR="$case_tmp" \
    STUB_CURL_EXIT="$curl_exit" \
    STUB_CURL_BODY="$curl_body" \
    STUB_URL_LOG="$url_log" \
    STUB_MARKER="$marker" \
    STUB_ENV_LOG="$env_log" \
    bash -c "$snippet" || status=$?

  if [ "$status" -ne "$expect_exit" ]; then
    printf 'FAIL: %s expected exit %s, got %s\n' "$case_name" "$expect_exit" "$status" >&2
    exit 1
  fi

  assert_no_leftovers "$case_tmp" "$case_name"

  local actual_url=""
  if [ -f "$url_log" ]; then
    actual_url="$(cat "$url_log")"
  fi
  if [ "$actual_url" != "$expect_url" ]; then
    printf 'FAIL: %s expected url %s, got %s\n' "$case_name" "$expect_url" "$actual_url" >&2
    exit 1
  fi

  if [ "$expect_marker" = "no" ]; then
    if [ -e "$marker" ]; then
      printf 'FAIL: %s executed partial or unexpected script\n' "$case_name" >&2
      exit 1
    fi
  else
    if [ ! -f "$marker" ]; then
      printf 'FAIL: %s did not execute installer\n' "$case_name" >&2
      exit 1
    fi
    local runs
    runs="$(wc -l <"$marker" | tr -d ' ')"
    if [ "$runs" != "1" ]; then
      printf 'FAIL: %s expected installer to run once, ran %s times\n' "$case_name" "$runs" >&2
      exit 1
    fi
    local expected_env="PLUGINS=$expect_plugins|AGENTS=$expect_agents"
    local actual_env
    actual_env="$(cat "$env_log")"
    if [ "$actual_env" != "$expected_env" ]; then
      printf 'FAIL: %s expected env %s, got %s\n' "$case_name" "$expected_env" "$actual_env" >&2
      exit 1
    fi
  fi

  printf 'PASS: %s (exit=%s)\n' "$case_name" "$status"
}

main_url="https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/main/install.sh"
pinned_url="https://raw.githubusercontent.com/gosuda/The-Dalcom-Skills/0123456789abcdef0123456789abcdef01234567/install.sh"
partial_body='echo ran >>"$STUB_MARKER"'
ok_body='echo ran >>"$STUB_MARKER"; printf "PLUGINS=%s|AGENTS=%s\n" "${DSTACK_PLUGINS:-}" "${DSTACK_AGENTS:-}" >"$STUB_ENV_LOG"'
fail_body='echo ran >>"$STUB_MARKER"; printf "PLUGINS=%s|AGENTS=%s\n" "${DSTACK_PLUGINS:-}" "${DSTACK_AGENTS:-}" >"$STUB_ENV_LOG"; exit 7'

# Default snippet cases
run_case "default-empty-22"   "$default_snippet" 22 ""             22 "no"  "$main_url" "" ""
run_case "default-partial-18" "$default_snippet" 18 "$partial_body" 18 "no"  "$main_url" "" ""
run_case "default-empty-0"    "$default_snippet" 0  ""              1 "no"  "$main_url" "" ""
run_case "default-ok-0"       "$default_snippet" 0  "$ok_body"      0 "yes" "$main_url" "" ""
run_case "default-fail-7"     "$default_snippet" 0  "$fail_body"    7 "yes" "$main_url" "" ""

# Selected plugins & agents snippet cases
sel_plugins="dstack-core dstack-code dstack-planning"
sel_agents="claude omp"
run_case "selected-empty-22"   "$selected_snippet" 22 ""              22 "no"  "$main_url" "$sel_plugins" "$sel_agents"
run_case "selected-partial-18" "$selected_snippet" 18 "$partial_body" 18 "no"  "$main_url" "$sel_plugins" "$sel_agents"
run_case "selected-empty-0"    "$selected_snippet" 0  ""               1 "no"  "$main_url" "$sel_plugins" "$sel_agents"
run_case "selected-ok-0"       "$selected_snippet" 0  "$ok_body"       0 "yes" "$main_url" "$sel_plugins" "$sel_agents"
run_case "selected-fail-7"     "$selected_snippet" 0  "$fail_body"     7 "yes" "$main_url" "$sel_plugins" "$sel_agents"

# Pinned revision case
run_case "pinned-ok-0"         "$pinned_snippet"   0  "$ok_body"       0 "yes" "$pinned_url" "" ""

printf 'All quick-installer regression checks passed.\n'
