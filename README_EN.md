# aggressive-de-ai-rewriting

[中文](./README.md) | **English**

A standalone agent skill for deep de-AI rewriting of **Chinese academic and formal prose** (thesis drafts, literature reviews, technical reports, course reflections, and internship summaries).

> **Language Scope Note**: The repository documentation is bilingual, while the skill itself (`SKILL.md`) is engineered specifically for **Chinese formal prose**. Its core execution rules remain in Chinese to preserve precise linguistic, prosodic, and register control.

Instead of dumbing text down with colloquialisms, blind synonym-swapping, or fabricated filler, this skill targets Chinese formal prose rhythm, natural disyllabic cadence, and strict hard-fact fidelity—stripping formulaic AI writing patterns without introducing new mechanical fingerprints.

---

## Positioning & Core Differences

Many "humanize / de-AI" prompts break statistical detectors by injecting casual tone, awkward synonyms, or empty background padding—ruining the precision of academic writing. This skill takes the opposite approach:

- **Zero Hard-Fact Loss**: Every number, device model, national/industry standard ID (e.g., `GB/T`, `FZ/T`, `ISO`, `ASTM`), equation, hedge/qualifier (e.g., `约`, `部分`, `初步`), and open-ended question is locked internally before rewriting and verified afterward. Generalizing parameters, turning parallel statements into causation, or inflating descriptive prose into strong normative claims is strictly forbidden.
- **Natural Disyllabic Rhythm (双音节化)**: Generated Chinese prose often slips into clipped monosyllabic verbs/adjectives or telegraphic fragments (`太短`, `紧`, `换`, `变差`) that disrupt formal cadence. The skill expands them naturally into standard disyllabic formal equivalents while forbidding awkward coined compounds or edits to domain terms and standard abbreviations.
- **Breaks Three-Point Templates & Uniform Sentence Length**: Eliminates `首先/其次/最后`, `一是/二是/三是`, and three-item semicolon lists, restructuring content along existing logical dimensions into varied compound sentences while reserving shorter sentences for concrete facts, clear pivots, or open questions.
- **Prevents New Fingerprints**: Avoids batch-adding bureaucratic frames (`予以`, `开展`, `实施`), strips stock AI clichés (`赋能`, `抓手`, `值得注意的是`), caps identical explicit conjunctions at 2 per paragraph, and limits em-dashes to at most 1 per 1,000 characters.
- **Plain-Text-First Gate & Document Safety**: All drafting and iterative revision rounds default to **pure plain text in chat** (even when the source came from a `.docx`). Word (`.docx`) creation or write-back is unlocked **only after the user confirms the final text and requests delivery, or explicitly commands updating Word**. Once authorized, XML safety checks protect captions, signatures, dates, headers/footers, embedded equations, and image-anchor paragraphs (`w:drawing`, `w:pict`, `m:oMath`, etc.).

---

## Recommended Model & Reasoning Effort

This workflow is **highly reasoning-sensitive**: in a single pass, the model must track dozens of hard facts, maintain sentence-length variance, monitor conjunction repetition, respect punctuation caps, preserve disyllabic rhythm, and suppress process chatter.

- **Top Practical Recommendation**: In the author's real-world testing, **Gemini 4 Neon** (with extended thinking / high reasoning effort) delivers the strongest results, consistently honoring negative constraints such as avoiding newly added bureaucratic phrasing, preserving claim strength, and genuinely breaking three-point structures instead of merely deleting numbering.
- **General Guidance**: On other platforms, choose a strong flagship reasoning model with extended thinking enabled.
- **Caution**: Lightweight, fast, or non-thinking models frequently miss constraint checks, drop qualifiers, flatten paragraphs into monotonous long sentences, or leave new template artifacts. They are not recommended for important academic manuscripts.

---

## Repository Structure

```text
aggressive-de-ai-rewriting/
├── SKILL.md                  # Core skill rules (only required file; standalone)
├── README.md                 # Chinese documentation
├── README_EN.md              # English documentation
├── CHANGELOG.md              # Bilingual release changelog
├── LICENSE                   # MITNC-1.0 License
├── examples/
│   └── before_after.md       # 2 mechanism-illustration pairs (do NOT copy skeletons)
└── scripts/
    └── verify_fidelity.py    # Zero-dependency Python 3 checker & .docx inspector
```

---

## Quick Start & Installation

This skill is completely **standalone** (no dependency on other skill packs). Drop `SKILL.md` into your agent's skill directory:

- **Claude Code**: `~/.claude/skills/aggressive-de-ai-rewriting/SKILL.md` (or project-level `.claude/skills/aggressive-de-ai-rewriting/SKILL.md`)
- **Cursor**: Place `SKILL.md` in `.cursor/skills/aggressive-de-ai-rewriting/` or reference it directly as a project rule file.
- **Gemini / Codex / Other SKILL.md-compatible agents**: Upload or copy `SKILL.md` into your user- or project-level `skills/aggressive-de-ai-rewriting/` folder.

---

## Usage Examples

### 1. Default Mode (Pure Rewritten Text)

Prompt the agent in Chinese (matching the target text language):

> 请按 `aggressive-de-ai-rewriting` 规范对以下实验方法段落执行深度去AI味改写：
> ...(paste original Chinese paragraph)

By default, the skill outputs **only the rewritten Chinese prose**—zero checklists, edit commentary, notes, or greetings.

### 2. Optional Review Mode (`审校模式`)

Explicitly opt in by including `审校模式` or `附带对比`:

> 请按 `aggressive-de-ai-rewriting` 规范改写以下段落，开启**审校模式**（附带对比）：
> ...(paste original Chinese paragraph)

The agent appends a concise hard-fact diff summary right after the clean rewritten text (covering numbers/models/standards, qualifiers, length drift, and punctuation/conjunction flags).

### 3. Local `.docx` Inspection & Fidelity Verification (Optional)

`scripts/verify_fidelity.py` is a zero-third-party-dependency Python 3 safety-net script (no gimmicky 0–100 "AI score" meter—only deterministic checks):

```bash
# Compare hard facts, length drift, punctuation, conjunction repeats, and 3-point markers
python3 scripts/verify_fidelity.py original.txt rewritten.txt

# Inspect protected paragraphs (images, drawings, equations, likely captions) in a .docx
python3 scripts/verify_fidelity.py --inspect-docx draft.docx
```

---

## Scope Boundaries & Academic Integrity Disclaimer

- **In Scope**: Chinese academic paper drafts, literature reviews, technical survey reports, course reflections, and internship summaries.
- **Out of Scope**: Light copyediting, basic typo fixes, fiction, lyric essays, casual blogs, or marketing copy.
- **Disclaimer**: This skill is designed to reduce formulaic AI writing traits, improve formal Chinese readability, and help preserve factual fidelity. **It does not guarantee specific score reductions on any AIGC detector platform.** Users remain fully responsible for academic integrity, factual accuracy, and complying with their institution's AI-use disclosure policies.

---

## License

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

Licensed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE) (SPDX: `LicenseRef-MITNC-1.0`): MIT-style permissive terms for everyone except Anthropic, PBC and its affiliates and other Excluded Parties, who receive no rights. See [LICENSE](LICENSE).

Copyright (c) 2026 Kevinjiangnan
