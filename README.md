# paper-reading

A Claude Code skill that turns a research paper into a teaching-grade deep reading — not a surface summary, but the kind of notes you'd return to in six months and re-learn the paper from, without re-reading the original.

## What you get

Hand the skill a paper (link, arXiv ID, DOI, title, or PDF) and you get back **one self-contained HTML file** — inline CSS and inline SVG, no external assets — with:

- **A two-sentence nutshell** — zero jargon: the broken thing and the fix, in words you could repeat to a colleague.
- **Intuition in four beats** — background → what went wrong → what a fix would need → what they did and why it works. No term the authors coined may appear here.
- **Two hand-built visuals** — a picture of the problem and a picture of the method, plus a worked example traced through with real shapes and numbers.
- **A method walkthrough** where every step opens with a plain-words gist before the precise version.
- **Every number with a source chip** (`Tbl 2`, `§4.3`) and every unverified claim visibly flagged.
- **Judgment, not recap** — where the mechanism transfers, at least three limits (at least one the paper doesn't admit), and what is still open.
- **Definitions on a shelf at the end**, linked from inline glosses, so the body reads without a wall of vocabulary up front.

Target: 900–1,500 words of explanatory prose.

## Why it's different

Most paper-summary tools give you a recap. This one is a *teaching document* written for a competent engineer outside the subfield, ordered for a learner rather than for peer review: payoff first, background only where the next paragraph needs it.

Two checks run before delivery, both through one command (`scripts/finish_report.py`, exit 2 on any failure):

1. **A machine audit** (`scripts/audit_report.py`) — required sections in reader order, jargon leaking into the intuition, numbers missing from the claims ledger, vague source chips, flourish words, word count.
2. **A cold-reader audit** — a subagent that sees only the HTML (never the paper) must be able to say what problem it solves, describe the method in three sentences, and find no unexplained term or uncheckable number. Its verdict is saved as `notes/cold_reader.json`; `finish_report.py --final` refuses to pass until every finding has a resolution, and checks that findings marked fixed really are.

The HTML shell and stylesheet are owned by `scripts/build_report.py`, so a run writes only the content.

**Optional for Claude Code:** `extras/claude-code/` has a Stop hook that keeps a session from ending while a run in the working directory has not passed `--final`, plus `permissions.deny` rules that keep the bundled scripts and stylesheet out of context. Neither is installed by default; Claude.ai has no hooks, so there the script is the check.

## Install

```bash
# Project-scoped (recommended): drop the skill into your repo
mkdir -p .claude/skills
git clone https://github.com/shuaiqi361/paper-reading .claude/skills/_paper-reading-source
ln -s _paper-reading-source/skills/paper-reading .claude/skills/paper-reading

# Or user-scoped (any project): install into your home directory
mkdir -p ~/.claude/skills
git clone https://github.com/shuaiqi361/paper-reading ~/.claude/skills/_paper-reading-source
ln -s _paper-reading-source/skills/paper-reading ~/.claude/skills/paper-reading
```

Then in Claude Code:

```
/paper-reading https://arxiv.org/abs/1706.03762
```

The skill will resolve the paper, ask one confirmation if needed, then produce `./attention_is_all_you_need.html` (or similar short name) in your working directory. On Claude.ai it writes to `/mnt/user-data/outputs/` instead.

## Quick start — try it on a paper you know

```
/paper-reading attention is all you need
```

Or pass a link / arXiv ID / DOI directly. The skill triggers on any of: `/paper-reading` followed by a link or title, "read this paper deeply", "walk me through this paper", "study this paper with me", "help me understand this paper from scratch", "teach me this paper".

For papers outside ML/CS — theory, biology, economics, physics — the skill adapts section names (`Results` → `Theorems and proofs` for theory) and the worked example becomes the smallest concrete instance where the theorem bites.

## Customize

The skill ships with sensible defaults but you can layer project-specific rules on top via your project's `CLAUDE.md`. Common overrides:

- **Output path / filename pattern** — e.g. write to `./papers/<short-name>/reading.html` instead of a single file in cwd.
- **Length budget** — tighten or loosen the 900–1,500 word target.
- **Discipline tone** — pin the skill to a specific field if you only read papers in one.

The skill itself stays generic; your `CLAUDE.md` carries the personal layer. If you don't want any of this, the defaults work fine.

## Repo layout

```
paper-reading/
├── README.md
├── LICENSE                     # MIT
├── CHANGELOG.md
├── VERSION                     # 2.1.0
├── skills/
│   └── paper-reading/
│       ├── SKILL.md            # the entry point: principles + workflow
│       ├── assets/report.css   # the report stylesheet (inlined by the builder)
│       ├── references/
│       │   ├── sources.md         # local files, resolving, extraction prompts, fetch fallbacks
│       │   ├── writing.md         # how each part of the report teaches, with examples
│       │   ├── report-scaffold.md # section order, HTML for the checked pieces, chip format
│       │   ├── svg-patterns.md    # visual-form picker + inline SVG patterns
│       │   ├── cold-reader.md     # cold-reader prompt + verdict format
│       │   └── audit.md           # auditor escape hatches
│       └── scripts/
│           ├── finish_report.py   # one command: build + audit + ledgers + cold-reader verdict
│           ├── build_report.py    # wraps content in the HTML shell
│           └── audit_report.py    # the validator
├── extras/claude-code/         # optional Stop hook + deny rules (not part of the skill)
├── tests/                      # fixture run + end-to-end tests: python3 tests/test_pipeline.py
└── examples/
    └── v1/                     # a reading produced by v1.x (Markdown format)
```

## Who this is for

Anyone who needs to *understand* a paper, not just sketch what it's about: PhD students, research engineers, ML/AI practitioners, anyone studying for a research-heavy interview, anyone keeping a personal paper archive they'll actually return to.

If you want a one-paragraph abstract, this skill is overkill — just paste the abstract.

## License

MIT. See [LICENSE](LICENSE).
