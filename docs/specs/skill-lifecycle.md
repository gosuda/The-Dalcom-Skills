# Skill lifecycle

The lifecycle starts with an authored `SKILL.md` under a plugin. Shipped ends a release cycle. A maintainer can start another cycle by recording a revision or a rename. Merged and Purged retire the old slug. This specification does not cover what a skill does after installation.

Run the automated gates in `.pre-commit-config.yaml`. Record manual decisions and notice checks with the maintainer's name. A passing automated gate does not replace a manual check.

## States

| State | Entry condition | Outgoing |
|---|---|---|
| Drafted | A `SKILL.md` exists at `plugins/<plugin>/skills/<slug>/` and no gate has cleared it | contract, merge, purge, restore |
| Contracted | The frontmatter has valid syntax, its name matches the directory, and a model-invoked skill states a trigger | manifest, quarantine, restore |
| Manifested | `agents/openai.yaml` is generated and matches the frontmatter it derives from | route, quarantine, restore |
| Routable | The voice contract and the route gate both pass, and any licensed upstream carries its notice | ship, merge, quarantine, restore |
| Quarantined | A gate reports red, and the skill is held out of the release rather than shipped broken | reenter, restore |
| Restored | A write verification failed and the checkpoint bytes are back in place | resume |
| Shipped | Release checks pass for the skill's plugin. The slug remains active. | revise, rename, merge, purge |
| Merged | Its content is folded into a named survivor, its slug is retired, and provenance is kept | terminal |
| Purged | Its slug is retired with no survivor | terminal |

## Transitions

| Transition | From | To | Event | Guard | Outcome |
|---|---|---|---|---|---|
| contract | Drafted | Contracted | The metadata gates run | `check-skill-frontmatter` accepts the syntax and `check-skill-routes` accepts the directory name and invocation metadata | The skill has valid metadata |
| manifest | Contracted | Manifested | The generator runs | `render-skill-manifests --check` exits 0 | The skill has a generated Codex manifest |
| route | Manifested | Routable | The automated prose and route gates run and the maintainer reviews notices | `check-voice` and `check-skill-routes` both exit 0 as automated gates; the maintainer's recorded notice review confirms `licenses/NOTICE` covers any upstream | The skill has a valid route for its invocation policy |
| ship | Routable | Shipped | The surface render runs | `check-plugin-surfaces` and `render-plugin-surfaces --check` both exit 0, verifying the distribution structure across the plugin surfaces | The catalog and distribution files agree |
| revise | Shipped | Drafted | The maintainer records a revision | The record names the slug and changed revision | The same slug repeats the release gates |
| rename | Shipped | Drafted | The maintainer records a rename | The record names both slugs. Migrate all callers and attribution in the same change. Do not advance if any live invocation still names the old slug. | The old slug retires. The new slug repeats the release gates. |
| merge | Drafted, Routable, or Shipped | Merged | The maintainer records a merge decision | The record names the survivor. Move the content, preserve notices, and check that no live caller uses the old slug. | The old slug retires |
| purge | Drafted | Purged | The maintainer records a purge decision | The maintainer records the classification as template filler, environment-bound, or narrow novelty. A check finds no live consumers. | The slug is gone |
| purge | Shipped | Purged | The maintainer records a purge decision | A recorded maintainer decision authorizes the purge, and a check confirms no live consumers remain | The slug is gone |
| quarantine | Contracted, Manifested, or Routable | Quarantined | A gate reports red | The maintainer records the failed gate and its exact output | The skill is held out of the release |
| reenter | Quarantined | Contracted | The defect is fixed | The gate that failed now exits 0 | Repeat the manifest, route, and ship gates |
| restore | Drafted, Contracted, Manifested, Routable, or Quarantined | Restored | A write verification fails | The restored bytes match the recorded checkpoint for this work in progress | The tree is unchanged |
| resume | Restored | Drafted | Work resumes | The tree matches the same recorded checkpoint of work in progress | Repeat all release gates |

## Terminal outcomes

| State | Observable result |
|---|---|
| Shipped | The immediate skill directory and generated plugin README list the skill. The plugin has eight dot directories, Hermes plugin files, and entries in seven marketplace registries. The two ship checks verify structure and catalog parity, not client installation. |
| Merged | The slug's directory is gone, the survivor's body carries its content, and `licenses/NOTICE` still names the upstream it came from; no live invocations of the old slug remain, while retained attribution and history may still name it |
| Purged | The slug's directory is gone, no survivor claims its content; no live invocations of the slug remain, while retained attribution and history may still name it |

## Illegal transitions

| Forbidden pair | Why |
|---|---|
| Drafted to Shipped | Skips contract, manifest, and routing at once, so the installer may drop a skill nobody checked |
| Contracted to Shipped | The manifest would be stale against the frontmatter it claims to describe |
| Manifested to Shipped | Skips the prose and route gates, so a skill can ship that no model can route to |
| Drafted to Manifested | Hand-writing a generated manifest, which the next render silently reverts |
| Merged to Shipped | A retired slug resurfacing as its own skill, which duplicates the survivor |
| Purged to Merged | Purged means no survivor exists to fold content into |
| Purged to Shipped | A permanently retired slug cannot return |
| Quarantined to Shipped | Ships a skill whose gate is red |
| Routable to Merged without a recorded decision | A passing route gate does not authorize retirement; retirement requires a recorded decision |
| Restored to Shipped | A restored tree has no verified ladder behind it |
| Merged or Purged to Restored | Only work in progress is restored; a merged or purged slug has no work in progress to restore |

## Completeness

Only retirement states are terminal. Each live state can reach shipment or retirement, but recovery paths may repeat. No two outgoing transitions from one state share both event and guard. Each guard has an automated check or an accountable record. A release cannot skip a mandatory gate.
