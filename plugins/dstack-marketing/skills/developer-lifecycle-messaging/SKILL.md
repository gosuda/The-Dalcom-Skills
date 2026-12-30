---
name: developer-lifecycle-messaging
description: 'Use when drafting consent-segmented newsletter, onboarding, activation, or re-engagement messages from real product behavior. Not for sending, list imports, or unsolicited win-back.'
disable-model-invocation: true
---

# Developer lifecycle messaging

Draft behavior-triggered developer lifecycle messages (newsletter, onboarding, activation, release, re-engagement) in chat without sending, scheduling, importing lists, enriching PII, or building product flows.

## Procedure

1. Lock boundary inputs before drafting: `purpose` + trigger behavior, `segment` + explicit consent basis (fail fast and stop if consent is missing), suppression rules, activation stop conditions, and real product/docs/release `evidence` (narrow promise if proof is missing).
2. Draft plain-language subject + single-message body leading with developer outcome and one concrete next command or path. Map onboarding/activation messages to the exact product step (`signup`, `first key`, `first call`, `first deploy`) and owning surface.
3. Attach per-claim provenance, frequency caps, sequence length, activation exit rules, and one-step unsubscribe to every draft set.
