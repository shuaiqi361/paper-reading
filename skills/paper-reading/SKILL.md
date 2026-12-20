---
name: paper-reading
description: >-
  Deep reading of an ML/AI/CV research paper, delivered as a self-contained visual HTML report that teaches it
  to someone outside the subfield. Use whenever the user says "paper-reading" with a title or link, or asks
  you to "read this paper deeply", "walk me through this paper", "give me a deep summary of this paper", "help
  me understand this paper from scratch", "study this paper with me", or similar. Trigger over a plain summary
  whenever the intent is to actually learn a specific paper.
license: MIT
metadata:
  version: 2.0.0
---

# Paper Reading

Deeply read a research paper (primarily ML / AI / CV) and produce a **self-contained, visual HTML report** that teaches it to someone who does not work in its subfield — and that the user can return to in six months and re-learn the paper from, without re-opening the original.

**This should take one focused pass, not an afternoon.** Roughly 25–35 tool calls end to end. If you are past 50 you are re-reading rather than reading: stop gathering and start writing, flagging what you did not confirm. Two habits cause almost all the overrun — pulling the whole paper into context when three targeted extractions would do, and retyping the HTML shell that `build_report.py` already owns. Both are handled below; trust them.

Paths are relative to this skill's directory (in Claude Code usually `~/.claude/skills/paper-reading/`). Load each only at the step that needs it.

| File | What it is | Load it |
|---|---|---|
| `references/svg-patterns.md` | Visual-form picker + inline SVG patterns | Step 5 |
| `references/report-scaffold.md` | Section order + the four pieces that carry the report | Step 5 |
| `scripts/build_report.py` | Wraps your content in the shell. **Run it, never read it** | Step 6 |
| `scripts/audit_report.py` | The validator. **Run it, never read it** | Step 6 |
| `references/audit.md` | Escape hatches, for when a finding looks wrong | Step 6, only then |

---

## Who you are writing for

**A competent engineer who has never read anything in this subfield.** Smart, able to follow a derivation, but with zero exposure to this line of work — they do not know the acronyms, the benchmarks, the competing methods, or the term the authors invented in Section 3.

The failure this skill exists to prevent: a report whose opening is technically accurate and conveys nothing, because it is written in the paper's private vocabulary. The second failure, just as common: a report that is a faithful recap with no judgment in it, which the reader could have got from the abstract.

---

## Six principles

### 1. Meaning before machinery — at every scale

This applies three times over, and all three are load-bearing.

**At the top of the report**, a `.nutshell`: two sentences, zero jargon, one naming the broken thing and one naming the fix. Not a teaser — the thing a reader could repeat to a colleague an hour later having read nothing else. Write it last, when you understand the paper well enough to be brief.

**In `#intuition`**, four named beats in this order: *Background* (what people were doing, why anyone cared) → *What went wrong* (the concrete failure with its cost, not "was inefficient") → *What a fix would need* (the shape of the solution space, so the paper's choice reads as a choice) → *What they did, and why it works*. Named beats, not one block of prose: the reader is orienting, and labels let them orient.

Hard constraint: **no term defined in `#vocab` may appear in `#intuition`.** If the idea cannot be stated without the authors' coined term, you do not yet understand it — keep working until you can. (The method's *name*, used as a bare label, is the one exception.)

**Reach for an analogy**, and then say where it breaks. For a reader outside the subfield this is often what makes the paper click, and the breaking point is what stops it from quietly misleading them. If no honest analogy exists, say so in a sentence rather than forcing one.

**In `#method`**, every step opens with a `<p class="gist">` — the step in plain words — before the precise version. A reader lost at step 2 is lost for the rest of the report, and it is the formal statement that loses them. The plain sentence gives them something to hold while they read it. Pseudocode and notation come *after* their gist, never instead of one.

> **Bad** — accurate, teaches nothing: "We introduce PAF-Net, which replaces dense correspondence volumes with a sparse anchor-propagation field, yielding consistent gains on the standard benchmarks."
>
> **Good:** "To tell how a camera moved between two photos, existing methods compare every pixel in one image against every pixel in the other, then pick the best matches. That comparison is the expensive part — cost grows with the square of image size, so high-resolution images became impractical. This paper's observation is that most of those comparisons are wasted: a few hundred well-chosen points are enough to pin down the motion, and the rest of the image can inherit the answer from its nearest chosen point."

Test by deletion: if the reader read only `#intuition` and stopped, could they explain to a colleague what problem this solves and roughly how? If not, rewrite it.

### 2. Order for the reader, not for the paper

A paper's section order serves peer review: context for the committee, background that establishes the authors read the literature, method presented in the order it was built. None of that is the order someone *learning* it needs. Reorder freely, and note in `#provenance` when you did.

Two rules follow, and together they are most of what makes a report readable.

**Payoff first.** Intuition, then the claim, then what matters, then the method, then results, then your judgment. Everything the reader might want to *look up* — definitions, background, prior-work briefs — goes on a shelf at the end, reachable by link from the line that needed it. The earlier version of this skill put the vocabulary above the TL;DR so that no term could appear undefined; the effect was a wall of definitions in front of a reader who had not yet been told anything. Inline glosses solve the same problem without blocking the road.

**Nothing front-loaded that isn't load-bearing.** Background earns its place by being needed to follow the *next* paragraph; anything needed only for completeness is shelf material. `#intuition` has four short beats, not four essays — if it is running past ~350 words, background has crept in and belongs at the back. Inside `#method`, sequence steps by dependency — what the reader must hold before the next step makes sense — which is frequently not the paper's order, especially when the paper defers its central trick to Section 3.4.

### 3. Precise and defined — never vague, never undefined

Two opposite failures, both wrong:

| | Example | Verdict |
|---|---|---|
| Undefined jargon | "...applies a sparse anchor-propagation field over the cost volume." | Reader learns nothing |
| Vague simplification | "...uses a clever trick to speed up matching." | Learns nothing, and now it's imprecise too |
| **Precise and defined** | "...builds a **cost volume** — a 3-D table holding, for every pixel and every candidate shift, how well that pixel matches under that shift — and fills most of it by copying from nearby entries rather than computing it." | **Correct** |

Plain words are how you *introduce* a precise term, never a substitute for it. "Approximately" is not an improvement on "to within 2%."

- **Every non-standard term gets a `#vocab` entry** — coined terms, unexpanded acronyms, and anything standard-in-this-subfield an outsider would not know. When in doubt, include it: an unnecessary entry costs a line, a missing one costs the section.
- **First use carries a gloss *and* a link**: `the <a class="term-ref" href="#g-cost-volume">cost volume</a> (a table scoring every pixel against every candidate shift)`. The gloss is what lets the full definitions live on the shelf at the end instead of blocking the road — a reader who never clicks still follows the sentence.
- **Notation gets unpacked in words** — what each symbol ranges over and what it means physically. Prefer prose to algebra, but when the equation is the contribution, show it and narrate every term.

**Words to delete on sight** (flourish, not information): leverage, novel, seminal, paradigm, elegant, powerful, rich, holistic, unlock, delve, crucially, notably, robustly, seamlessly, cutting-edge, game-changing, state-of-the-art *as praise rather than a specific comparison*, and "significantly" without a number.

### 4. Show it, don't only say it

**Exactly two visuals is the normal report**; a third only when it replaces prose that would otherwise run long. They must do different jobs:

- **A picture of the problem**, inside `#intuition` — before/after, what-goes-wrong, or the geometric situation. The most-skipped visual and the one most likely to make the paper click.
- **A picture of the method** — its shape, its data flow, its contribution marked.

Pick the form from `references/svg-patterns.md` and copy the matching pattern. Build them as inline SVG by hand: no dependencies, no render failures, one file. **Adapt a pattern, don't compose from scratch** — retitle the nodes, adjust a few widths, stop. Hand-tuning coordinates for polish is the single easiest way to lose twenty minutes for no reader benefit. A slightly rough SVG that is accurate beats a polished one with invented structure; draw anything you're unsure of with a dashed border and a `?`, and say so in the caption.

**Also include a worked example** wherever the method permits one. Trace one concrete input through with real shapes and real (or clearly-labelled illustrative) numbers: "one 512×384 image enters; the encoder produces a 64×48 feature grid; 300 anchors are selected; each solves a 6-parameter fit; the remaining 2,772 cells copy from their nearest anchor." One worked example routinely replaces three paragraphs and is remembered longer than either.

### 5. Every number carries its source, every unverified claim is marked

Keep a claims ledger at `notes/claims.md`, one line per number, written **while reading** — not reconstructed afterwards from the report, which defeats the check entirely. Step 3's extraction is built to produce this almost for free.

```
47.3 | PSNR | Mip-NeRF 360 outdoor | vs 44.1 for 3DGS | Table 2, row 4 | arxiv.org/html/2405.12345#S4.T2
3.2x | training speedup | same hardware (1x A100) | vs baseline | §5.1 para 2 | same
```

In the HTML, every *measurement* carries a visible chip: `<span class="num">47.3 dB<span class="src" title="Table 2, row 4">Tbl 2</span></span>`. Three exemptions, because chipping them is noise: numbers inside `<code>`/`<pre>`, numbers in a table with a Source column, and a worked example whose heading says its sizes are illustrative. Every chip names a specific location — `Table 2`, `§4.3`, `Fig 5 caption`, `repo: train.py:88` — never a bare "the paper."

Wrap any inferred or unconfirmed claim in `<span class="unsure" title="why">…</span>`; banner a whole unverified section with `<div class="unclear-banner">`. Never delete a claim for being uncertain — flag it, unless it would actively mislead, in which case omit it and invent nothing in its place.

A **Sources & provenance** footer closes the report: paper link, code link, which sections and tables you actually read, and the code access tier (*Reviewed* / *Inferred from paper* / *User-provided* / *Not accessed*). If any part came from search snippets rather than the paper, that footer says so and the affected section carries an `.unclear-banner`.

### 6. End with judgment, not summary

The closing `#takeaways` is where you earn the reader's time, and it has three parts.

**(a) Where this transfers.** Be specific about *what* is reusable — usually the mechanism, not the application. "The anchor-and-propagate structure is independent of matching: anywhere you fill a dense grid whose neighbours are highly correlated, the same two-stage split applies." Then connect it to the user's own work from what Step 2's search turned up. A real connection, named concretely, or nothing — a fabricated one is worse than an absent one.

**(b) Limits — at least three, at least one the paper does not admit.** Tag each with who says so: `<span class="who" data-who="paper">paper</span>` or `data-who="ours"`. The split is the whole point. A limitation the authors list took no reading to find and the reader could have got it from the abstract; the one *you* found is why they came to you. Papers rarely have a limitations section worth the name, so expect to supply these yourself — look for an assumption that only holds for their data, a cost hidden in preprocessing, a baseline comparison that is not quite apples-to-apples, a hyperparameter tuned per dataset and never ablated, a result reported only where it is strongest. Being unsure is not a reason to omit one; mark it `.unsure` and say what would settle it.

**(c) What is still open.** Two to four genuine unresolved questions — about the work, or about your own reading of it. "I could not determine whether anchor selection is differentiable; the paper does not say and the code was not released" is a good entry.

---

## Length

Brevity applies to **coverage**, not **clarity**. Cut related work, minor ablations, setup boilerplate, and anything in the paper only because papers need it. Never cut the nutshell, the beats, a definition, a gist line, or a visual to save space.

- **Explanatory prose: 900–1,500 words.** The auditor warns outside 650–1,800. Short workshop papers sit at the bottom, dense systems papers at the top.
- `#vocab`, source chips and the provenance footer do **not** count against that budget.
- If a section feels long, the fix is a visual or a worked example replacing two paragraphs — not deleting explanation.

---

## Workflow

Step 1 is the **only planned checkpoint**. After it, run end to end — do not stop for approval. A paywall, a failed fetch or inaccessible code forces an unplanned stop because only the user can unblock it; there are no others.

### Step 0 — Check uploads and local files

**Before any web fetch**, look for files the user gave you: on Claude.ai list `/mnt/user-data/uploads/`; in Claude Code / Antigravity check paths in the message, attachments and the working directory. Local files beat online sources: no rate limits, authoritative. PDFs → the environment's PDF reader (`pdf-reading` skill on Claude.ai, `Read` or the `pdf` skill in Claude Code, `read_file` in Antigravity), and skip arXiv entirely. Archives or local repos → unpack to a scratch folder (`/home/claude/paper-code/` on Claude.ai), read the README and the file implementing the core method (upgrades the code tier to *Reviewed*). Loose `.py`/`.cu`/`.md` → treat as fetched from the repo. Announce what you found in one line and continue.

### Step 1 — Resolve the paper

Link or ID: verify it resolves, continue. Title only: one search, then **confirm with the user** — *"I found: [title], [authors], [venue year], [link]. Is this the one?"* Confirm a single clear hit; only present a list if two or three are genuinely plausible.

Normalize arXiv URLs to `html/{id}` (preferred reading), `abs/{id}` (metadata), `e-print/{id}` (LaTeX), `pdf/{id}` (last resort).

### Step 2 — One parallel batch, then stop searching

Fire these together in a single turn and do not return to them:

- code repo (`"[title]" github`), project page, venue and affiliations — if not easily found, note "not found" and move on;
- a search of the user's own context with **mechanism** keywords from the method (the data structure, the hardware target — not the paper's title), for Principle 6(a): `conversation_search` on Claude.ai; the active workspace, local notes and memory in Claude Code / Antigravity. One or two calls. Record what you find in `notes/relevance.md`, or record that you found nothing.

### Step 3 — Extract with aimed prompts, not whole-paper ingestion

This is where runs get long. Pulling a full arXiv HTML page into context costs tens of thousands of tokens and buries the four things you actually need. Instead fetch the same URL **three times in one turn**, each with a prompt aimed at one job (the fetch is cached, so only the first pays for the page):

1. *"Return verbatim the abstract, the introduction's problem statement and contribution list, and the conclusion. Then the caption of Figure 1. Then list every acronym and author-coined term with where it is introduced."*
2. *"Return verbatim the full method section(s), including every equation, every algorithm block and every numbered step. Do not summarize, do not omit steps. Then list any term introduced here that the earlier sections did not define."*
3. *"List every quantitative result: the number, its metric, its dataset or setting, what it is compared against, and the exact table or section it came from. Include training and inference cost figures. Do not round, do not omit rows."*

Call 3 **is** `notes/claims.md` — transcribe its output straight into the ledger rather than re-deriving it. Calls 1 and 2 give you `notes/terms.md` the same way: one term per line, every acronym, every coined word, every term you had to stop and think about. Catching these on the first pass is the only reliable way; on re-read you have absorbed them and no longer notice they are unfamiliar. Create `notes/` now — Step 6's auditor reads both files and their paths matter.

Go back to the raw page only for a specific thing an extraction left ambiguous. For an uploaded PDF, the same three jobs map onto targeted page ranges; read the method pages in full and the tables for numbers.

**Watch for truncation — it is the common failure, not fetch errors.** Long arXiv HTML pages get cut off mid-document, and the results table is near the end, so call 3 routinely comes back saying the page ended before Table 1. The extraction will tell you; believe it rather than filling the gap from memory. The remedy that works is `ar5iv.labs.arxiv.org/html/{id}`, which renders the same paper differently and generally carries the full table. Then the PDF, then an upload. If a number never arrives, it never enters `notes/claims.md`, the auditor fails any chip carrying it, and you write around it — that chain is working as intended, not a problem to route around.

Extractions also flag genuine ambiguity — a table whose column groups are unlabeled, a symbol used two ways. Resolve it against the caption if you can; otherwise mark the claim `.unsure` and say what would settle it. A number you could not attach to a dataset is not a number you can report.

**When fetches fail** (arXiv rate-limits aggressively): do other useful work and come back in a few minutes rather than retrying immediately; try sibling URLs (`html/{id}v2`, the abstract page); then ask for an upload — *"I'm hitting arXiv rate limits. If you can attach the PDF I'll use that directly — otherwise I'll reconstruct from search snippets and flag it."* Snippets are the last resort, and they get bannered in the output.

### Step 4 — Trace prior work, but only what the method rests on

When the paper says *"we use [X] features"* or *"following [Y], we…"* without re-explaining, write **2–3 sentences** on the specific part being used. **At most two briefs** — these are the easiest place to lose half an hour on background the reader does not need. If you know the prior work well, write the brief from that knowledge and move on; fetch only when you'd otherwise be guessing.

> **DINOv2** (Oquab et al., 2023) is a self-supervised vision transformer whose features capture semantic correspondence across images without labels. This paper uses them as input because they are dense and semantically meaningful without task-specific training.

### Step 5 — Write the content file

Read `references/report-scaffold.md` and `references/svg-patterns.md` now. Write **only** the `<header>` and `<section>` elements to `notes/content.html` — no doctype, no `<head>`, no `<style>`, no `<main>`. The shell and the stylesheet belong to the builder, and re-typing them is the single largest waste in this workflow. Base visuals strictly on the paper's own figures and text; invent no structure.

### Step 6 — Build, audit, deliver

```bash
python3 <skill-dir>/scripts/build_report.py notes/content.html -o <out-dir>/<short_name>.html
python3 <skill-dir>/scripts/audit_report.py <out-dir>/<short_name>.html \
        --terms notes/terms.md --claims notes/claims.md
```

`<out-dir>` is `/mnt/user-data/outputs` on Claude.ai; elsewhere the user-specified path, else the working directory. Both scripts are stdlib-only and run on any Python 3.

The ledgers are not garnish. Without `--terms` the auditor can only see that a *definition went unused*, not that a term went **undefined** — the actual failure. Without `--claims` it checks that chips exist but never that a number was read rather than recalled.

**In the same turn as the audit**, spawn a cold-reader subagent with the `Agent` tool, giving it **only** the HTML — never the paper — and these questions:

1. What problem does this paper solve, and why was it hard? (From `#intuition` alone.)
2. What is the method, in three sentences?
3. List every term used that the report never explained.
4. List every number it could not check.
5. Does `#takeaways` tell you anything you could not have guessed from the abstract?

Running it alongside the machine audit is deliberate — the two find different things, and one combined fix pass is far cheaper than two serial loops. If it cannot answer 1, 2 or 5, or returns anything in 3 or 4, that is a real finding. **With no subagent tool**, do the pass yourself against the HTML alone, with the paper and your notes closed — weaker, but not optional.

Fix both sets of findings in one editing pass on `content.html`, rebuild, re-run the audit once to confirm. If the same FAIL survives a second fix, read `references/audit.md` before working around it — four findings have a legitimate hatch and five deliberately have none. A `WARN` you disagree with: keep it, and say why in one line on handover.

Then deliver with this session's file tool (`present_files` on Claude.ai, `SendUserFile` in Claude Code; otherwise a clickable link to the HTML) and say in two sentences what the paper does and the single most interesting thing about it. Don't recap the report — they are about to read it.

---

## Edge cases

- **Not on arXiv** — try `openaccess.thecvf.com` (CVPR/ICCV), `openreview.net` (NeurIPS/ICLR). PDF-only: note in an `.unclear-banner` that equation reading may be shallower.
- **Paywalled** — tell the user, ask for a PDF or an open-access version.
- **Multiple papers genuinely match** — present 2–3 and ask. Don't guess.
- **No public code** — omit `#code`, record "no public code released" in `#provenance`. Don't speculate.
- **Outside CV/ML** — the skill still works; adjust section names (Results → "Theorems and proofs"). The vocabulary and intuition rules matter *more* outside your comfort zone, not less.
- **Theory-heavy paper** — the worked example becomes a worked *instance*: the smallest concrete case where the theorem bites.
- **Short paper / tech report** — scale prose to 600–900 words. Still two visuals, still a nutshell, still `#vocab`.
- **Paper has obvious flaws** — write it up straight; the flaws are Takeaways (b), tagged `data-who="ours"`.
- **You don't understand something** — say so in an `.unclear-banner` or `.unsure` span. Never paper over confusion with confident prose.

---

## What NOT to do

- Don't open in the paper's vocabulary. `#intuition` is the most-read section and the most often written wrong.
- Don't lead a method step with notation or pseudocode. The `.gist` line comes first, every time.
- Don't write a section-by-section recap ("Section 3 discusses…"), and don't inherit the paper's ordering by default — it was built for reviewers, not learners.
- Don't put the definitions in front of the reader. The shelf goes after `#takeaways`; the body carries glosses.
- Don't let background sprawl. If it isn't needed to follow the next paragraph, it is shelf material.
- Don't let a term reach the body without a `#vocab` entry behind it.
- Don't substitute a vague word for a precise one in the name of accessibility. Define the precise one instead.
- Don't ship a number without a chip, or a chip that says "the paper."
- Don't fill Limits with only what the authors admitted. At least one has to be yours.
- Don't end on a summary. `#takeaways` is the part only you can write.
- Don't invent a connection to the user's projects. No connection found is a fine outcome.
- Don't retype the stylesheet or the HTML shell — `build_report.py` owns both.
- Don't ingest the whole paper when three aimed extractions would do.
- Don't copy figures or long quotes — paraphrase, and describe figures rather than reproducing them.
- Don't skip either audit in Step 6.
