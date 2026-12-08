# Third-party material

**This repository contains only material produced in this project** (by the author, with the help of Claude Code):
code, tests, specifications, documentation, synthetic fixtures and results computed on synthetic data. The modules in
`retrieval/` and `app/` come from the author's earlier assistant prototype.

No code, document or image written by other people and downloaded from the internet is included. What the project uses
from other authors is cited and must be obtained separately:

| Component | Used for | How to obtain |
|---|---|---|
| Python packages: NumPy, SciPy, mpmath, pandas, pyarrow, networkx, pytest | Everything | `pip install -r requirements.txt` |
| Let's Be Rational, C++ reference code by Peter Jäckel, revision 1520 (2024-02-16) | Required: polish of the engine, `lbr` solver, fallback | Download `LetsBeRational.7z` from www.jaeckel.org and extract it into `third_party/` (see `third_party/README.md`); checksums of the sources used in `t1_lbr/LetsBeRational_r1520.sha256` |
| `anthropic` Python SDK, Claude Code CLI | Optional model backends of the assistant | `pip install anthropic`; Claude Code from Anthropic |
| The papers (PDF and LaTeX sources of Le Floc'h 2026 and Choi–Huh–Su 2024 for Task 1; Mingone 2023, Martini–Mingone 2023, Mingone 2022, Gatheral–Jacquier 2014 and Cohen–Reisinger–Wang 2020 for Task 2) | Assistant build, citation and specification checks, evaluation scripts | arXiv: see `papers/README.md` |
| WRDS/OptionMetrics data | Market-data pipeline on real data | Users with their own WRDS licence |
| IvyDB US File and Data Reference Manual (OptionMetrics) | Conventions; only page numbers and one short sentence (forward definition, p. 22) are cited | From OptionMetrics/WRDS |

## Quotations

The specifications (`method_specs/`), the evaluation datasets and runs (`ai_evaluation/`), the knowledge-graph example
output and the documentation quote short sentences and formulas from the papers, always with paper, page and equation,
so that each statement can be checked against its source.
