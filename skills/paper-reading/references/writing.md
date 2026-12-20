# Writing the report (read at Step 5, before writing)

The auditor enforces the structure (sections, beats, gists, chips, ledgers, tags, flourish words, length). This file is about what it cannot check: whether the report teaches.

## Meaning before machinery

The opening is the most-read section and the most often written wrong. The failure it prevents:

> **Bad** — accurate, teaches nothing: "We introduce PAF-Net, which replaces dense correspondence volumes with a sparse anchor-propagation field, yielding consistent gains on the standard benchmarks."
>
> **Good:** "To tell how a camera moved between two photos, existing methods compare every pixel in one image against every pixel in the other, then pick the best matches. That comparison is the expensive part — cost grows with the square of image size, so high-resolution images became impractical. This paper's observation is that most of those comparisons are wasted: a few hundred well-chosen points are enough to pin down the motion, and the rest of the image can inherit the answer from its nearest chosen point."

- **Nutshell**: write it last. One sentence names the broken thing, one the fix — something a reader could repeat to a colleague an hour later having read nothing else.
- **The four beats**: *What went wrong* gives the concrete failure and its cost ("what took how long, or broke on what input"), not "was inefficient". *What a fix would need* sketches the solution space so the paper's choice reads as a choice.
- **No `#vocab` term in `#intuition`.** If you can't state the idea without the authors' coined term, you don't understand it yet. The method's name as a bare label is the one exception (`data-ok-in-intuition` on its `<dt>`).
- **Analogy**: reach for one — for an outsider it is often what makes the paper click — then say where it breaks, which is what stops it misleading. If none is honest, say so.
- **Gist lines**: a reader lost at step 2 is lost for the rest, and it is the formal statement that loses them. Plain sentence first, notation after.
- Test by deletion: if the reader read only `#intuition`, could they explain what problem this solves and roughly how?

## Order for the reader

The paper's order serves peer review. Payoff first; anything the reader might *look up* (definitions, background, prior-work briefs) goes on the shelf at the end, reached by link from an inline gloss. Background earns a place in the body only if the *next* paragraph needs it; `#intuition` past ~350 words means background has crept in. Order `#method` steps by dependency, which is often not the paper's order. Note any reordering in `#provenance`.

## Precise and defined

| | Example | Verdict |
|---|---|---|
| Undefined jargon | "...applies a sparse anchor-propagation field over the cost volume." | Reader learns nothing |
| Vague simplification | "...uses a clever trick to speed up matching." | Learns nothing, and now it's imprecise too |
| **Precise and defined** | "...builds a **cost volume** — a 3-D table holding, for every pixel and every candidate shift, how well that pixel matches under that shift — and fills most of it by copying from nearby entries." | **Correct** |

Plain words introduce a precise term; they never replace it. "Approximately" is not an improvement on "to within 2%". When unsure whether a term needs a `#vocab` entry, include it. Unpack notation in words — what each symbol ranges over and means physically; when the equation *is* the contribution, show it and narrate every term.

## Visuals and the worked example

Two visuals doing different jobs: the **problem picture** in `#intuition` (before/after, what goes wrong, the geometric situation — the most-skipped one, and the one most likely to make the paper click), and the **method picture**. A third only if it replaces prose that would run long. Adapt a pattern from `svg-patterns.md` — retitle, adjust widths, stop; hand-tuning coordinates costs time and buys the reader nothing. Base visuals on the paper's own figures; anything you're unsure of gets a dashed border, a `?`, and a word in the caption. Describe the paper's figures; don't copy them or long quotes.

Trace one concrete input through the method with real shapes and real (or labelled-illustrative) numbers: "one 512×384 image enters; the encoder produces a 64×48 grid; 300 anchors are selected; each solves a 6-parameter fit; the remaining 2,772 cells copy from their nearest anchor." For a theory paper, the worked example is the smallest concrete instance where the theorem bites.

## Prior work

When the paper says "we use [X] features" or "following [Y]" without re-explaining, write 2–3 sentences on the part being used — at most two briefs, on the shelf. Write from what you know; fetch only when you'd otherwise be guessing.

## Takeaways: judgment, not summary

- **Where this transfers**: name *what* is reusable — usually the mechanism, not the application ("anywhere you fill a dense grid whose neighbours are highly correlated, the same two-stage split applies"). Then connect it to the user's work from `notes/relevance.md`, concretely, or not at all.
- **Limits**: the paper's own list took no reading to find; the one *you* find is why they came to you. Look for an assumption that only holds for their data, a cost hidden in preprocessing, a baseline that isn't apples-to-apples, a hyperparameter tuned per dataset and never ablated, a result reported only where it is strongest. Unsure is not a reason to omit one: mark it `.unsure` and say what would settle it. If the paper has obvious flaws, write the body straight and put the flaws here.
- **Still open**: 2–4 genuine questions about the work or your reading of it — "I could not determine whether anchor selection is differentiable; the paper does not say and the code was not released."

## Outside ML

The rules matter more outside familiar ground. Rename sections to fit the field (Results → "Theorems and proofs"; Method → "Study design"), keep the ids.
