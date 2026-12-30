---
name: riffrec-feedback-analysis
description: 'Use when a Riffrec capture or other screen, voice, or notes artifact needs interpretation into bug or requirements evidence. Not for generic recordings without product feedback, and not for capturing durable learning.'
---

# Riffrec feedback analysis

Convert a Riffrec capture bundle (synchronized screen, voice, events) or feedback recording into structured product evidence while keeping raw recordings, audio, zips, dumps, and screenshots strictly local-only unless privacy-cleared and explicitly authorized. Perform zero remote, paid, credential, or destructive actions, and never report partial extraction as complete.

## 1. Route at the boundary

Require an input capture or setup question (ask once if absent; reject generic non-feedback recordings as out of scope). Route before processing, inspecting duration and event count if ambiguous and asking rather than defaulting to `extensive`:
- `setup`: no capture yet; install/capture/share questions.
- `quick`: `<=1` minute, single bug, or explicit quick/transcribe ask.
- `extensive`: multi-issue, workflow walkthrough, or requirements ask.

## 2. Execute selected route

- `setup`: report only verified capture/share instructions from readable project or vendor docs; invent zero flags or endpoints, returning `blocked` with unblock steps if docs are missing.
- `quick`: emit one chat bug report (repro steps, observed vs expected behavior, cited timestamps/events); write no file unless requested; fail fast with `blocked` naming missing transcription/frame tooling if unreadable.
- `extensive`: produce per-issue problem analyses, requirements kickoff inputs, and a source manifest using repo-relative paths only (zero absolute local paths). Keep raw media uncommitted; hand cleared evidence to product framing (without running framing here) unless extraction-only was requested. Fail `blocked` with recovery steps if any required media capability is unavailable.
