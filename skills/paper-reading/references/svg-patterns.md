# Visuals: pick a form, then copy a pattern (read at Step 5)

Pick from this toolkit (patterns for the first five are below):

| Visual | Use when |
|---|---|
| **Pipeline / architecture flow** | Default for the method. 4–8 named stages, left-to-right or top-to-bottom, the contribution node visually marked. |
| **Before / after contrast** | The paper replaces an existing pipeline. Two stacked rows, same scale, difference highlighted. Strongest choice for the problem picture. |
| **Shape-flow** | Anything a reader might implement. Same as the pipeline, but every arrow annotated with tensor shapes (`[B, 3, H, W]` → `[B, 256, H/8, W/8]`). Makes the method concrete in a way prose cannot. |
| **Loss decomposition** | The contribution is in the objective. One bar or box per term, each labeled with what it pulls the model toward. |
| **Results chart** | A trend or ablation carries the argument. Bar or line, real numbers only, values printed on the marks. |
| **Geometric sketch** | 3-D / vision / graphics papers. Draw the actual spatial situation — the rays, the splats, the tiles, the frustum. |
| **Timeline** | The paper is one step in a visible lineage. Prior work → this work, with the one-line delta at each step. |
| **Annotated pseudocode** | The method is an algorithm with a subtle step. Code block with margin notes on the two or three lines that matter. |


## Inline SVG patterns

Copy one into the report, retitle the nodes, delete the rest. They use `var(--…)` so they track the scaffold's light/dark tokens. Keep labels 2–4 words, mark the contribution node `class="hi"`, and mark anything you are unsure of with `stroke-dasharray="4 3"` plus a `?` in the label.

```html
PATTERN A — PIPELINE / ARCHITECTURE FLOW  (default method diagram)

<svg viewBox="0 0 720 150" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Method pipeline">
  <defs>
    <marker id="ar" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">
      <polygon points="0 0, 9 3.5, 0 7" fill="var(--box-ln)"/>
    </marker>
    <style>
      .bx{fill:var(--box);stroke:var(--box-ln);stroke-width:1.5;rx:8}
      .hi{fill:var(--hi);stroke:var(--hi-ln);stroke-width:2.5}
      .lb{fill:var(--fg);font:13px sans-serif;text-anchor:middle}
      .sm{fill:var(--muted);font:10.5px var(--mono);text-anchor:middle}
      .ln{stroke:var(--box-ln);stroke-width:1.5;marker-end:url(#ar)}
    </style>
  </defs>
  <rect class="bx" x="10"  y="48" width="120" height="48"/>
  <text class="lb" x="70"  y="77">Input images</text>
  <line class="ln" x1="134" y1="72" x2="172" y2="72"/>
  <text class="sm" x="153" y="63">[B,3,H,W]</text>

  <rect class="bx" x="176" y="48" width="120" height="48"/>
  <text class="lb" x="236" y="77">Encoder</text>
  <line class="ln" x1="300" y1="72" x2="338" y2="72"/>

  <rect class="bx hi" x="342" y="40" width="140" height="64"/>
  <text class="lb" x="412" y="66">Anchor select</text>
  <text class="sm" x="412" y="84">contribution</text>
  <line class="ln" x1="486" y1="72" x2="524" y2="72"/>

  <rect class="bx" x="528" y="48" width="120" height="48"/>
  <text class="lb" x="588" y="77">Propagate</text>
</svg>

----------------------------------------------------------------
PATTERN B — BEFORE / AFTER CONTRAST  (best choice for the problem picture)

<svg viewBox="0 0 720 200" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Before and after">
  <defs><style>
    .bx{fill:var(--box);stroke:var(--box-ln);stroke-width:1.5;rx:7}
    .hi{fill:var(--hi);stroke:var(--hi-ln);stroke-width:2.5;rx:7}
    .lb{fill:var(--fg);font:12.5px sans-serif;text-anchor:middle}
    .ttl{fill:var(--muted);font:600 11px sans-serif;letter-spacing:.8px}
    .cost{fill:var(--muted);font:11px var(--mono);text-anchor:end}
  </style></defs>

  <text class="ttl" x="10" y="28">BEFORE — every pair compared</text>
  <rect class="bx" x="10" y="40" width="96" height="42"/><text class="lb" x="58" y="66">Pixels A</text>
  <rect class="bx" x="140" y="40" width="200" height="42"/><text class="lb" x="240" y="66">All-pairs match</text>
  <rect class="bx" x="374" y="40" width="96" height="42"/><text class="lb" x="422" y="66">Result</text>
  <text class="cost" x="710" y="66">O(N²) · ~90 s</text>

  <text class="ttl" x="10" y="130">AFTER — solve a few, copy the rest</text>
  <rect class="bx" x="10" y="142" width="96" height="42"/><text class="lb" x="58" y="168">Pixels A</text>
  <rect class="hi" x="140" y="142" width="96" height="42"/><text class="lb" x="188" y="168">300 anchors</text>
  <rect class="bx" x="252" y="142" width="88" height="42"/><text class="lb" x="296" y="168">Propagate</text>
  <rect class="bx" x="374" y="142" width="96" height="42"/><text class="lb" x="422" y="168">Result</text>
  <text class="cost" x="710" y="168">O(N) · ~3 s</text>
</svg>

----------------------------------------------------------------
PATTERN C — SHAPE FLOW
Pattern A, but every <line> gets a <text class="sm"> above it carrying the
tensor shape at that point. Use whenever the reader might implement this.

----------------------------------------------------------------
PATTERN D — LOSS DECOMPOSITION
One <rect> per loss term, widths proportional to the weight if the paper
gives weights (source-chip the weights in the caption, not in the SVG).
Under each, a <text class="sm"> saying what that term pulls the model toward.

----------------------------------------------------------------
PATTERN E — RESULTS BAR CHART  (real numbers only — never invented)

<svg viewBox="0 0 560 200" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Results">
  <defs><style>
    .bar{fill:var(--box)} .barhi{fill:var(--hi-ln)}
    .vl{fill:var(--fg);font:600 12px sans-serif;text-anchor:middle}
    .xl{fill:var(--muted);font:11px sans-serif;text-anchor:middle}
    .ax{stroke:var(--rule);stroke-width:1}
  </style></defs>
  <line class="ax" x1="40" y1="160" x2="540" y2="160"/>
  <rect class="bar"   x="70"  y="90"  width="70" height="70"/><text class="vl" x="105" y="82">41.2</text><text class="xl" x="105" y="178">Baseline A</text>
  <rect class="bar"   x="190" y="74"  width="70" height="86"/><text class="vl" x="225" y="66">44.1</text><text class="xl" x="225" y="178">Baseline B</text>
  <rect class="barhi" x="310" y="56"  width="70" height="104"/><text class="vl" x="345" y="48">47.3</text><text class="xl" x="345" y="178">This paper</text>
</svg>
Caption must carry the source chip for every bar, e.g.
"PSNR on Mip-NeRF 360 outdoor; all three rows from Table 2."
```

---

