---
name: practice-kotlin
description: 'Use when writing, reviewing, or refactoring Kotlin code. Not for Android layout XML, Gradle plugin development, or Swift sources.'
---

# Kotlin practice

Grounded against Kotlin `2.5.0` (2026-12-12). Read `build.gradle.kts`, `settings.gradle.kts`, `gradle.properties`, `gradle-wrapper.properties`, or `pom.xml` (`<kotlin.version>`) first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

- Toolchain traps: never pin `-language-version` `< 2.2` (2.0/2.1 removed in 2.5.0); compiler requires JDK `>= 17` (`-Xallow-pre-17-runtime-jdk` deprecated in 2.5.20) and explicit `kotlin { jvmToolchain(17) }` (default JVM target is still 1.8); keep `.java` out of `src/*/kotlin` and never commit `.kotlin/`; KMP requires Gradle `8.14.9` or `>= 9.9.4` (`8.14..8.14.8` and `9.0.0..9.9.3` carry critical code-injection advisories; AGP `>= 9.0` needs Gradle `>= 9.9.4` and omits `kotlin-android`).

## Picks for new code

- `ktlint` `2.0.0` + `detekt`; unused-return-value checker in `full` mode (`@MustUseReturnValues`, `returnsResultOf()`, `val _ = ...`); Kotest (`useJUnitPlatform()`) + `kotest-property`; Arrow `2.3.0.1` `Either` / `Raise` DSL (`context(_: Raise<E>)`, `either { }`, `ensure`, `fold` at boundaries) over domain exceptions; Dagger/Hilt over Koin; KSP2 over KAPT; `kotlinx.datetime` and `kotlin.uuid.Uuid` (2.4+) in shared code.

## Kotlin 2.4 -> 2.5 changes

| Stale | Current | Since |
|---|---|---|
| Manual dependency threading or 1.6.20 context receivers; context params on ctors/backed properties | `context(users: UserService) fun f(...)` (`_` + `contextOf<T>()` for anonymous; forbidden on ctors/backed/delegated properties; `-Xexplicit-context-arguments` stays experimental) | 2.4.0 |
| Assuming `val (name, age) = p` matches by name; unverified `-Xname-based-destructuring=complete` | Positional by default; write `(val name, val age) = p` or `(val personName = name) = p` (run `name-mismatch` before `complete`) | 2.5.0 |
| `if (x == y) x.foo()` against nullable-bound generic/Java platform `y`; unannotated `select(1.0, 1L)!!`; bare `error("...")` line before local `class`/`fun` | Explicit null check / `@NotNull`; explicit type on intersection bounds; terminate/move `error(...)` so it is not parsed as `error class` modifier | 2.5.0 |
| Runtime string folding in `val`; `2 * PI`; hand-rolled sort checks; `Char` as Unicode code point | Compile-time `const val` (`.lowercase()`, `.uppercase()`, `.trim()`, enum `.name`, `KCallable`); `kotlin.math.TAU`; `.isSorted*()` (2.4.0); experimental `kotlin.text.unicode.CodePoint` (keep `@OptIn` awareness for `allDistinct*`/`allEqual*`/map `*IfNull`/`Boolean.onTrue`) | 2.4..2.5 |
| `@JvmOverloads` churn on evolving APIs; internal `PropertyReferenceImpl` casts; identity-free multi-prop `data class`; experimental `companion` blocks | `@IntroducedAt("x.y")` per added optional param (never mix with `@JvmOverloads`); `KCallable.container`; `@JvmInline value class` (recursive value-class bounds error in 2.5.0; `-Xfull-value-classes` & `-Xcompanion-blocks-and-extensions` remain experimental) | 2.5.0 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`ktlint --format` and `detekt --auto-correct` mutate files—re-run check mode afterward):

```sh
timeout 300 ktlint && timeout 600 ./gradlew detekt
timeout 600 ./gradlew compileKotlin compileTestKotlin && timeout 900 ./gradlew test
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing}.md` as needed.
