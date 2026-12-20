# Auditor findings: hatches and surprises (read only when a finding looks wrong)

Every hatch here is for a case where the auditor is wrong about *your* report. Using one to
silence a real problem is the failure this file exists to prevent.

Findings with a legitimate escape hatch — use them honestly:

| Finding | Hatch | When it's legitimate |
|---|---|---|
| `#intuition uses the vocabulary term "X"` | add `data-ok-in-intuition` to that `<dt>` | X is only the method's *name*, used as a label. Never for a concept. |
| `worked example's numbers are neither source-chipped nor labelled illustrative` | put "illustrative" in the block's heading | The sizes are a plausible instance you chose to make the method concrete, not figures from the paper. |
| `no .worked example block` | `<div class="worked" data-no-worked-example="reason">` | The method genuinely cannot be traced on a single input. State the reason; a human reads it. |
| `no <div class="analogy">` | `<div class="analogy" data-no-analogy="reason">` | No honest everyday parallel exists. Reach hard first — for a reader outside the subfield this is often what makes the paper click. A forced analogy is worse than none, but a *missing* one is usually laziness rather than impossibility. |
| number inside `<code>` / `<pre>` | already exempt | Shapes, paths, hyperparameters. A *result* belongs in prose with a chip. |

Findings with **no** hatch, because each is the thing a complaint was about:

- a term in `notes/terms.md` with no `#vocab` entry;
- a chipped number missing from `notes/claims.md`;
- fewer than two rendered visuals, or no visual before `#tldr`;
- a missing part of `#takeaways`, or no limit tagged `data-who="ours"`;
- `#vocab` placed before `#method` — the shelf goes at the end;
- fewer than four `.beat` blocks, a missing `.nutshell`, or a `#method` step with no `.gist`.

The last two are new and account for most first-run failures on a report written from memory
of the old scaffold. They are structural on purpose: each one is a place where an accurate
report can still fail to teach, and prose advice alone did not reliably prevent it.

Two checks surprise people, so know them in advance. An element whose *entire* content is an
ellipsis is treated as an unfilled placeholder (an ellipsis inside a sentence is fine). And
SVGs inside HTML comments do not count as visuals — the pattern file is reference, not content.

One warning is heuristic and will occasionally be wrong: *"first use carries a link but no
inline gloss."* It looks for a parenthetical or an em-dash clause shortly after the first link.
If your gloss is there in another shape, the warning is a false positive — keep it and say so.
