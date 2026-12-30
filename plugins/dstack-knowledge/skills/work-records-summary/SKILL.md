---
name: work-records-summary
description: 'Use when the user asks to discover, group, and summarize work records across multiple systems for a given period or project. Not for organizing projects into child documents or local-only summaries.'
disable-model-invocation: true
---

# Work records summary

Aggregate work records across configured source APIs for a requested date range, review the complete grouped draft with the human, and publish one summary document under a confirmed target parent ID. Write zero local files, truncate zero records, and fail fast if any source query, credential, or publish step is incomplete.

## 1. Validate inputs and confirm scope

Require date range, per-source API credentials, grouping scheme (project, team, area, or explicit rule), target parent ID, and target create credentials (optional source/repo filters). If any credential is missing or refused, stop before making network calls. Confirm date range, sources, and grouping with the human before querying; honor revocation immediately at any pre-write point.

## 2. Query, group, and gate draft

Fetch title, URL, date, and project/area metadata per configured source. Stop and report immediately without publishing if any source API errors or if total records equal zero. Group all records without abbreviation or truncation, present the full draft in chat, and wait for human edits or explicit publish approval.

## 3. Publish atomically and verify

Create the document titled with the period under the confirmed parent ID: one section per group containing the group header, per-source record counts, and dated links for every record. Return the published URL only when every group lands intact; on partial or truncated write, report failure and the last complete group.
