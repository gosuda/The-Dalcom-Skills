#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
installer="$repo_root/install.sh"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

bin_dir="$tmp_dir/bin"
mkdir -p "$bin_dir"
log_file="$tmp_dir/calls.log"

make_stub() {
  local name="$1"
  cat >"$bin_dir/$name" <<EOF
#!/usr/bin/env bash
printf '%s %s\n' "$name" "\$*" >>"$log_file"
if [ -n "\${STUB_FAIL_PATTERN:-}" ] && [[ "$name \$*" == *"\$STUB_FAIL_PATTERN"* ]]; then
  exit 1
fi
exit 0
EOF
  chmod +x "$bin_dir/$name"
}

for agent in claude codex omp grok agy hermes devin; do
  make_stub "$agent"
done

pass_count=0
fail_count=0

reset_log() {
  : >"$log_file"
}

assert_eq() {
  local label="$1" expected="$2" actual="$3"
  if [ "$expected" != "$actual" ]; then
    printf 'FAIL: %s\n  expected:\n%s\n  actual:\n%s\n' "$label" "$expected" "$actual" >&2
    fail_count=$((fail_count + 1))
    return 1
  fi
  pass_count=$((pass_count + 1))
}

run_expect_fail_no_calls() {
  local label="$1"
  shift
  local status=0 output=""
  reset_log
  if output="$(env PATH="$bin_dir:/usr/bin:/bin" "$@" bash "$installer" 2>&1)"; then
    status=0
  else
    status=$?
  fi
  if [ "$status" -eq 0 ]; then
    printf 'FAIL: %s (expected non-zero exit, got 0)\n  output: %s\n' "$label" "$output" >&2
    fail_count=$((fail_count + 1))
    return
  fi
  assert_eq "$label (zero CLI calls)" "" "$(cat "$log_file")" || true
}

run_expect_ok() {
  local label="$1" expected_calls="$2"
  shift 2
  local status=0 output=""
  reset_log
  if output="$(env PATH="$bin_dir:/usr/bin:/bin" "$@" bash "$installer" 2>&1)"; then
    status=0
  else
    status=$?
  fi
  if [ "$status" -ne 0 ]; then
    printf 'FAIL: %s (expected exit 0, got %d)\n  output: %s\n' "$label" "$status" "$output" >&2
    fail_count=$((fail_count + 1))
    return
  fi
  assert_eq "$label" "$expected_calls" "$(cat "$log_file")" || true
}

id_64="$(printf 'a%.0s' {1..64})"
id_65="$(printf 'a%.0s' {1..65})"

# Reject invalid plugin names before any CLI call.
run_expect_fail_no_calls "trailing double-hyphen plugin" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS='dstack-core dstack--code'
run_expect_fail_no_calls "trailing hyphen plugin" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS='dstack-core dstack-'
run_expect_fail_no_calls "leading hyphen plugin" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS='dstack-core -dstack'
run_expect_fail_no_calls "single hyphen plugin" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS='-'
run_expect_fail_no_calls "mixed-case plugin" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS='dstack-core Dstack-code'
run_expect_fail_no_calls "65-char plugin" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS="dstack-core $id_65"
run_expect_fail_no_calls "separator-only plugins (spaces and comma)" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS='  ,  '
run_expect_fail_no_calls "separator-only plugins (commas)" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS=',,,'
run_expect_fail_no_calls "explicitly empty plugins" \
  DSTACK_AGENTS=codex DSTACK_PLUGINS=''

# Reject invalid or empty agent selections before any CLI call.
run_expect_fail_no_calls "separator-only agents (spaces and comma)" \
  DSTACK_AGENTS='  ,  ' DSTACK_PLUGINS=dstack-core
run_expect_fail_no_calls "separator-only agents (commas)" \
  DSTACK_AGENTS=',,,' DSTACK_PLUGINS=dstack-core
run_expect_fail_no_calls "explicitly empty agents" \
  DSTACK_AGENTS='' DSTACK_PLUGINS=dstack-core
run_expect_fail_no_calls "mixed-case agent" \
  DSTACK_AGENTS='codex,CODEX' DSTACK_PLUGINS=dstack-core
run_expect_fail_no_calls "trailing unsupported agent" \
  DSTACK_AGENTS='codex unknown' DSTACK_PLUGINS=dstack-core

# Accept a valid 64-character plugin ID and single-char ID.
run_expect_ok "64-char and single-char plugin IDs" \
  $'codex plugin marketplace add gosuda/The-Dalcom-Skills\ncodex plugin add '"$id_64"$'@dstack\ncodex plugin add a@dstack' \
  DSTACK_AGENTS=codex DSTACK_PLUGINS="$id_64, a"

# Deduplicate repeated agents and plugins in first-seen order.
run_expect_ok "deduplicate agents and plugins in first-seen order" \
  $'codex plugin marketplace add gosuda/The-Dalcom-Skills\ncodex plugin add dstack-code@dstack\ncodex plugin add dstack-core@dstack\nclaude plugin marketplace add gosuda/The-Dalcom-Skills\nclaude plugin install dstack-code@dstack\nclaude plugin install dstack-core@dstack' \
  DSTACK_AGENTS='codex, claude codex' DSTACK_PLUGINS='dstack-code dstack-core,dstack-code'

# Default plugin selection when DSTACK_PLUGINS is unset.
reset_log
if env -u DSTACK_PLUGINS PATH="$bin_dir:/usr/bin:/bin" DSTACK_AGENTS=codex bash "$installer" >/dev/null 2>&1; then
  assert_eq "default plugins when unset" \
    $'codex plugin marketplace add gosuda/The-Dalcom-Skills\ncodex plugin add dstack-core@dstack\ncodex plugin add dstack-code@dstack' \
    "$(cat "$log_file")" || true
else
  printf 'FAIL: default plugins when unset (expected exit 0)\n' >&2
  fail_count=$((fail_count + 1))
fi

# Default agent discovery when DSTACK_AGENTS is unset.
discovery_dir="$tmp_dir/discovery-bin"
mkdir -p "$discovery_dir"
cp "$bin_dir/codex" "$discovery_dir/codex"
cp "$bin_dir/claude" "$discovery_dir/claude"
reset_log
PATH="$discovery_dir:/usr/bin:/bin" env -u DSTACK_AGENTS -u DSTACK_PLUGINS bash "$installer" >/dev/null 2>&1
assert_eq "default agent discovery order" \
  $'claude plugin marketplace add gosuda/The-Dalcom-Skills\nclaude plugin install dstack-core@dstack\nclaude plugin install dstack-code@dstack\ncodex plugin marketplace add gosuda/The-Dalcom-Skills\ncodex plugin add dstack-core@dstack\ncodex plugin add dstack-code@dstack' \
  "$(cat "$log_file")" || true

# Normal supported Hermes plugin still receives the documented install command.
run_expect_ok "hermes installs supported plugin" \
  'hermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-core --enable --force' \
  DSTACK_AGENTS=hermes DSTACK_PLUGINS=dstack-core

# Hermes skips dstack-native and prints the supported gh skill install route.
reset_log
hermes_skip_output=""
if hermes_skip_output="$(env PATH="$bin_dir:/usr/bin:/bin" \
  DSTACK_AGENTS=hermes \
  DSTACK_PLUGINS=dstack-native \
  bash "$installer" 2>&1)"; then
  assert_eq "hermes skips dstack-native (zero CLI calls)" "" "$(cat "$log_file")" || true
  if [[ "$hermes_skip_output" == *"skipped: hermes plugin dstack-native"* ]] && \
     [[ "$hermes_skip_output" == *"gh skill install gosuda/The-Dalcom-Skills plugins/dstack-native/skills/<skill>"* ]] && \
     [[ "$hermes_skip_output" == *"Installed: none"* ]] && \
     [[ "$hermes_skip_output" == *"Skipped (unavailable for target agent): hermes:dstack-native"* ]]; then
    pass_count=$((pass_count + 1))
  else
    printf 'FAIL: hermes skips dstack-native (output)\n  actual:\n%s\n' "$hermes_skip_output" >&2
    fail_count=$((fail_count + 1))
  fi
else
  printf 'FAIL: hermes skips dstack-native (expected exit 0)\n  output: %s\n' "$hermes_skip_output" >&2
  fail_count=$((fail_count + 1))
fi

# Mixed agent and plugin selection reports both installed and skipped outcomes accurately.
reset_log
mixed_output=""
if mixed_output="$(env PATH="$bin_dir:/usr/bin:/bin" \
  DSTACK_AGENTS='codex hermes' \
  DSTACK_PLUGINS='dstack-core dstack-native' \
  bash "$installer" 2>&1)"; then
  assert_eq "mixed selection skips only hermes dstack-native" \
    $'codex plugin marketplace add gosuda/The-Dalcom-Skills\ncodex plugin add dstack-core@dstack\ncodex plugin add dstack-native@dstack\nhermes plugins install gosuda/The-Dalcom-Skills/plugins/dstack-core --enable --force' \
    "$(cat "$log_file")" || true
  if [[ "$mixed_output" == *"Installed: codex (dstack-core dstack-native); hermes (dstack-core)"* ]] && \
     [[ "$mixed_output" == *"Skipped (unavailable for target agent): hermes:dstack-native"* ]]; then
    pass_count=$((pass_count + 1))
  else
    printf 'FAIL: mixed selection summary\n  actual:\n%s\n' "$mixed_output" >&2
    fail_count=$((fail_count + 1))
  fi
else
  printf 'FAIL: mixed selection (expected exit 0)\n  output: %s\n' "$mixed_output" >&2
  fail_count=$((fail_count + 1))
fi

# Failure aggregation still runs independent installs and exits non-zero.
reset_log
if env PATH="$bin_dir:/usr/bin:/bin" \
  DSTACK_AGENTS=codex \
  DSTACK_PLUGINS='dstack-core dstack-code' \
  STUB_FAIL_PATTERN='dstack-core@dstack' \
  bash "$installer" >/dev/null 2>&1; then
  printf 'FAIL: failure aggregation (expected non-zero exit)\n' >&2
  fail_count=$((fail_count + 1))
else
  assert_eq "failure aggregation continues independent installs" \
    $'codex plugin marketplace add gosuda/The-Dalcom-Skills\ncodex plugin add dstack-core@dstack\ncodex plugin add dstack-code@dstack' \
    "$(cat "$log_file")" || true
fi

printf 'check-installers: %d passed, %d failed\n' "$pass_count" "$fail_count"
[ "$fail_count" -eq 0 ]
