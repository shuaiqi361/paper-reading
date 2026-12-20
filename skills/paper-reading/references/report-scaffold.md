# Report scaffold (read at Step 5, before writing)

You write **one content file**, `notes/content.html` — a `<header>` and the `<section>`s,
nothing else. `scripts/finish_report.py` supplies the doctype, head, stylesheet and `<main>`,
and refuses a fragment that contains any of them.

---

## Section order

Payoff first, reference material last. The reader should be able to go top to bottom once
and come out understanding the paper; everything they *might* want to look up sits on a
shelf at the end, one click from the place that needed it.

```
header         Title · authors · venue · org · links (paper / code / project page)
#intuition     "The problem, in plain terms" — nutshell, four named beats, analogy, then
               the problem picture. No term that appears in #vocab may appear here. Keep
               it short: four beats, not four essays. Background that runs long goes on
               the shelf, not in front of the reader.
#tldr          "In the paper's own words" — 2-3 sentences, compared-against, datasets,
               headline result with source chips.
#what-matters  "What matters, what doesn't" — 3-5 bullets, a 30-second read:
               🎯 core idea · 🔧 useful in practice · 📎 skim · ⚠️ superseded
#diagram       "How it works, at a glance" — the method visual + a caption that stands alone
#method        "The method" — one <h3> per step, each opening with a <p class="gist">.
               Order the steps by what the reader needs next, NOT by the paper's section
               order. Motivate each as "we want X, but Y, so Z". Worked example lives here.
#results       "Results" — brief table or chart, Source column mandatory. Note any
               genuinely informative ablation or failure case.
#code          "Code" — only if a repo exists. Access-tier label first, then 2-4 sentences:
               entry point, key files, one non-obvious choice, any paper-vs-code mismatch.
#takeaways     "Takeaways" — three <h3> parts; see the snippet below for the required shape.
─────────── the shelf: reference material, read on demand ───────────
#vocab         "Vocabulary & background" — a <p class="prereq"> of what a reader needs
               going in, then the <dl>, then any prior-work briefs. Sits HERE, after the
               payoff, because a wall of definitions in front of the reader is the thing
               the section is meant to prevent.
#provenance    "Sources & provenance" — links, what you actually read, access tier, and
               one line if you reordered the paper's material.
```

Omit `#code` if there is no repo and record "no public code released" in `#provenance`.
Everything else is required.

**What makes the shelf safe: gloss on first use.** Because the definitions now come after
the body, every term's first appearance carries a one-clause gloss *and* a link down:

```html
the <a class="term-ref" href="#g-cost-volume">cost volume</a> (a table scoring every pixel
against every candidate shift) is built once per pair …
```

A reader who never clicks still follows the sentence; a reader who wants the full entry is
one jump away. A link with no gloss sends them away mid-paragraph, which is the failure the
old ordering was trying to avoid — solved here without blocking the road.

---

## The pieces that carry the report

Copy these four. The rest of the HTML is ordinary prose in `<section>` tags.

### `#intuition` — the section most likely to be read and most likely to be written wrong

```html
<section id="intuition" class="lead">
  <h2>The problem, in plain terms</h2>

  <div class="nutshell">
    <span class="lbl">The whole thing in two sentences</span>
    <p>Comparing every pixel of one photo against every pixel of another is what makes
       camera-motion estimation slow, and the cost grows with the square of image size.</p>
    <p>This paper solves for a few hundred well-chosen points and lets every other pixel
       copy the answer from its nearest solved point.</p>
  </div>

  <div class="beat">
    <h3>Background</h3>
    <p>What people were doing here and why anyone cared. Ordinary technical English.</p>
  </div>

  <div class="beat">
    <h3>What went wrong</h3>
    <p>The concrete failure, with its cost. Not "was inefficient" — what took how long, or
       broke on what input.</p>
  </div>

  <div class="beat">
    <h3>What a fix would need</h3>
    <p>The shape of the solution space, so the paper's choice reads as a choice among
       others rather than as the only move available.</p>
  </div>

  <div class="beat">
    <h3>What they did, and why it works</h3>
    <p>The idea in plain words, then the load-bearing reason in one sentence.</p>
  </div>

  <div class="analogy">
    <span class="lbl">By analogy</span>
    <p>The everyday situation this resembles.</p>
    <p class="breaks"><strong>Where it breaks down:</strong> the part of the analogy that
       does not carry over — without this the analogy misleads, so it is not optional.</p>
  </div>

  <figure>
    <!-- the problem picture; PATTERN B is usually right -->
    <figcaption>What it shows, and where it came from.</figcaption>
  </figure>
</section>
```

If no honest analogy exists, `<div class="analogy" data-no-analogy="why">` and say why in a
sentence. A forced analogy is worse than none — but reach for one first, because for a reader
outside the subfield it is often the thing that makes the paper click.

### A vocabulary entry

```html
<section id="vocab">
  <h2>Vocabulary &amp; background</h2>
  <p class="prereq">What you need to know going in: only the concepts the method rests on,
     two or three sentences. Prior-work briefs land here too.</p>
  <dl>
    <dt id="g-cost-volume">Cost volume</dt>
    <dd>A 3-D table holding, for every pixel and every candidate shift, a score for how well
        that pixel matches under that shift. Size is (height × width × candidate shifts).</dd>
    <dd class="plain">A giant lookup table of "how good would this guess be?", one entry per
        guess per pixel.</dd>
    <dd class="where">Paper: §3.1, first used in Eq. 2.</dd>

    <dt id="g-anchor-field">Anchor-propagation field <span class="coined">authors' term</span></dt>
    …
  </dl>
</section>
```

Every `<dt>` needs an `id`, and the first body use gets a link **and** a gloss, as above.

### Numbers and uncertainty

Every *measurement* in prose carries a chip naming a specific location — `Table 2`, `§4.3`,
`Fig 5 caption`, `repo: train.py:88`, never "the paper" — and its value must be in
`notes/claims.md`:

```html
<span class="num">47.3 dB<span class="src" title="Table 2, row 4">Tbl 2</span></span>
```

No chip needed for: numbers inside `<code>`/`<pre>`, a table with a `Source` column, and a
`.worked` block whose heading says its sizes are illustrative. Wrap an inferred or
unconfirmed claim in `<span class="unsure" title="why">…</span>`; banner a whole unverified
section with `<div class="unclear-banner">`. Flag uncertain claims rather than deleting them —
unless one would actively mislead, in which case omit it and invent nothing in its place.

`#provenance` names the paper and code links, which sections and tables you actually read,
the code access tier (*Reviewed* / *Inferred from paper* / *User-provided* / *Not accessed*),
and whether anything came from search snippets rather than the paper.

### A method step

```html
<h3>Step 2 — Selecting the anchors</h3>
<p class="gist">Pick a few hundred pixels that are worth solving properly, spread so that
   every unpicked pixel has a picked one nearby.</p>
<p>Concretely, the selection runs a farthest-point sample over the
   <a class="term-ref" href="#g-feature-grid">feature grid</a> until
   <span class="num">300<span class="src" title="§3.2, para 3">§3.2</span></span> points
   are chosen …</p>
```

Every step gets its `.gist` line first. The rule exists because a reader who is lost at step 2
is lost for the rest of the report, and the formal statement is what loses them — the plain
sentence gives them something to hold while they read it.

### `#takeaways` — the part only you can write

```html
<section id="takeaways" class="callout">
  <h2>Takeaways</h2>

  <h3>Where this transfers</h3>
  <p>What specifically is reusable — usually the mechanism, not the application — and then
     where it would land in the reader's own work, if notes/relevance.md found something real.</p>

  <h3>Limits</h3>
  <ul>
    <li><span class="who" data-who="paper">paper</span>Fails on textureless surfaces; their
        Fig. 8 shows the failure case.</li>
    <li><span class="who" data-who="ours">our read</span>The anchor budget is tuned per
        dataset and never varied in the ablations, so the <span class="num">3.2×<span
        class="src" title="§5.1">§5.1</span></span> speedup may not survive a scene with
        very different point density.</li>
  </ul>

  <h3>Still open</h3>
  <ul><li>…</li><li>…</li></ul>
</section>
```

At least three limits, at least one tagged `data-who="ours"`. That tag is the point of the
section: a limitation the paper itself admits took no reading to find, and the reader could
have got it from the abstract. The one you found is the reason they came to you.
