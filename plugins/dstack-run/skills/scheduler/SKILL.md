---
name: scheduler
description: 'Use when asked to set, list, pause, update, or delete a reminder or local task that fires at a confirmed time or interval. Not for destructive, remote, credential, publish, or deploy operations. Not for dependency wave ordering: use schedule-dependency-waves.'
disable-model-invocation: true
---

# Scheduler

Create, list, pause/unpause, update, or delete explicitly requested local user reminders and small timed tasks under `~/.dstack/scheduler/` and user-level platform schedulers. Never touch unrelated system schedules, elevate privileges, mutate remotes/credentials, schedule destructive/irreversible actions, or start unrequested implementation.

## Operations and platform backends

Identify operation first: `list`, `pause`/`unpause`, and `delete` require only item name (none for `list`); `create` and `update` require `Action` (message/command), `Schedule` (absolute, relative, or recurrence; timezone defaults to local), and `Delivery method` (`notification`, `terminal output`, or `background command execution`; optional kebab-case `Name`).
1. Refuse destructive actions outright. On missing/ambiguous action, vague time, timezone, or delivery method, ask one blocking question and install nothing (defaulting unclear reminder-vs-task intent to reminder explicitly).
2. Normalize the trigger in the user's local timezone and require explicit confirmation before installing or updating a schedule.
3. Write metadata (`name`, `type`, `backend path`, `normalized schedule`, `delivery`, `status`) under `~/.dstack/scheduler/` (numeric suffix on collision) and install with proper quoting (one-shot entries self-remove after firing; clean up partial state on backend failure):
   - macOS: `~/Library/LaunchAgents/<name>.plist` (`osascript` notifications; unload via `launchctl unload`).
   - Linux: `~/.config/systemd/user/` timer+service verified via `systemctl --user list-timers`, falling back to `crontab -l | { cat; echo "<line>"; } | crontab -` (`notify-send` else terminal output).
   - Windows: `schtasks /create` (PowerShell toast notifications).
4. Verify metadata and backend entry match (or both are removed on `delete`), then return confirmation, list table, state transition, or `blocked` reason.
