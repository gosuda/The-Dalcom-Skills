# Keep vs. delete: language-agnostic decision rubric

First check whether a compiler guarantee or the test's own setup settles the assertion. Otherwise name the real failure it detects. If none of these can be established, keep the test pending review.

Critical scoping rule: the compiler proves types and layouts, not semantic mapping. A type check can reject a missing field. It cannot reject a swap between two fields of the same type. A constructor that validates, normalizes, defaults, transforms, or deserializes runs real logic; the test of that logic is a real-bug test no matter how trivial the result type looks. Treat every Delete row as a candidate until the named proof holds for each assertion.

## Decision table with matching proof class

| Test pattern | Static-typed (Rust, TS-strict, Kotlin, Java, C++, OCaml) | Dynamic (Python, JS, Ruby) | Proof class when deleted |
|---|---|---|---|
| Constructor that only assigns parameters, no logic | Delete | Keep as boundary shape, runtime can drift | A compiler guarantee (static); C subsumption if dynamic and a stronger shape test survives |
| Constructor that validates, normalizes, defaults, transforms | Keep, testing logic | Keep | No deletion; if duplicated, C subsumption to the stronger test |
| Identity passthrough (`f(x) == x`, no transform) | Keep if changing the return value can fail the test | Same | B only if the result follows from the test setup, not the implementation |
| Function returns the declared type, no logic | Delete | Keep at I/O boundaries; otherwise consider strict typing first | A compiler guarantee (static only) |
| Mock returns fixture, assert returns fixture | Delete | Delete | B demonstrated tautology |
| Derived default or generated default | Delete | N/A | A compiler or generator guarantee |
| Hand-written custom default or factory with non-obvious logic | Keep | Keep | No deletion; if duplicated, C subsumption |
| Direct field-copy assembly, no logic | Delete | Keep if dynamic field manipulation is plausible | A compiler guarantee (static only) |
| Assembly with mapping, filtering, defaulting | Keep | Keep | No deletion; if duplicated, C subsumption |
| Deserialization and parsing (`from_str`, `serde`, `Zod`, `pydantic`) | Keep, runtime boundary | Keep | No deletion |
| Re-export forwarding (`pub use foo::bar`) | Delete | Delete | A module-system guarantee |
| Parser rejects malformed input | Keep | Keep | No deletion except by C with case-by-case mapping |
| Error-variant semantics | Keep | Keep | No deletion except by C with case-by-case mapping |
| HTTP status and response shape | Keep | Keep | No deletion except by C with case-by-case mapping |
| Authn and authz enforcement (401 and 403 paths) | Keep, security invariant | Keep, security invariant | No deletion except by C proving the same attack path is covered |
| Input validation (length, format, range) | Keep | Keep | No deletion except by C with case-by-case mapping |
| Rate limiting and throttling | Keep | Keep | No deletion except by C with case-by-case mapping |
| Real DB transaction commit plus rollback | Keep | Keep | No deletion except by C with case-by-case mapping |
| File I/O paths, permissions, atomic writes | Keep | Keep | No deletion except by C with case-by-case mapping |
| Network retries, timeouts, partial failures | Keep | Keep | No deletion except by C with case-by-case mapping |
| Concurrency close, deadlock, race semantics | Keep | Keep | No deletion except by C with case-by-case mapping |
| `unsafe` block contract | Keep | N/A | No deletion except by C with case-by-case mapping |
| Property-based invariant | Keep, high signal | Keep, high signal | No deletion except by C with case-by-case mapping |
| Mutation-validated load-bearing test | Keep | Keep | No deletion |

Protected rows protect meaningful coverage, not every file. A redundant protected test may be removed only when surviving coverage demonstrably preserves its required cases and detects the relevant defects. One missed mutant never proves worthlessness; one killed mutant never proves a whole file is load-bearing.

## Proof classes

| Class | When it settles deletion |
|---|---|
| A compiler guarantee | The static checker proves the property. Name the guarantee and the language reference. No production edit. |
| B demonstrated tautology | The test outcome follows from the test itself. Show why no production change except deleting the test changes the outcome. No production edit. |
| C proved subsumption | Surviving tests preserve every required case. Name each survivor and map each case. Run the survivors; they must pass. |
| D meaningful mutation | The named bug the test claims to catch is injected, the test is run, the mutation is reverted immediately. Use only when A through C do not settle the case. |

## Tiebreakers

1. Does the compiler prove the whole assertion, or does the setup force the result? Check class A or B first. Otherwise name a real failure or keep the test pending human review.
2. Does the test fail only when the test itself changes? Then it pins the test, not behavior; class B candidate.
3. Is the test the only cover for this behavior? Keep it; prefer writing a stronger test over deleting the only one.
4. Is the path security-sensitive? Keep even when redundant unless class C proves the same attack path is covered.

## Candidates for class B

The pattern alone is not proof. If a production change could fail the assertion, class B does not apply. Check for a stronger surviving test before removing a redundant assertion.

| Anti-pattern | Why it is worthless |
|---|---|
| Tautology tests | Asserting a value immediately after constructing it with that value |
| Implementation tests | Asserting which private methods ran instead of what public behavior resulted |
| Coverage-driven tests | Written to hit a line, not to catch a bug |
| Snapshot or saved-output pins | The verdict repeats a saved output instead of checking an independent property; any deliberate change requires updating the pin anyway |
