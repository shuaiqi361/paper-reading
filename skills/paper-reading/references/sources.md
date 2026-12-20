# Getting the paper in (Steps 0–3)

## Local files first

Before any web fetch, look for what the user already gave you: on Claude.ai, `/mnt/user-data/uploads/`; elsewhere, paths and attachments in the message and the working directory.

- **A PDF** replaces the web copy. Skip arXiv; map the three extraction jobs below onto page ranges (method pages in full, the results tables for numbers).
- **An archive or local repo** → unpack to a scratch folder, read the README and the file implementing the core method. Code tier becomes *Reviewed*.
- **Loose source files** → treat as fetched from the repo.

Say what you found in one line and continue.

## Resolving and normalizing

- Link or ID: check it resolves. Title only: one search, then confirm with the user — *"I found: [title], [authors], [venue year], [link]. Is this the one?"* Present a list only if two or three are genuinely plausible.
- arXiv: `html/{id}` to read, `abs/{id}` for metadata, `e-print/{id}` for LaTeX, `pdf/{id}` last.
- Not on arXiv: the venue's open-access proceedings (e.g. `openaccess.thecvf.com`, `openreview.net`, ACL Anthology, PMLR), PubMed Central, SSRN / RePEc, bioRxiv / medRxiv, the authors' pages. PDF-only reading → an `.unclear-banner` saying equation reading may be shallower.

## The three aimed extractions

Where the fetch tool takes a prompt (Claude Code `WebFetch`, and similar), fetch the same URL three times in one turn, one job each — the page is cached, so only the first call pays for it:

1. *"Return verbatim the abstract, the introduction's problem statement and contribution list, and the conclusion. Then the caption of Figure 1. Then list every acronym and author-coined term with where it is introduced."*
2. *"Return verbatim the full method section(s), including every equation, every algorithm block and every numbered step. Do not summarize, do not omit steps. Then list any term introduced here that the earlier sections did not define."*
3. *"List every quantitative result: the number, its metric, its dataset or setting, what it is compared against, and the exact table or section it came from. Include training and inference cost figures. Do not round, do not omit rows."*

Where the fetch returns the whole page instead, the page is in context once: do the same three jobs as three passes over it, writing each ledger before the next pass.

Call 3's output **is** `notes/claims.md`, one line per number:

```
47.3 | PSNR | Mip-NeRF 360 outdoor | vs 44.1 for 3DGS | Table 2, row 4 | arxiv.org/html/2405.12345#S4.T2
3.2x | training speedup | same hardware (1x A100) | vs baseline | §5.1 para 2 | same
```

Calls 1 and 2 give `notes/terms.md`: one term per line — every acronym, every coined word, every standard-in-this-subfield term an outsider would not know.

Return to the raw page only for a specific thing an extraction left ambiguous.

## When it goes wrong

- **Truncation is the usual failure, not fetch errors.** Long HTML pages get cut off and the results tables sit near the end, so call 3 often says the page ended early. Believe it; don't fill the gap from memory. Try `ar5iv.labs.arxiv.org/html/{id}` (renders differently, usually carries the full tables), then the PDF, then ask for an upload. A number that never arrives never enters `claims.md`; write around it.
- **Ambiguity** (unlabeled column groups, a symbol used two ways): resolve against the caption, else mark the claim `.unsure` and say what would settle it. A number you can't attach to a setting is not reportable.
- **Rate limits** (arXiv is aggressive): do other work and come back in a few minutes; try sibling URLs (`html/{id}v2`, the abstract page); then ask — *"I'm hitting arXiv rate limits. If you can attach the PDF I'll use that directly — otherwise I'll reconstruct from search snippets and flag it."* Snippet-sourced sections get an `.unclear-banner`, and `#provenance` says so.
- **Paywalled**: tell the user; ask for a PDF or an open-access version.

## The user's own context (Step 2)

Search with **mechanism** keywords from the method (the data structure, the hardware target, the estimator — not the paper's title): `conversation_search` on Claude.ai; the workspace, local notes and memory elsewhere. One or two calls. Write what you found, or that you found nothing, to `notes/relevance.md`. It feeds Takeaways (a); a fabricated connection is worse than none.
