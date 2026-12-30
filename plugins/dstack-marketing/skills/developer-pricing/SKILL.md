---
name: developer-pricing
description: 'Use when designing developer-tool usage-based pricing, free-tier limits, open-core commercial boundaries, spending-cap predictability, or upgrade triggers. Not for pricing-page layout copy: use offer-page-brief.'
---

# Developer pricing

Specify transparent, predictable developer-tool pricing, usage metrics, and free-tier/open-core boundaries in chat without touching billing/repo state or inventing competitor numbers.

## Procedure

1. Require `product` (capabilities, compute/storage/bandwidth/support unit-cost drivers, SaaS/self-hosted/open-core delivery) and `audience` (`solo/hobbyist`, `startup`, `enterprise`), plus optional user-supplied `alternatives`.
2. Pick commercial model (`permanent free tier` preferred over expiring trials for self-serve tools; `freemium`; `open core` with genuinely usable OSS core; `time-limited trial` for high-touch enterprise only) and direct cost-correlated usage metric (`API requests`, `compute time`, `storage`, `bandwidth`, `MAU`, `seats`), rejecting opaque compute units, multi-factor formulas, retry/healthcheck charges, and viral-growth penalties.
3. Keep core DX table stakes free (APIs/SDKs, basic auth/logs, CI/CD, custom domains, dev/test); gate team/scale/governance (RBAC, audit logs, dedicated throughput, SSO/SAML, SLAs) on growth rather than timers, credit-card walls, hidden throttling, or ungrandfathered paywall shifts.
4. Specify spend predictability (live usage + API + month-end projection, configurable threshold/spike alerts, hard/soft/burst caps, itemized unit invoices), non-blocking growth upgrade triggers, tier/overage/commercial-use FAQ requirements, and missing cost inputs needed to set exact rates.
