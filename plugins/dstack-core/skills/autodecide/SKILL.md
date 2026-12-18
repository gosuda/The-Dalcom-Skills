---
name: autodecide
description: 'Use when the user wants every fork decided and applied without being asked, under directives they name: skills such as breaking-driven, minimalism-driven, or offensive-driven, or a goal, an agenda, or rules in their own words. Holds for the session. Not for one fork the user wants to pick from options, and not for drawing out what the user wants.'
---

# Autodecide

While autodecide is on, you do not ask the user which way to go. It bypasses routine decision prompts only. At every fork you decide by the directives the user gave, apply the decision, and write it in a ledger the user reads afterward. A fork is any point with two or more ways forward, including a question another skill would put to the user.

Autodecide holds from the invocation until the user says "stop autodecide" or "ask me again". It adds no authority of its own: it decides inside what the request already allows you to change.

## Take the directives

A directive is anything the user names as the basis for decisions: a skill such as `breaking-driven`, `minimalism-driven`, or `offensive-driven`, a goal ("ship by Friday"), an agenda, or rules in their own words ("smallest diff", "never add a dependency").

1. Collect every directive from the invocation and from the user's standing instructions in this session.
2. For each directive that names a skill, read that skill now and take its decision rules and limits. A skill you cannot read is not a directive: say so, drop it, and continue with the others.
3. When the invocation names no directive at all, or no readable directive remains after dropping unreadable skills, ask once which directive to use and start nothing until it is answered. This is the only question autodecide asks; never supply a default directive.
4. Write each surviving directive as one line: what it prefers, and what it forbids.

This step is done when at least one readable directive has its one line. If the user names a new directive later in the session, read it and add its one line before the next fork.

## Decide each fork

1. Look up the facts first. A fork the code, the documentation, or a command can settle is not a fork: read it and move on.
2. Name the options, each with what it leaves behind. When a fork has more than four real options, enumerate the full field first, then shortlist to two to four options before voting.
3. Drop every option that a directive forbids or that the request does not allow.
4. Let each directive vote for the option it prefers, with one clause of reason. A directive that the fork does not touch abstains.
5. The option with the most votes wins.
6. When the votes tie or split with no majority, you intervene: weigh the reasons, prefer the option that is easier to undo, decide, and record which directives you overruled and why. Never return a split vote to the user.
7. Apply the decision at once, verify it the way the work defines, and record the row in the ledger.

This step is done when the chosen option is applied, verified, and written in the ledger. Decide with care, not with speed: a decision made without step 1 or step 4 is a guess, and the ledger shows it.

## Forks that cannot be undone

You decide local irreversible forks too. Before you apply one, make it recoverable when that is possible: commit or copy what the act would destroy, and name where the copy is. Under autodecide, a local irreversible fork is decided after creating its restore point without asking the user for confirmation, superseding `decide`'s confirm-before-apply gate. A decision that removes something a consumer uses, discards data, or cannot be reverted from version control is marked `irreversible` in the ledger with its restore point, or with the words `no restore point`. When the act would destroy stored data and no restore point exists, do not apply it; list it with the waiting remote acts instead.

One class is never decided by a vote: an act others can see or that leaves the machine, such as a push, a publication, a deployment, a message, or a paid action. That act still waits for the user's own word on an exact preview; autodecide never approves an external write. Take the local branch of the fork, finish everything else, and list the act as waiting.

This step is done when every local irreversible change has its restore point, or `no restore point`, recorded before applying and every remote or publicly visible act is left unexecuted and listed as waiting.

## Keep the ledger

Add one row per decision as you make it:

| Fork | Options | Pick | Votes | Reason | Undo |
|---|---|---|---|---|---|
| The question in one line | The options considered | The option applied | Each directive and its vote, with any you overruled | One clause | How to reverse it, or `irreversible` with the restore point |

When a later fact shows a decision was wrong, reverse it, and add a row that names the reversed row. Never edit an old row.

This step is done when every applied decision and every reversal has its own unedited row in order.

## When a decision cannot be made

- No option survives the directives: report the fork and the rule that removed each option, and continue with work that does not depend on it.
- The directives contradict each other on every fork of one kind: decide by the vote rule, and state the contradiction once at the top of the ledger.
- A fact the decision needs cannot be found: take the option that is easier to undo, and mark the row `fact missing` with what you looked for.

This step is done when every blocked fork names the blocking rules, every standing contradiction is stated once at the top of the ledger, and every missing-fact decision is marked `fact missing` with what was searched.

## What you hand back

The work, and the ledger printed in full: the directives with their one-line readings, every decision in order, the rows marked `irreversible` or `fact missing` listed again at the end, and the remote acts that wait for the user's word.

This step is done when the work is complete and the full ledger, end-of-ledger callouts, and waiting remote acts are printed in the final reply.
