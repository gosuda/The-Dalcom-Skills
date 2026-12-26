#!/usr/bin/env bash
set -euo pipefail

repository=gosuda/The-Dalcom-Skills
marketplace=dstack
supported_agents=(claude codex omp grok agy hermes devin)
hermes_unavailable_plugins=(dstack-native)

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

is_hermes_unavailable() {
  local candidate
  for candidate in "${hermes_unavailable_plugins[@]}"; do
    if [ "$candidate" = "$1" ]; then
      return 0
    fi
  done
  return 1
}

is_valid_plugin_name() {
  local LC_ALL=C
  local plugin="$1"
  [ "${#plugin}" -le 64 ] || return 1
  [[ "$plugin" != *--* ]] || return 1
  [[ "$plugin" =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?$ ]]
}

split_words() {
  local words word seen_word duplicate
  local -a unique=()
  IFS=$', \t\r\n' read -r -d '' -a words <<<"$1" || true
  [ "${#words[@]}" -gt 0 ] || return 0
  for word in "${words[@]}"; do
    [ -n "$word" ] || continue
    duplicate=0
    if [ "${#unique[@]}" -gt 0 ]; then
      for seen_word in "${unique[@]}"; do
        if [ "$seen_word" = "$word" ]; then
          duplicate=1
          break
        fi
      done
    fi
    if [ "$duplicate" -eq 0 ]; then
      unique+=("$word")
    fi
  done
  [ "${#unique[@]}" -gt 0 ] || return 0
  printf '%s\n' "${unique[@]}"
}

select_agents() {
  local agent words
  selected_agents=()
  if [ -z "${DSTACK_AGENTS+x}" ]; then
    for agent in "${supported_agents[@]}"; do
      if has_command "$agent"; then
        selected_agents+=("$agent")
      fi
    done
    [ "${#selected_agents[@]}" -gt 0 ] \
      || die "no supported agent found on PATH; install one of: ${supported_agents[*]}"
    return
  fi
  words="$(split_words "$DSTACK_AGENTS")"
  [ -n "$words" ] || die "no agents selected"
  while IFS= read -r agent; do
    [ -n "$agent" ] || continue
    is_supported_agent "$agent" || die "unsupported agent '$agent'; choose from ${supported_agents[*]}"
    has_command "$agent" || die "agent '$agent' is not on PATH"
    selected_agents+=("$agent")
  done <<<"$words"
}

select_plugins() {
  local plugin words requested
  selected_plugins=()
  requested="${DSTACK_PLUGINS-dstack-core dstack-code}"
  words="$(split_words "$requested")"
  [ -n "$words" ] || die "no plugins selected"
  while IFS= read -r plugin; do
    [ -n "$plugin" ] || continue
    is_valid_plugin_name "$plugin" || die "invalid plugin name '$plugin'"
    selected_plugins+=("$plugin")
  done <<<"$words"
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
    hermes) run hermes plugins install "$repository/plugins/$plugin" --enable --force ;;
    devin) run devin plugins install "$repository#plugins/$plugin" --yes ;;
  esac
}

main() {
  local -a selected_plugins=() selected_agents=() installed_agents=() skipped_notes=()
  local -a agent_installed=()
  local agent plugin failures=0

  select_plugins
  select_agents

  for agent in "${selected_agents[@]}"; do
    printf '\n== %s\n' "$agent"
    case "$agent" in
      claude | codex | omp) add_marketplace "$agent" ;;
    esac
    agent_installed=()
    for plugin in "${selected_plugins[@]}"; do
      if [ "$agent" = hermes ] && is_hermes_unavailable "$plugin"; then
        printf 'skipped: %s plugin %s (unavailable in Hermes; use gh skill install %s plugins/%s/skills/<skill> --agent <agent> --scope user)\n' \
          "$agent" "$plugin" "$repository" "$plugin"
        skipped_notes+=("$agent:$plugin")
        continue
      fi
      if install_plugin "$agent" "$plugin"; then
        agent_installed+=("$plugin")
      else
        failures=$((failures + 1))
        printf 'failed: %s plugin %s\n' "$agent" "$plugin" >&2
      fi
    done
    if [ "${#agent_installed[@]}" -gt 0 ]; then
      installed_agents+=("$agent (${agent_installed[*]})")
    fi
  done

  printf '\n'
  [ "$failures" -eq 0 ] || die "$failures plugin install(s) failed"
  if [ "${#skipped_notes[@]}" -eq 0 ]; then
    printf 'Installed %s for: %s\n' "${selected_plugins[*]}" "${selected_agents[*]}"
  else
    if [ "${#installed_agents[@]}" -gt 0 ]; then
      local installed_summary="${installed_agents[0]}" i
      for ((i = 1; i < ${#installed_agents[@]}; i += 1)); do
        installed_summary+="; ${installed_agents[$i]}"
      done
      printf 'Installed: %s\n' "$installed_summary"
    else
      printf 'Installed: none\n'
    fi
    printf 'Skipped (unavailable for target agent): %s\n' "${skipped_notes[*]}"
  fi
  printf 'Cursor and Kimi Code need manual steps: see https://github.com/%s#installation\n' "$repository"
}

main "$@"
