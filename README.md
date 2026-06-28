# Paper Deep Reading

A QoderWork Skill for deeply dissecting a single academic paper — from surface to core.

## What It Does

This skill transforms a single academic paper into a structured deep reading report. It's not a summary — it's designed to make you understand the paper as if you had spent a week studying it, in one session.

### Key Features

- **Three-pass reading**: X-Ray (skeleton) → Surgery (method & experiments) → Audit (critical evaluation)
- **Reader level adaptation**: Asks your expertise level (beginner / intermediate / expert) and adjusts terminology, language, and depth accordingly
- **Beginner mode**: Chinese-first output with term annotations, analogies, and plain-language explanations for every technical concept
- **Experiment audit**: Detailed analysis of training data, baselines, benchmarks, ablation studies, and experimental validity controls
- **Golden insights**: Surfaces 1-2 non-obvious findings that a casual reader would miss
- **PDF tool detection**: Automatically detects available PDF reading tools (pdftotext, Python libraries, or built-in Read tool) with graceful degradation
- **Coverage declaration**: Mandatory transparency about what was actually read vs. inferred

## Installation

### QoderWork (Recommended)

1. Open QoderWork
2. Go to Settings → Skills
3. Click "Install from GitHub"
4. Enter this repository URL: `https://github.com/YOUR_USERNAME/paper-deep-reading`

### Manual Installation

1. Download or clone this repository
2. Copy the `SKILL.md` file to `~/.qoderworkcn/skills/paper-deep-reading/SKILL.md`
3. Restart QoderWork

## Usage

Once installed, simply say:

- "深度解读这篇论文" + provide a PDF path or arXiv link
- "帮我读懂这篇 paper"
- "paper deep read" + provide the paper

The skill will:
1. Detect your PDF reading capability (Step 0)
2. Ask your reader level (Step 1)
3. Extract the paper text
4. Generate a structured deep reading report

### Reader Levels

| Level | Description | Output Style |
|-------|-------------|--------------|
| 小白 (Beginner) | Knows basic DL (CNN, RNN, Transformer) | Chinese-first, every term annotated with analogy |
| 有一定基础 (Intermediate) | Familiar with main direction | Professional but cross-domain terms explained |
| 大师 (Expert) | Very familiar with the field | Concise, no annotations |

## Report Structure

### Tier 1: Concise Report (default)
~500-800 words. Quick value extraction.

### Tier 2: Full Report (on request)
Complete deep reading with all 3 passes in full detail.

Both tiers include:
- One-sentence thesis
- Audited contribution list
- Experiment audit (training data, baselines, benchmarks, results, ablations)
- Claim survival test
- Golden insights
- Connection to your research (if context available)

## How It Differs from Other Skills

| Skill | Purpose |
|-------|---------|
| **paper-deep-reading** (this) | Vertical deep dive into ONE paper |
| academic-researcher | Multi-paper literature review |
| research-lit | Paper search and discovery |

## Version History

- **v1.3.0** — Added reader level detection (beginner/intermediate/expert), Chinese-first language mode, term annotation system, enhanced experiment audit (7 subsections)
- **v1.2.0** — Added Step 0 PDF tool detection, degradation strategy
- **v1.1.0** — Added golden insights, tiered output, research connection
- **v1.0.0** — Initial release with three-pass reading framework

## License

MIT

## Contributing

Issues and PRs welcome. This skill is part of the QoderWork Skills ecosystem for the Tianchi "QoderWork Global University AI Hackathon: Skills Creative Online Competition" (Track 5: Academic Paper Deep Reading).
