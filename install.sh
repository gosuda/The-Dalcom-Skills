#!/usr/bin/env bash
set -euo pipefail

repository=gosuda/The-Dalcom-Skills
marketplace=dstack
supported_agents=(claude codex omp grok agy hermes devin)

die() {
  printf 'dstack-skills install: %s\n' "$*" >&2
  exit 1
}

run() {
  printf '+ %s\n' "$*"
  "$@" </dev/null
}

has_command() {
  command -v "$1" >/dev/null 2>&1
}

is_supported_agent() {
  local candidate
  for candidate in "${supported_agents[@]}"; do
    if [ "$candidate" = "$1" ]; then
      return 0
    fi
  done
  return 1
}

split_words() {
  local words word
  IFS=$', \t\n' read -r -d '' -a words <<<"$1" || true
  [ "${#words[@]}" -gt 0 ] || return 0
  for word in "${words[@]}"; do
    [ -z "$word" ] || printf '%s\n' "$word"
  done
}

select_agents() {
  local requested="${DSTACK_AGENTS:-}" agent words
  if [ -z "$requested" ]; then
    for agent in "${supported_agents[@]}"; do
      if has_command "$agent"; then
        printf '%s\n' "$agent"
      fi
    done
    return
  fi
  words="$(split_words "$requested")"
  while IFS= read -r agent; do
    [ -n "$agent" ] || continue
    is_supported_agent "$agent" || die "unsupported agent '$agent'; choose from ${supported_agents[*]}"
    has_command "$agent" || die "agent '$agent' is not on PATH"
  done <<<"$words"
  printf '%s\n' "$words"
}

select_plugins() {
  local plugin words
  words="$(split_words "${DSTACK_PLUGINS:-dstack-core dstack-code}")"
  while IFS= read -r plugin; do
    [ -n "$plugin" ] || continue
    [[ "$plugin" =~ ^[a-z0-9-]+$ ]] || die "invalid plugin name '$plugin'"
  done <<<"$words"
  printf '%s\n' "$words"
}

add_marketplace() {
  printf '+ %s plugin marketplace add %s\n' "$1" "$repository"
  "$1" plugin marketplace add "$repository" </dev/null >/dev/null 2>&1 || true
}

install_grok_plugin() {
  local plugin="$1" listing
  listing="$(grok plugin list </dev/null 2>/dev/null || true)"
  if [[ "$listing" == *": $plugin [git: https://github.com/$repository]"* ]]; then
    run grok plugin update "$plugin"
  else
    run grok plugin install "$repository#plugins/$plugin" --trust
  fi
}

install_plugin() {
  local agent="$1" plugin="$2"
  case "$agent" in
    claude) run claude plugin install "$plugin@$marketplace" ;;
    codex) run codex plugin add "$plugin@$marketplace" ;;
    omp) run omp plugin install --force "$plugin@$marketplace" ;;
    grok) install_grok_plugin "$plugin" ;;
    agy) run agy plugin install "https://github.com/$repository/tree/main/plugins/$plugin" ;;
    hermes)
      if [ "$plugin" = dstack-native ]; then
        printf '%s\n' 'skipped: Hermes cannot install dstack-native as a plugin. Use gh skill install for individual skills.' >&2
        return 1
      fi
      run hermes plugins install "$repository/plugins/$plugin" --enable --force
      ;;
    devin) run devin plugins install "$repository#plugins/$plugin" --yes ;;
  esac
}

main() {
  local plugin_lines agent_lines agent plugin failures=0

  plugin_lines="$(select_plugins)"
  agent_lines="$(select_agents)"
  [ -n "$plugin_lines" ] || die "no plugins selected"
  [ -n "$agent_lines" ] \
    || die "no supported agent found on PATH; install one of: ${supported_agents[*]}"

  while IFS= read -r agent; do
    printf '\n== %s\n' "$agent"
    case "$agent" in
      claude | codex | omp) add_marketplace "$agent" ;;
    esac
    while IFS= read -r plugin; do
      if ! install_plugin "$agent" "$plugin"; then
        failures=$((failures + 1))
        printf 'failed: %s plugin %s\n' "$agent" "$plugin" >&2
      fi
    done <<<"$plugin_lines"
  done <<<"$agent_lines"

  printf '\n'
  [ "$failures" -eq 0 ] || die "$failures plugin install(s) failed"
  printf 'Installed %s for: %s\n' "${plugin_lines//$'\n'/ }" "${agent_lines//$'\n'/ }"
  printf 'Cursor and Kimi Code need manual steps: see https://github.com/%s#installation\n' "$repository"
}

main "$@"
