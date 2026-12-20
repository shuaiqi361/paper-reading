---
name: paper-reading
description: >-
  Deep reading of one research paper (any field) as a self-contained visual HTML report that teaches it to
  a reader outside the subfield. Use when the user says paper-reading with a title, link, DOI or PDF, or asks
  to read a paper deeply, walk me through this paper, study this paper with me, help me understand this
  paper from scratch, even if they say summary but mean to learn it. Not for: abstract-level summaries,
  multi-paper surveys, learning a whole topic, citation lookup, the user's own paper.
license: MIT
metadata:
  version: 2.1.0
---

# Paper Reading

Read one research paper and produce a **self-contained HTML report** that teaches it to a competent engineer who has never worked in its subfield — smart, able to follow a derivation, but new to its acronyms, benchmarks, competing methods and coined terms — and that the user can re-learn the paper from in six months without the original.

It exists to prevent two failures: a report written in the paper's private vocabulary (accurate, conveys nothing), and a faithful recap with no judgment (the reader could have read the abstract).

Paths below are relative to this skill's directory (`SKILL_DIR` in commands). Load each file only at the step that names it.

| File | When |
|---|---|
| `references/sources.md` | Steps 0–3: local files, resolving, the three extraction prompts, fetch failures |
| `references/writing.md` | Step 5, before writing: how to make each part teach |
| `references/report-scaffold.md` | Step 5: section order, HTML for the checked pieces, chip format |
| `references/svg-patterns.md` | Step 5: pick a visual form, copy a pattern |
| `references/cold-reader.md` | Step 6: subagent prompt and `cold_reader.json` format |
| `references/audit.md` | Step 6, only if a FAIL survives one fix and looks wrong |
| `scripts/finish_report.py` | Step 6. Builds with `build_report.py` (which inlines `assets/report.css`) and checks with `audit_report.py`. Run these; never open them |

## What the report must do

1. **Meaning before machinery.** A two-sentence, jargon-free nutshell (the broken thing, the fix). `#intuition` in four named beats — background, what went wrong, what a fix would need, what they did and why it works — using no term from `#vocab`; an analogy and where it breaks; the problem picture. Every `#method` step opens with a plain-words gist before notation.
2. **Order for the reader, not the paper.** Payoff first; definitions, background and prior-work briefs on a shelf at the end, reached by link from an inline gloss at first use. Method steps in dependency order.
3. **Precise and defined.** Plain words introduce a precise term, never replace it. Every non-standard term gets a `#vocab` entry.
4. **Show it.** Two visuals with different jobs (the problem, the method), adapted from a pattern; one worked example with real or labelled-illustrative numbers.
5. **Every number traceable.** Each measurement carries a chip naming a table or section, and comes from `notes/claims.md`, which you write while reading. Unverified claims are marked, not deleted.
6. **End with judgment.** `#takeaways`: where the mechanism transfers (and a real link to the user's work, or none); at least three limits, at least one the paper doesn't admit; 2–4 open questions.

**Length:** 900–1,500 words of explanatory prose (600–900 for a short paper); `#vocab`, chips and provenance don't count. Cut coverage — related work, minor ablations, setup boilerplate — never clarity: the nutshell, beats, definitions, gists and visuals stay. If a section runs long, replace paragraphs with a visual or the worked example.

**Effort:** one focused pass, roughly 25–35 tool calls. Past ~50 you are re-reading: stop gathering, write, and flag what you did not confirm.

## Workflow

Step 1 is the only planned checkpoint; after it, run to the end without asking. Stop early only for what only the user can unblock: a paywall, fetches that keep failing, code you need but cannot reach.

**Step 0 — Local files first.** Uploads (`/mnt/user-data/uploads/` on Claude.ai), paths or attachments in the message, the working directory. A local PDF replaces the web copy; a local repo makes the code tier *Reviewed*. Details: `references/sources.md`.

**Step 1 — Resolve the paper.** A link or ID: check it resolves and go on. A title only: one search, then confirm the match with the user.

**Step 2 — One parallel batch, then stop searching.** In a single turn: the code repo, project page, venue and affiliations ("not found" is fine); and one or two searches of the user's own context using the method's *mechanism* keywords, written to `notes/relevance.md` (or that nothing was found).

**Step 3 — Extract, don't ingest.** Run the three aimed extractions in `references/sources.md` (framing, method, numbers) instead of pulling the whole paper into context. Write `notes/claims.md` from the numbers extraction and `notes/terms.md` from the other two *as you read* — once you have absorbed a term you stop noticing it is unfamiliar. A number that never arrives (truncation is common; `sources.md` has the fallbacks) never enters the ledger, and you write around it.

**Step 4 — Prior work, only what the method rests on.** At most two briefs of 2–3 sentences, from what you know; fetch only if you would otherwise guess.

**Step 5 — Write `notes/content.html`.** Read `references/writing.md`, `references/report-scaffold.md` and `references/svg-patterns.md`, then write only the `<header>` and `<section>` elements — the script adds the shell and stylesheet. Base visuals on the paper's own figures and text; invent no structure.

**Step 6 — Finish, audit, deliver.** `OUT` is `/mnt/user-data/outputs` on Claude.ai, else the path the user gave, else the working directory.

```bash
python3 SKILL_DIR/scripts/finish_report.py notes -o OUT/short_name.html          # build + machine audit
python3 SKILL_DIR/scripts/finish_report.py notes -o OUT/short_name.html --final  # + cold-reader verdict
```

Exit 0 passes; exit 2 lists every FAIL to fix in `notes/`. As soon as the first run has built the HTML, start the cold-reader pass (`references/cold-reader.md`) without waiting to fix the FAILs: a subagent that sees only the HTML, never the paper, writing `notes/cold_reader.json`. The two audits find different things — fix both sets in one pass on `content.html`, record a resolution for each cold-reader finding, then re-run with `--final` until it exits 0. If the same FAIL survives a second fix, read `references/audit.md` before working around it. A WARN you disagree with: keep it and say why in one line at handover.

Deliver with this session's file-sharing tool (`present_files` on Claude.ai, `SendUserFile` in Claude Code; otherwise a clickable path), and say in two sentences what the paper does and the single most interesting thing about it. Don't recap the report.
