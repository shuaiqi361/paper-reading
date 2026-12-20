# Changelog

All notable changes to this skill will be documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] — 2026-12-19

### Changed — breaking

- **Output is a single self-contained HTML report**, not Markdown. `scripts/build_report.py` wraps a content fragment in the shell and inlines `assets/report.css`, so the stylesheet is never retyped.
- **Single-agent workflow with two audits** replaces the 3-agent Producer A / Producer B / QC orchestration: a machine audit (`scripts/audit_report.py`, cross-checking `notes/claims.md` and `notes/terms.md`) and a cold-reader subagent that sees only the HTML.
- **Order for the reader, not the paper.** Nutshell → four-beat intuition → claim → what matters → method → results → takeaways; definitions move to a shelf at the end, reached from inline glosses.
- **Three aimed extractions** of the paper (framing, method, numbers) replace whole-paper ingestion; the numbers extraction becomes the claims ledger.
- **Takeaways require judgment**: where the mechanism transfers, ≥3 limits with at least one the paper does not admit (tagged paper / ours), and open questions.
- Runs on Claude.ai (`/mnt/user-data/`, `present_files`) as well as Claude Code.

### Removed

- `references/orchestration.md`, `references/output-template.md`, `references/math-rendering.md`, `references/edge-cases.md` — superseded by `references/report-scaffold.md`, `references/svg-patterns.md`, `references/audit.md` and the two scripts. Edge cases now live in `SKILL.md`.
- The v1 example moves to `examples/v1/`.

### Fixed

- Frontmatter `version` lives under `metadata:` — the skill validator (and Claude.ai upload) rejects unknown top-level keys.

## [1.0.1] — 2026-04-24

### Changed

- Elevated "Don't silently degrade" to a top-level guiding principle in `SKILL.md` (alongside Feynman and Pareto) for visibility; removed the standalone trailing section.
- Surfaced the Pareto callout icon set (🎯 / 🔧 / 📎 / ⚠️ / 🔕) in the `SKILL.md` output structure so it's visible without reading `references/output-template.md`.
- Consolidated math-rendering rules: `references/orchestration.md` no longer duplicates a partial subset of the rules. Producer prompts now point to `references/math-rendering.md`, and the lead prepends its verbatim contents when dispatching producer subagents. Prevents drift from the designated source of truth.

## [1.0.0] — 2026-04-24

### Added

- Initial public release.
- `paper-reading` skill: produces a teaching-grade deep reading of a research paper following the Feynman Technique (teach, don't list) and the Pareto Principle (the vital 20% of the paper gets 80% of the space).
- **3-agent default workflow**: Lead dispatches Producer A (Math & Method) and Producer B (Context & Code) in parallel, then a QC subagent merges and verifies — see `references/orchestration.md`.
- **Tracing prior work as a first-class step.** Load-bearing references the paper assumes you already know get inline 3–5-sentence briefs at the point in the walkthrough where the reader would be asking *"wait, what's that?"*.
- **Math rendering rules** for cross-renderer compatibility (GitHub, KaTeX/MathJax viewers, Markdown editors). Inline `$...$`, multi-line `$$`, `\lt`/`\gt` instead of `<`/`>` — see `references/math-rendering.md`.
- **Discipline-agnostic.** Tested across ML, systems, and non-ML papers; tone tweaks for theory, empirical-science, and survey papers documented in `references/edge-cases.md`.
- **Edge-case playbook** for paywalled, off-arXiv, multi-match, no-public-code, and inaccessible-code situations — never silently degrade.
- Output template + writing-style rules in `references/output-template.md`.
- Example reading checked into `examples/`.
