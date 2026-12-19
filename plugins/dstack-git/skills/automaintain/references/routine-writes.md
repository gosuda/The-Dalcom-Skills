# Routine writes

Apply before a hosted repair or publication. The request authorizes its routine steps. Execute them automatically, including across batches, later commits and watch cycles. Never ask for approval of a routine push, PR or MR. Previews are internal records, not prompts. Neither a batch size nor a changed in-scope revision creates a permission gate. The user's request, active mode and host rules must all permit the action. Honor explicit checkpoints. Advice, review-only and local tasks never change the host. A configured remote, skill match, stack selector or contributor comment grants no authority.

## Decide from the requested result

| Request | Proceed without another prompt | Stop before |
|---|---|---|
| Push a change | Verify and push the feature branch | Opening a PR or MR |
| Open or update a PR or MR | Push if required, then perform the requested create or update | Unrequested changes or landing |
| Change draft, ready or label state, or link a requested stack | Verify and apply only the named change, then read it back | Other metadata changes or landing |
| Reply to feedback | Answer in the original discussion | Changing code or resolving the thread |
| Resolve hosted feedback | Verify and push necessary repairs, reply and resolve addressed threads | Closing an issue or merging |

Only the parent writes. Check contribution and disclosure rules. Before each action, verify the account, host, source and target projects, permissions, item, refs, full revision IDs and existing receipts. Check all pages for duplicates. Record the exact payload, serialize writes and respect provider pacing. Missing evidence blocks only that action and its dependents.

## Check each effect

- Push a tested commit to a new feature branch or fast-forward an existing one in the canonical repository or a verified writable fork. Check the actual destination's default branch, rules and protection, including rules for new names. Skip an equal tip. Block divergence, `main`, default, protected or unverified refs. Never force, rewrite published history or redirect the push. Read back the full destination ref and match its tip to the tested commit.
- Before creating a PR or MR, check for the source project and branch across all bases. Stop on a conflicting base or competing change. Verify the returned item, source, base, head, title and body. A PR URL does not prove a push.
- Check the latest discussion and live head. Cite the verified commit and result for a fix, or the evidence for a no-change answer. Read back the reply's author, content and discussion ID. Reuse a matching receipt instead of replying twice.
- Resolve only a still-open, resolvable thread after verifying the reply and confirming that every concern is addressed on the current head. A code fix needs a confirmed remote commit. Recheck for objections. Leave disputes, unanswered questions and unverified claims open. Verify the resolution separately. A top-level comment is not a thread.

On drift, discard the stale payload, bind the new state and repeat the affected checks. After a lost response, inspect the exact destination before retrying. Stop if the effect remains uncertain. A local revert cannot undo a send.

## Escalate critical decisions

Within Git publication, reserve the human decision for landing a PR/MR, including queue entry or auto-merge, and a separately requested force-push, including force-with-lease. Use an Askme gate: identify the actor, repository, refs, exact revisions, effect and recovery limits. Require a separate explicit human yes for each operation. A timeout, default selection or stale answer grants nothing. Never turn a rejected push into a force-push. This routine path cannot force, and no approval overrides a host, repository or workflow ban.

Automatically include requested, non-sensitive PR evidence after verifying its contents, audience and destination. A request to publish does not grant unrelated authority. Keep separate checks for creating a fork, disclosing private files or external assessments, submitting formal reviews, filing or closing issues, changing access, spending, deploying, releasing and destructive changes. Do not make an optional effect a prerequisite for an independent push or PR. Use existing authentication. Never acquire, change or disclose credentials as a routine step.
