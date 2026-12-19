# What we mean by good work

**The person using the software decides which difference matters.**

We want to remove repeats from `beta, alpha, beta` without changing who came first. Both `alpha, beta` and `beta, alpha` pass a check for duplicates. Only the second answer keeps the promise.

That is where human judgment belongs. We tell the agent which result we would reject and why. It chooses the method and shows the difference on our input.

## Choices we keep

We would rather teach one command to handle a second case than make people learn two commands for the same job.

We keep a check that can prove us wrong, even when deleting it would make the project smaller.

When someone asks us to open a PR, we verify the branch, push it and open the PR. Asking again at each step makes the person supervise a decision they already made. Merging changes the target branch and force-pushing can discard someone else's work. Those need a human decision on the exact revisions, and a prohibition still wins.
