# DStack Writing

DStack workflows for documentation, editorial prose, and copy. Install it with `claude plugin install dstack-writing@dstack` in Claude Code. Or use `codex plugin add dstack-writing@dstack` in Codex. Claude Code invokes its skills as `/dstack-writing:<slug>`. Read a skill's SKILL.md before you recommend it.

## Routes

- For a project's README, `/skill:good-readme` covers README work only. dstack-marketing `/skill:developer-discovery-surfaces` covers audits only: a discovery audit and a human submission packet. Never submit the packet. `/skill:developer-docs-led-growth` covers a read-only audit and plan. Core `/skill:unslop` handles prose. It is not a publication requirement.
- Documentation: `/skill:docs-writing` covers Diataxis types. `/skill:docs-update` (user only) needs an explicit sync request first. Choose a delivery mode first: local commits or an approved PR on a feature branch. Core `/skill:sync-docs` reports drift by default after a behavior change. Apply mode covers only narrowly scoped version or changelog fixes. `/skill:rewrite-clean-v0` rewrites a document that reads as sediment. `/skill:reorder` reorders a drifted listing. `/skill:copywriting` handles product copy.
- Plain language by language: English, Korean, or French prose (including Korean spelling-only checks): `/skill:humanizer-plain`; controlled technical procedures, runbooks, and manuals in English or Korean: `/skill:humanizer-ste`. For a combined edit, use core `/skill:unslop` before the humanizer.
- Turning an idea into words: `/skill:articulate` (user only). Rhythm: `/skill:rhythmic-taste` (user only). Collaborative documents: `/skill:proof` (user only).
