# First change

Getting started with DStack begins with one bounded local fix requested in plain words and delivered by `autopilot`, on your own input, with no tracker and no publication. You state what result you would reject, `autopilot` changes one file, verifies the result on your inputs, and runs an isolated review before you compare the output before and after.

Install the base plugins first if you have not already. The base installation lives in the [README](../../README.md#install), so this page does not repeat those commands. Confirm your own install with your agent's plugin list command; a recorded install run in [install-proof](../specs/install-proof.md) shows the shape of one result and does not prove your current install.

## Before you start

You need three things:

- A POSIX `sh` and the standard `sort` command, available in an empty directory.
- The base plugins installed, so `autopilot` and `grill-core` are available.
- An isolated read-only reviewer: a separate turn, with neutral instructions, that did not write the change. Without one, the review step reports `not run` and the final verdict stays blocked.

No ticket, hosted runner, mailbox, or setup service is part of this example.

## Create the example

Make a scratch directory and write a one-line script that removes repeats by sorting:

```sh
scratch_dir=$(mktemp -d) && cd "$scratch_dir" &&
  printf '%s\n' 'LC_ALL=C sort -u' > filter.sh &&
  printf 'beta\nalpha\nbeta\n' | sh filter.sh
```

The output is `alpha`, then `beta`. Every name appears once, so a check that only counts duplicates passes this result. The order changed: `beta` came first in the input, and the script moved it after `alpha`. Both answers remove duplicates. Only the first-seen answer keeps the promise you actually care about, the same trade-off described in [SOUL.md](../../SOUL.md).

## Ask for the fix

Try this without a command prefix:

> Fix `filter.sh`. Remove repeats in first-seen order, including one empty line. Change only `filter.sh`. Do not commit or publish.

This request describes a result and sets a boundary. The agent can select `autopilot`, use the input above to distinguish first-seen order from sorted order, and check that empty input still prints nothing. An independent reviewer checks the result. To select the same route explicitly, prefix the request with `/dstack-core:autopilot` in Claude Code or Devin. [Invoke skills](invoke-skills.md) lists other spellings.

If a test already defines the result, try "Fix the failing first-seen-order test in `filter.sh`." Restoring it alone selects `grill-core`; explicitly asking for full delivery, or naming `autopilot`, selects `autopilot`. "Explain how to preserve the order" asks for advice and edits nothing. [Choose work](choose-work.md) covers these differences.

## See the difference

Run the same input again, then two more inputs that separate the answers:

```sh
printf 'beta\nalpha\nbeta\n' | sh filter.sh
printf '\nalpha\n\nbeta\nalpha\n' | sh filter.sh
printf 'gamma\nalpha\ngamma\nbeta\n' | sh filter.sh
sh filter.sh </dev/null
```

The first run prints `beta`, then `alpha`. The second prints one empty line, then `alpha`, then `beta`, each line ending in a newline. The third prints `gamma`, `alpha`, `beta` in that order. The last command prints nothing, not even an empty line. Only `filter.sh` changed; compare the directory before and after to confirm that.

A check that only counts unique lines cannot tell `alpha, beta` from `beta, alpha`. The order of the output lines is the evidence.

## Same shape, different result

Try a boundary instead of an ordering rule: "In `grades.py`, make `letter(90)` return `A`. Keep `letter(89)` at `B` and `letter(59)` at `F`. Change only `grades.py`." Checking 89 alone cannot distinguish `> 90` from `>= 90`. Check 90 as well, then check 59 to catch a change at the upper edge of the failing grade.

## An observed edit is not verified completion

Seeing `beta`, then `alpha` proves the script now does what that input asked. It does not prove the delivery check ran. With no isolated reviewer available, the review is `not run` and the verdict is blocked, even if the edit on screen looks right. With a reviewer, the verdict binds the exact bytes that were reviewed; changing the file afterward cancels it.

Nothing in this example commits, pushes, opens a pull request, or contacts a provider. If you later ask for a PR, that request covers the verified feature-branch push and PR, not a merge. If the result looks wrong, say which output you reject and why; that rejection is the human judgment the next run works from.
