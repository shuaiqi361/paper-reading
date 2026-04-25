# paper-reading

A Claude Code skill that turns a research paper into a teaching-grade deep reading — not a surface summary, but the kind of notes you'd return to in six months and re-learn the paper from, without re-reading the original.

## What you get

Hand the skill a paper (link, arXiv ID, or title) and you get back a single Markdown file with:

- **TL;DR + contributions** — what the paper does in plain language; named baselines, datasets, and the actual headline numbers (`+4.2 mIoU on ADE20K`, not "improves performance").
- **What matters, what doesn't** — a 30-second Pareto callout telling you which parts to read carefully, which to skim, and which are deprecated by later work.
- **Prerequisites taught from first principles** — connected prose, not a list of definitions. Skips what you already know; teaches what's load-bearing.
- **Method walkthrough that *teaches*** — opens with a jargon-free big-picture paragraph, then builds the idea up step by step ("we want X, but Y, so Z"), introducing equations with symbols decoded in words.
- **Prior-work briefs inlined where they're needed** — when the paper says "we use DINOv2 features" and doesn't elaborate, you get the 4-sentence brief on what DINOv2 is and why this paper leans on it. This is the skill's main differentiator.
- **Code highlights** — when the repo is accessible, what's actually in it; flagged paper↔code mismatches; explicit "Reviewed / Inferred / User-provided" access tier.
- **Open questions and limitations** — what the paper doesn't answer.

Target length: 2500–4000 words; ~15–20 minutes of reading.

## Why it's different

Most paper-summary tools give you a recap. This one is a *teaching document*. Two principles drive the design:

1. **Feynman Technique** — if you can't explain the idea simply, you don't understand it yet. The output reads like notes from a thoughtful senior PhD student who took the time to look up the things the paper assumed you already knew.
2. **Pareto Principle** — 20% of the paper carries 80% of the value. The output spends most of its words there and explicitly tells you what the other 80% is.

Under the hood, every reading is produced by a three-agent workflow: Producer A (Math & Method) and Producer B (Context & Code) work in parallel from non-overlapping lanes, then a QC agent re-verifies everything against the source paper and merges the two chunks into the final artifact. Anchoring is avoided; equations are double-checked; code-tier labels are honest.

## Install

```bash
# Project-scoped (recommended): drop the skill into your repo
mkdir -p .claude/skills
git clone https://github.com/YOUR_FORK/claude-skill-paper-reading .claude/skills/_paper-reading-source
ln -s _paper-reading-source/skills/paper-reading .claude/skills/paper-reading

# Or user-scoped (any project): install into your home directory
mkdir -p ~/.claude/skills
git clone https://github.com/YOUR_FORK/claude-skill-paper-reading ~/.claude/skills/_paper-reading-source
ln -s _paper-reading-source/skills/paper-reading ~/.claude/skills/paper-reading
```

Then in Claude Code:

```
/paper-reading https://arxiv.org/abs/1706.03762
```

The skill will resolve the paper, ask one confirmation if needed, then produce `./attention-is-all-you-need-reading.md` (or similar slug) in your working directory.

## Quick start — try it on a paper you know

```
/paper-reading attention is all you need
```

Or pass a link / arXiv ID / DOI directly. The skill triggers on any of: `/paper-reading <input>`, "read this paper deeply", "walk me through this paper", "study this paper with me", "help me understand this paper from scratch", "teach me this paper".

For papers outside ML/CS — theory, biology, economics, physics — the skill adapts tone (`Experiments and results` → `Theorems and proofs` for theory; `Code highlights` → `Data + code highlights` for empirical sciences). See `skills/paper-reading/references/edge-cases.md`.

## Customize

The skill ships with sensible defaults but you can layer project-specific rules on top via your project's `CLAUDE.md`. Common overrides:

- **Output path / filename pattern** — e.g. write to `./papers/<short-name>/reading.md` instead of a single file in cwd; create sibling `notes.md` and `questions.md` for personal annotation.
- **Frontmatter** — add YAML frontmatter (e.g. tags, last-reviewed date) for note-taking apps that consume it.
- **Length budget** — tighten or loosen the 2500–4000 word target.
- **Discipline tone** — pin the skill to a specific field if you only read papers in one.

The skill itself stays generic; your `CLAUDE.md` carries the personal layer. If you don't want any of this, the defaults work fine.

## Repo layout

```
claude-skill-paper-reading/
├── README.md
├── LICENSE                     # MIT
├── CHANGELOG.md
├── VERSION                     # 1.0.0
├── skills/
│   └── paper-reading/
│       ├── SKILL.md            # the entry point
│       └── references/
│           ├── orchestration.md   # Producer A / Producer B / QC prompts
│           ├── output-template.md # full output skeleton + writing style
│           ├── math-rendering.md  # cross-renderer math delimiter rules
│           └── edge-cases.md      # paywalled, off-arXiv, no-code, etc.
└── examples/                   # worked examples on public papers
```

## Who this is for

Anyone who needs to *understand* a paper, not just sketch what it's about: PhD students, research engineers, ML/AI practitioners, anyone studying for a research-heavy interview, anyone keeping a personal paper archive they'll actually return to.

If you want a one-paragraph abstract, this skill is overkill — just paste the abstract.

## License

MIT. See [LICENSE](LICENSE).
