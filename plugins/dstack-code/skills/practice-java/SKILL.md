---
name: practice-java
description: 'Use when writing, reviewing, or refactoring Java code, from records and sealed types to virtual threads and nullness. Not for Kotlin or Spring Boot setup.'
---

# Java practice

Grounded against JDK `27` (2026-12-12). Read `pom.xml` or Gradle scripts (`settings.gradle.kts`, `gradle.properties`, wrapper) and CI first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- JDK `25` LTS (premier support to Sep 2030; JDK 26 EOL Sep 2026); Spotless `8.12.0` (Gradle) / `3.12.0` (Maven) + `palantir-java-format` `2.103.0`; Error Prone `2.54.0` + NullAway `0.14.4` + JSpecify `1.0.1` (`@NullMarked`, `@Nullable`); JUnit `6.1.3` + Mockito `5.25.0` + AssertJ `3.27.7`; `ph-unittest-property` `12.9.1` (`PropertyChecker().forAll(...)`; `jqwik >= 1.10` is banned because it injects stdout prompt text targeting AI agents); Jackson `3.3.0` (`tools.jackson`; 3.1 LTS) over Jackson 2 (`com.fasterxml.jackson`).

## JDK 21 -> 27 changes

| Stale | Current | Since |
|---|---|---|
| Pooled virtual threads / `new Thread(r)`; `ReentrantLock` solely to avoid pinning; `ThreadLocal` context | Unpooled `Executors.newVirtualThreadPerTaskExecutor()` / `Thread.ofVirtual()` (JEP 444); plain `synchronized` (non-pinning since JDK 24 JEP 491); `ScopedValue.where(K, v).run(...)` (JDK 25 JEP 506) | 21..25 |
| Custom windowed `Collector`; string/int states or `default` on sealed switch; lone `hashCode`; `Optional.get()` | `Stream.gather` (24 JEP 485); `sealed` interface + `record` variants + `default`-less exhaustive switch; `equals`+`hashCode` + `@NullMarked`/`@Nullable`; `orElseThrow()` | 17..25 |
| Boilerplate `public static void main`; wildcard import stacks; post-`super(...)` factory workarounds; `_` identifier | Compact `void main()` + `IO.println` (25 JEP 512); `import module java.base;` (25 JEP 511); pre-`super(...)`/`this(...)` statements (25 JEP 513); unnamed `_` bindings (22 JEP 456) | 22..25 |
| `STR."..."` templates; shipping preview `StructuredTaskScope`, primitive patterns, or Vector API; `SecurityManager`, `java.applet`, 32-bit x86, reflective `final` mutation, ASM classfile parsing | `STR` withdrawn (use `formatted()`); keep JDK 27 previews/incubators (JEPs 533, 532, 537) out of prod; strip dead `SecurityManager` (24) / `applet` (26) / x86-32 (25); audit `--illegal-final-field-mutation=deny` (26 JEP 500); use stdlib Class-File API (24 JEP 484) and HTTP/3 `HttpClient` (26 JEP 517) | 23..27 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (`spotlessApply` / `spotless:apply` mutates files; `compileJava` enforces Error Prone + NullAway):

```sh
# Gradle:
timeout 300 ./gradlew spotlessCheck && timeout 600 ./gradlew compileJava && timeout 900 ./gradlew test
# Maven:
timeout 300 mvn spotless:check && timeout 600 mvn -B compile && timeout 900 mvn -B test
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
