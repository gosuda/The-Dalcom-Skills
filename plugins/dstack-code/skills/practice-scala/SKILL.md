---
name: practice-scala
description: 'Use when writing, reviewing, or refactoring Scala source, sbt or Scala CLI builds, and their tests. Not for Java or Kotlin code, or for Spark jobs written in another language.'
---

# Scala practice

Grounded against Scala `3.10.1` (2026-12-12). Read `build.sbt` (`scalaVersion`, `scalacOptions`), `project/build.properties`, `project/plugins.sbt`, `.scalafmt.conf`, `.scalafix.conf`, `.jvmopts`, and `//> using` directives first—never raise pins unasked. Scala `>= 3.8` and Scala CLI launcher require JDK `>= 17` (pass `--jvm 11` to Scala CLI `1.19+` when targeting older JVMs). Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims.

## Picks for new code

- Scala `3.9` LTS (patches through `2029-09+`; `3.10` Next drops Scala 2 cross-building); `sbt` `2.1.2` (`sbt-scalafix_sbt2_3`) or Scala CLI `1.20.0` (`scala-cli --power package`; replaces Ammonite, dropped in `3.9`); `munit` `1.3.6`; `circe` `0.14.17`. Pin stable releases, never Maven `latest` pre-releases (`ScalaTest 3.3.0-SNAP4`, `circe 0.15.0-M1`, `http4s 1.0.0-M50`, `doobie 1.0.0-RC12`, `skunk 2.0.0-RC3`).

## Scala 3.4 -> 3.10 changes & compatibility traps

| Stale | Current | Since |
|---|---|---|
| `A with B`; `List[_]`; `xs: _*`; `var x = _`; `private[this]`; `xs.map(f _)`; non-`infix` backtick op; refutable `for` without `case`; implicit context-bound arg | `A & B` (error on 3.10); `List[?]`; `xs*`; `compiletime.uninitialized`; `private`; `xs.map(f)`; `infix` or plain call; `for case x: Int <- xs`; `Array.empty(using ClassTag.Int)` (replay `-source:3.4-migration`..`3.9-migration -rewrite` sequentially) | 3.4..3.10 |
| `summon` on context bound / repeated context bounds / implicit context params; element-wise conversion; unnamed tuples; bincompat-breaking `inline` | `[A: Monoid as m]`, `[X: {Ordering, Show}]`, explicit `using` params (3.6); `into IterableOnce[A]` / `Conversion.into[T]` (3.9); named tuples SIP-58 & `@publicInBinary` (3.7) | 3.6..3.9 |
| Most-specific `given` tie-break; `"".tail`/`.init`; private-companion `given`; `Predef.ArrowAssoc` / `Rich*` classes; top-level `this` | Most-general `given` (`-source:3.7-migration` warns); guard `nonEmpty`; public companion `given`; inline extension `->`; object-wrapped `this`; `strictEquality` without `CanEqual` (SIP-67), Java record `case Point(x, y)`, `"a\sb"`, `-Wunreasonable-catch` (`NonFatal`), no `synchronized` on value-based Java classes (JDK 28 failure), `-Xmax-fuel` + `-Xss` (keep `-preview`/`-language:experimental.*` features like `@unroll`, same-line `: v =>`, `'''` off unless enabled) | 3.7..3.10.1 |
| Compatibility traps: `lazy val` from 3.0..3.7 on JDK `>=24`; 3.9 TASTy in 3.3 or Scala 2.13 `-Ytasty-reader` on `>=3.8`; `scala-reflect` (Spark) on `>=3.8`; MiMa `<1.2.1`; old ZIO on 3.10 | Scala `>=3.8` uses `VarHandle` over `Unsafe`; `-Ytasty-reader` stops at 3.7; MiMa `>=1.2.1`; ZIO `2.1.26` + `zio-blocks 0.0.54` + `izumi-reflect 3.0.10` + `neotype 0.7.2`; stage upgrades: build tool -> JDK 17+ -> Scala.js -> Scala (3.7.4/3.9.0) -> libs | 3.8..3.10 |

## Verify

Consent or credential-free sandbox required on untrusted checkouts (enable `-Wall`, plus `semanticdbEnabled := true` and `-Wunused:imports` for Scalafix; `scalafmtAll`/`scala-cli fmt` mutate files):

```sh
# sbt:
timeout 10m sbt scalafmtCheckAll && timeout 20m sbt compile && timeout 20m sbt Test/test
# Scala CLI:
timeout 5m scala-cli fmt --check . && timeout 10m scala-cli compile . && timeout 10m scala-cli test .
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
