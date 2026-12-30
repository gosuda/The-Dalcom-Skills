# What we mean by good work

**The person using the software decides which difference matters.**

We want to remove repeats from `beta, alpha, beta` without changing who came first. Both `alpha, beta` and `beta, alpha` pass a check for duplicates. Only the second answer keeps the promise.

That is where human judgment belongs. We tell the agent which result we would reject and why. It chooses the method and shows the difference on our input.

## Choices we keep

We would rather teach one command to handle a second case than make people learn two commands for the same job.

We keep a check that can prove us wrong, even when deleting it would make the project smaller.

When structure or assumptions rot, we enforce offensive programming and breaking-driven cutovers rather than defensive internal guards, compatibility shims, expand-contract phases, or deprecation cycles. Parse untrusted input once at the boundary, trust invariants inside, fail fast when an invariant breaks, and cut over in-scope interior and exported surfaces atomically while reserving the human gate for stored data or history loss, unmigrated out-of-scope consumers, credentials, spending, and irreversible actions.

We keep skills and prompts minimal and measure simplification by real entropy reduction: fewer reachable states, branches, special cases, concepts, and duplicate owners, never ceremony, hidden wrappers, or moved flags that leave the state space intact.

When someone asks us to open a PR, we verify the branch, push it and open the PR. Asking again at each step makes the person supervise a decision they already made. Merging changes the target branch and force-pushing can discard someone else's work. Those need a human decision on the exact revisions, and a prohibition still wins.
