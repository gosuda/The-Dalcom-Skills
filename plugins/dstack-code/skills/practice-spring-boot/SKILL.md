---
name: practice-spring-boot
description: 'Use when writing, reviewing, or refactoring Spring Boot code, configuration, tests, and build files in Java. Not for plain Java outside Spring, for Kotlin, or for other JVM frameworks.'
---

# Spring Boot practice

Grounded against Spring Boot `4.2.1` / Framework `7.1` / Security `7.2` (2026-12-22; require `>= 4.2.1` because `4.2.0` pins Tomcat `11.0.27` with critical `CVE-2026-118028`). Read Gradle/Maven build files, `libs.versions.toml`/BOM (never override Boot BOM-managed versions like Mockito, Jackson, JUnit, AssertJ, Flyway), `application.{properties,yaml}`, and `src/test` first—never raise pins unasked. Parse untrusted input at boundaries, assert internal invariants fail-fast, and cut over in-scope callers atomically with zero compatibility shims. Follow `practice-java` for Java tooling.

## Picks for new code

- `spring-boot-starter-webmvc` on Tomcat (Undertow removed in 4.0); `RestClient` (`.clone()` shared injected `RestClient.Builder`, always set outbound timeouts) + `RestTestClient` (`@AutoConfigureRestTestClient`) over deprecated `RestTemplate`/`TestRestTemplate`; Spring Data JPA + `JdbcClient` (`.batch()`) + `spring-boot-starter-flyway`; Security 7.2 lambda `SecurityFilterChain` + `Argon2PasswordEncoder` + `spring-boot-starter-security-oauth2-*`; RFC 9457 `ProblemDetail` (set `.instance` explicitly); `spring-boot-starter-opentelemetry` + Actuator + Framework `@Retryable`/`@ConcurrencyLimit`; Testcontainers (`@ServiceConnection`, `spring-boot-testcontainers`).

## Spring Boot 4.0 -> 4.2 & Framework 7 changes

| Area | Stale | Current |
|---|---|---|
| Starters | `-starter-web`, `-web-services`, `-oauth2-*`, `-aop`, bare `-starter-test` / Flyway / Liquibase, `-amqp`, `-pulsar`, Undertow | `-starter-webmvc`, `-webservices`, `-security-oauth2-{client,resource-server,authorization-server}`, `-aspectj`, tech test starters (`-data-jpa-test`, `-security-test`), `-flyway`/`-liquibase`, `-rabbitmq` (or `-amqp-rabbitmq` for AMQP 1.0, `org.springframework.boot.rabbitmq`; reactive Pulsar & Undertow removed) |
| Jackson 3 | `com.fasterxml.jackson.databind.ObjectMapper`, `@JsonComponent`/`@JsonMixin`, `Jackson2ObjectMapperBuilderCustomizer`, `SecurityJackson2Modules` | `tools.jackson.databind.json.JsonMapper` (`@JacksonComponent`, `@JacksonMixin`, `JsonMapperBuilderCustomizer`, `SecurityJacksonModules`; annotations stay `com.fasterxml.jackson.annotation`; `spring.jackson.{read,write}.*` shared vs `spring.jackson.json.*`; classpath modules auto-register unless `find-and-add-modules=false`) |
| HTTP & Web | `AllEncompassingFormHttpMessageConverter`; `server.forward-headers-strategy: native` / implicit `X-Forwarded-Prefix`; `server.tomcat.use-relative-redirects`; `spring.mvc.pathmatch.matching-strategy`; `classpath:/` static root; `HandlerMappingIntrospector` CORS; deep param binding; `spring.session.redis.*` / `spring.dao.exceptiontranslation.*` | `MultipartHttpMessageConverter` (`disableDefaults()` if replacing converters; `WebClient` honors `https.proxyHost`; `spring.http.clients.cookie-handling`); `server.request.header.forwarded.{strategy=web-server,use-prefix=true,naming=rfc-7239}`; `server.tomcat.servlet.*`; `classpath:/static/`; `WebMvcConfigurer.renderUnhandledExceptions(true)`; `WebDataBinder` depth `<=5` (`400` above 5; strict MIME params; `1MB`/`50`-part WebFlux multipart); `spring.session.data.redis.*`, `spring.persistence.exceptiontranslation.enabled`, `${...}` in `@DefaultValue` |
| Data, Tasks & Obs | `management.tracing.enabled`; default-encoding `spring.config.import`; Derby; jOOQ `3.20+` on JDK 17; executor-less `deferred` JPA; eager pool fetch; tuned thread pools; Spring Retry | `management.tracing.export.enabled`, `management.observations.conventions=open-telemetry` (5xx tags exception name; probes on by default; `logging.console.enabled=false`); `[encoding=utf-8]`; JDK `>=21` for jOOQ `3.20+`; `spring.datasource.connection-fetch=lazy`; `spring.threads.virtual.enabled=true` + ordered `TaskDecorator`s + `applicationTaskExecutor`; `org.springframework.resilience.annotation.@Retryable` / `core.retry.RetryTemplate` |
| Tests, Nulls, Sec & Build | `@MockBean`/`@SpyBean`, `SpringRunner`, `JSONassert`, HtmlUnit 4, `@Transactional` rollback on `RANDOM_PORT`; `org.springframework.lang.Nullable` & `javax.{annotation,inject}`; `AccessDecisionManager`; `-DskipTests` for AOT, `layertools`, executable jar scripts, `useTestClasspath` | `@MockitoBean`/`@MockitoSpyBean`/`@TestBean` on test fields, JUnit Jupiter, `JsonUnit`, HtmlUnit `>=5.4`, `UseMainMethod.ALWAYS`, `@AutoConfigureMetrics(useGlobalRegistry = true)`; `org.jspecify.annotations.{Nullable,NonNull}` & `jakarta.*`; Security 7 Authorization API + `authorities-claim-expressions`; `-Dmaven.test.skip=true`, `jarmode=tools`, `java -jar`, `spring-boot.run.testClasspath`, Paketo `ubuntu-resolute-builder` + pinned `runImage` + `BP_SPRING_CLOUD_BINDINGS_DISABLED=true`, `META-INF/build-info.properties`, `<includeOptional>true`, root `org.springframework.boot.{EnvironmentPostProcessor,bootstrap}` |

## Verify

Consent or credential-free sandbox required on untrusted checkouts. Run `practice-java` gates plus AOT test processing:

```sh
timeout 15m ./gradlew processTestAot
```

## References

Load `references/{practices,common-failures,security,concurrency,performance,testing,versions-and-sources}.md` as needed.
