# From Option Prices to Volatility Surfaces — Tasks 1 and 2

**Author:** Elena Guglielmetto — internship project at the **Bocconi FinTech Lab** (supervisor: Prof. Tebaldi), November–December 2026.
**Versions:** engine `t1_system 1.2.0 (2026-11-22)`, unchanged in Task 2; grid `t2_grid 1.0.0 (2026-12-02)`.

This repository contains the first two tasks of a project whose goal is to build an implied-volatility surface from raw
option prices.

- **Task 1: implied volatility inversion.** It turns each option price into a Black implied volatility, quickly, to the
  last attainable digit where possible, and never silently wrong.
- **Task 2: coordinates and grid.** It chooses the coordinates in which options are compared and computes the forward
  from put–call parity. It then moves the volatilities onto a regular grid (maturity × delta points, interpolated in
  log-moneyness) and checks the grid for static arbitrage. It fits no model and repairs no arbitrage (Tasks 3–5).

It also contains an **AI assistant** that answers questions about the papers of both tasks. The assistant cites page and
equation, and calls the verified code instead of computing numbers itself.

The full write-ups are [`docs/T1_REPORT.md`](docs/T1_REPORT.md) and [`docs/T2_REPORT.md`](docs/T2_REPORT.md). This README
explains what is in the repository and how to run it.

> **Data notice.** This repository contains **no WRDS/OptionMetrics data** and no result derived from such data. The
> market-data pipelines are included as code only; they are tested and demonstrated on **synthetic fixtures** that have the
> same file layout as the WRDS exports. The Task 2 comparisons on market data were run locally by the author; the
> documents say which commands were used, without their results.

## How the work was done

- **Methods come from the literature, not from the AI.** For each step the author stated the financial problem and chose
  a published method. Every formula was transcribed into a specification together with its page, equation number and a
  sentence quoted from the paper; a script checks that each quoted sentence really occurs in the paper
  ([`method_specs/`](method_specs/)).
- **Implementation with Claude Code.** The code, tests and much of the technical documentation were written with the help
  of Claude Code (Anthropic), under the author's direction. Methodological choices and decisions are recorded in
  [`docs/T1_DECISIONS.md`](docs/T1_DECISIONS.md) and [`docs/T2_DECISIONS.md`](docs/T2_DECISIONS.md).
- **Verification.** Task 1: automated tests (2,132), high-precision numerical references (`mpmath`, 40 digits), a benchmark of
  77,564 constructed cases, reproduction of the numerical examples published in the papers, and review by the author of
  the specifications, results and evaluation. Task 2: 39 automated tests against independent references and eight
  experiments on an arbitrage-free synthetic market (SSVI). Each choice made on theoretical grounds was then compared
  with its alternatives in practice, first on synthetic data and then locally on the market data.
- **Language.** The public summary and this README are in English; most technical notes, code comments and the decision
  log were written in Italian during the project and are kept as they are.

## Methods

| Method | Source | Code |
|---|---|---|
| ThiopheneIV: normalisation, Choi–Huh–Su lower-bound seed (L3), three monotone steps (Euler–Chebyshev on ln c, Halley on ln(1−c)) | Le Floc'h (2026); Choi, Huh & Su (2024) | [`t1_core/`](t1_core/) |
| Microscopic near-ATM branch (Bachelier limit) | Le Floc'h (2026) App. B.1; Le Floc'h (2016) | [`t1_core/bachelier_micro.py`](t1_core/bachelier_micro.py) |
| ThiopheneIV+ : final Newton "polish" on Jäckel's price | Le Floc'h (2026) §3.4, App. C | [`t1_system/engine/production.py`](t1_system/engine/production.py) |
| Let's Be Rational (Jäckel's original C++ code, revision 1520, 2024) | Jäckel (2015) | [`t1_lbr/`](t1_lbr/) (Jäckel's code is downloaded separately, see below) |
| Newton on the log-price, Brent with a certified bracket (baselines) | Choi, Huh & Su (2024); Brent (1973) via SciPy | [`t1_baselines/`](t1_baselines/) |
| Production engine: input checks, ThiopheneIV, polish, backward residual check, fallbacks (LBR, then Brent), status codes, error estimate | this project | [`t1_system/engine/`](t1_system/engine/) |

Accuracy criteria (decision ENG-6): **C1** `error ≤ 16·eps·max(1, κ)` with κ the condition number, and **C2** `error ≤ 1e-10`
in volatility, both against the exact inverse of the double-rounded price computed with 40-digit arithmetic.

### Task 2

| Step | Choice | Source | Code |
|---|---|---|---|
| Coordinate | log-forward-moneyness k = ln(K/F) and total variance w = σ²T; delta N(d1) and the delta↔strike inversion with its condition (d1 decreasing) | Mingone (2023) eq. 1, Remark 2.1, Lemma 4.1, Prop. 4.2; Gatheral & Jacquier (2014) Lemma 2.1 | [`t2_grid/coordinates.py`](t2_grid/coordinates.py) |
| Forward | put–call parity, F = K + (C − P)/D, with bid/ask intervals; six aggregation methods, default `interval_trimmed`; volatilities recomputed with the Task 1 engine | Martini & Mingone (2023) §6.3 | [`t2_grid/forward.py`](t2_grid/forward.py) |
| One maturity | total variance linear in k, no extrapolation (compared with linear IV, monotone price spline, cubic spline and two delta variants) | Martini & Mingone (2023) | [`t2_grid/smile.py`](t2_grid/smile.py) |
| Across maturities | total variance linear in time at fixed k; w(0) = 0 before the first maturity; nothing after the last | Martini & Mingone (2023); Mingone (2022); Gatheral & Jacquier (2014) Lemma 2.1 | [`t2_grid/grid.py`](t2_grid/grid.py) |
| Grid | 17 reference-delta points (0.015–0.985, σ_ref = 0.1) × 7, 14, 30, 45, 60, 90 days | Martini & Mingone (2023) §3.1.1, §6.3 | [`t2_grid/grid.py`](t2_grid/grid.py) |
| Arbitrage check | complete static-arbitrage test on the grid prices (measured, not repaired) | Cohen, Reisinger & Wang (2020) Prop. 1 | [`t2_grid/arbitrage.py`](t2_grid/arbitrage.py) |

Formulas, pages and quoted sentences: [`method_specs/T2_COORDINATES_GRID_SPEC.md`](method_specs/T2_COORDINATES_GRID_SPEC.md).

## Repository layout

```
t1.py                    single entry point (python t1.py <command>)
t1_core/                 ThiopheneIV as published (literal implementation), tests, reference cases, diagnostics
  A41_INVESTIGATION.md   why 3 steps can leave ~100 ulp (exact-arithmetic study)
t1_baselines/            Newton (log-price) and Brent baselines, tests
t1_lbr/                  ctypes binding to Jäckel's C++ code, build script, tests
third_party/             where to put Jäckel's C++ code after downloading it (not included; see its README)
t1_validation/           checks of scipy.special.ndtri and erfcx against 40-digit references
t1_system/
  engine/                production engine and accuracy metrics (C1, C2, residual, condition number)
  bench/                 benchmark generator (paper grids + stress tests) and the 2026-11-22 results
  market/                market-data pipeline: generic CSV and OptionMetrics IvyDB adapters, conventions,
                         OTM selection, bid/mid/ask IV, quality flags, export, aggregate-only report; synthetic fixtures
  configs/               reusable pipeline configurations (no paths, no credentials)
  assistant/             AI assistant: RAG, CAG, KAG, tool call to the engine, citation and number checks, backends
  ui/                    local browser interface (standard library only)
  tests/                 engine, market, OptionMetrics, report, assistant and UI tests
retrieval/, app/         small modules from the author's earlier assistant prototype (BM25 search, Claude Code CLI adapter)
method_specs/            formula-by-formula specifications with page/equation/quote, verification reports, check tool
research_questions/      open questions (Q-codes) referenced throughout the documentation
ai_evaluation/           evaluation of the assistant: datasets, protocols, runs, blind scores, results
t2_grid/                 Task 2: coordinates, forward from parity, smile, grid, arbitrage check, pipeline, CLI
  bench/                 experiments E1–E8 on the synthetic market and their results (2026-12-02, 2026-12-03)
  assistant.py, kag.py   Task 2 assistant: corpus, CAG context, RAG search, calculation tool, citation check, KAG graph
  tests/                 Task 2 tests
examples/outputs/        outputs of the example commands below (synthetic data only)
docs/                    reports, decisions, market-data and OptionMetrics conventions, assistant architecture choice,
                         commands for Task 2 on licensed data (T2_REAL_DATA_RUNBOOK.md)
bibliography/            SHA-256 checksums of the papers used (to check downloaded copies)
papers/                  NOT distributed: instructions to download the papers the assistant needs
VERIFICATION_LOG.md      dated log of every source check, verification and test run
THIRD_PARTY_NOTICES.md   what the project uses from other authors and how to obtain it (none of it is included)
```

The repository contains only what produces the results of the report. Some dated documents also mention intermediate
steps that are not included: the literature-review material of Task 0, the first comparison prototype `t1_iv_inversion/`,
a preliminary literature comparison of methods, the pilot evaluations of the assistant, the Python port of the 2013–2014
version of Let's Be Rational used before switching to Jäckel's 2024 code, and internal working reports.

## Installation

Tested on macOS (Apple silicon) with Python 3.14.6 and the package versions in `requirements.txt`.

```bash
python3 -m venv .venv
```

```bash
.venv/bin/python -m pip install -r requirements.txt
```

The engine needs **Let's Be Rational**, compiled from Peter Jäckel's original C++ code, which is **not included** in this
repository. Download `LetsBeRational.7z` from https://www.jaeckel.org (the project used revision 1520, 2024-02-16) and
extract it into `third_party/` (details and checksums in [`third_party/README.md`](third_party/README.md)):

```bash
tar -xf LetsBeRational.7z -C third_party
```

Then compile it once (C++17 compiler: `clang++` on macOS with the Command Line Tools; on Linux set `CXX=g++` if clang is
not installed). The library is written to `t1_lbr/_lib/` (`.dylib` on macOS, `.so` on Linux):

```bash
sh t1_lbr/build_r1520.sh
```

Check the installation (packages, checksums of Jäckel's sources, engine smoke test):

```bash
.venv/bin/python t1.py doctor --no-backends
```

## Quick start

Implied volatility of one quote (`TYPE PRICE FORWARD STRIKE T [DISCOUNT]`, prices in the same unit as the forward, T in
years). The example of the report (forward 6400, strike 6600, 30 days, price 25) gives σ = 12.4583% (`0.12458279800151964`;
full output in `examples/outputs/iv_report_example.json`):

```bash
.venv/bin/python t1.py iv call 25 6400 6600 0.0821917808219178
```

Add `--solver thiophene_core | thiophene_plus | lbr | newton_log | brent` to use a single method instead of the full engine.

**Local interface.** Opens `http://127.0.0.1:8770/` (listens only on this computer). Tabs: compute a volatility, ask the
papers (assistant), run the OptionMetrics pipeline on files you are licensed to use, environment check.

```bash
.venv/bin/python -m t1_system.ui
```

On macOS, `Start_T1_UI.command` does the same with a double click (it uses `python3`, or `$PYTHON` if set).

**Task 2 on synthetic data.** Build the grid from the synthetic Task 1 output above, with the forward from parity (the
default). It prints only aggregates; the output is in `examples/outputs/t2_grid_spx_aug2025_synthetic/`:

```bash
.venv/bin/python -m t2_grid grid --results examples/outputs/spx_aug2025_synthetic --out examples/outputs/t2_grid_spx_aug2025_synthetic
```

`--forward given` uses the OptionMetrics forward instead, and `--coordinate k|delta_market` changes the grid points.
`python -m t2_grid synthetic --out <dir>` runs the whole chain on an SSVI market with known truth.

## Tests and benchmark

```bash
.venv/bin/python -m pytest t1_core t1_baselines t1_lbr t1_system -q -p no:cacheprovider
```

Result after installing the requirements and compiling Jäckel's code: **2,117 passed, 51 skipped**. 36 skips are price grid
points below the useful double range; 15 are assistant tests that need the paper-derived data (see the assistant section).
With the papers in place and the data built: **2,132 passed, 36 skipped**.

Whole repository (Tasks 1 and 2, from the repository folder):

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
```

The result depends on whether the papers are present:
- **without the papers:** 2,153 passed, 54 skipped;
- **with the papers and the assistant data built:** 2,170 passed, 37 skipped.

The Task 2 tests alone (`t2_grid/tests`) give 37 passed and 2 skipped without the papers, and all 39 passed with them.

Benchmark (77,564 constructed cases: the paper's grids from LF2026 App. A.1, one of them, Corners, only partially, plus
stress tests; about 1 minute):

```bash
.venv/bin/python t1.py bench --out bench_results
```

The committed results are in [`t1_system/bench/results/2026-11-22/`](t1_system/bench/results/2026-11-22/) (`BENCH_REPORT.md`,
`summary.json`, `cases.parquet`). Re-running the benchmark from this folder reproduced the same C1, C2 and maximum-ulp
figures for all 84 dataset × solver rows. `--quick` runs a 10% sample in about 12 seconds.

Task 2 experiments E1–E8 (forward methods, smile and time interpolation, grid coverage, full chain, effect of the forward, k
against delta); committed results in [`t2_grid/bench/results/2026-12-03/`](t2_grid/bench/results/2026-12-03/):

```bash
.venv/bin/python -m t2_grid.bench.run_bench --out bench_results/t2
```

Other reproducible checks:

| Check | Command |
|---|---|
| `ndtri`/`erfcx` against 40-digit references | `cd t1_validation/special_functions && python -I validate_special_functions.py` |
| Numerical examples published in LF2026 (re-reads them from the LaTeX source, so it needs the papers; the same cases are also checked by the unit tests, which do not) | `python -m t1_core.reference.verify_reference_cases` |
| Quotes in a specification occur in the paper (needs the papers, macOS) | `python -I method_specs/tools/check_spec.py method_specs/T1_ThiopheneIV_SPEC.md "$PWD/papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf" papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex` |
| Diagnostics behind the A41 study | `python -m t1_core.diagnostics.a41_investigation` |

## Market-data pipeline (OptionMetrics)

Conventions and checks are documented in [`docs/T1_MARKET_DATA.md`](docs/T1_MARKET_DATA.md) and
[`docs/T1_OPTIONMETRICS.md`](docs/T1_OPTIONMETRICS.md): forward from the OptionMetrics Forward Price table matched by
date, expiry and AM/PM settlement; discounting by linear interpolation of the continuously compounded zero curve
(IvyDB manual pp. 23, 33); time to expiry to the minute (15:59 ET quote time to 16:00 expiry, ACT/365); out-of-the-money
leg at each strike; IVs for bid, mid and ask; blocking checks when a convention cannot be confirmed on the data.

Run on synthetic fixtures (same columns as the WRDS exports; no real data):

```bash
.venv/bin/python t1.py optionmetrics --synthetic spx_aug2025 --config t1_system/configs/spx_aug2025_research.toml --out examples/outputs/spx_aug2025_synthetic
```

```bash
.venv/bin/python t1.py om-report --results examples/outputs/spx_aug2025_synthetic --out examples/outputs/om_report_spx_aug2025_synthetic
```

With your own licensed exports: `t1.py optionmetrics --options option_prices.csv --forward forward_price.csv --zero zero_curve.csv --config t1_system/configs/spx_aug2025_research.toml --out <dir>`.
The command prints only aggregate statistics; keep the output folder outside the repository (`.gitignore` also excludes common data formats).

**Task 2 on licensed data.** These commands read the Task 1 output folder in read-only mode and print only aggregates; see [`docs/T2_REAL_DATA_RUNBOOK.md`](docs/T2_REAL_DATA_RUNBOOK.md):
- `python -m t2_grid forward-compare`: the forward from parity against the OptionMetrics forward;
- `python -m t2_grid grid`: the grid;
- `python -m t2_grid compare-coordinates`: k against delta.

## AI assistant

Architecture ([`docs/T1_AI_ARCHITECTURE.md`](docs/T1_AI_ARCHITECTURE.md), code in [`t1_system/assistant/`](t1_system/assistant/)):

- **RAG**: BM25 search over page-tagged chunks of the papers, with an Italian→English glossary for the query;
- **CAG** (default): the full printed text of the two Task 1 papers (LF2026, CHS2024) as a fixed context;
- **KAG**: an explicit knowledge graph linking paper passages, specification entries, deviations, code and tests;
- **tool**: numbers are obtained by calling the T1 engine (JSON `tool_request` blocks executed by the orchestrator, `t1_system/assistant/tool.py`), never computed by the model;
- **verification**: every cited page must exist and every quoted sentence must occur in the paper (`verify.check_citations`); every number in an answer must be traceable to a tool output (`verify.check_numbers`).

Evaluation ([`ai_evaluation/`](ai_evaluation/)): 27 primary questions with reference answers and rubrics; RAG, CAG, KAG and a
"direct" agent that reads the PDFs; four blind scorers (Claude sub-agents), whose scores were then checked by the author.
Primary scores: direct 0.977, CAG 0.956, RAG 0.936, KAG 0.873 (`ai_evaluation/arch_eval_v1/RESULTS.md`). CAG was chosen as
the default: closest to the direct agent with about 25% fewer tokens; with 27 questions CAG, RAG and direct cannot be
separated statistically.

**Task 2.** The assistant was extended to the five Task 2 papers ([`t2_grid/assistant.py`](t2_grid/assistant.py), [`t2_grid/kag.py`](t2_grid/kag.py)):
- a corpus of 348 page-tagged passages;
- a fixed CAG context of 457,421 characters;
- a knowledge graph;
- the calculation tool `t2_coordinates_grid` (coordinates, strike from delta, forward from parity, grid point).

It was evaluated with the same blind protocol on 25 questions (results in [`ai_evaluation/t2_eval/RESULTS.md`](ai_evaluation/t2_eval/RESULTS.md)):

| Architecture | Primary score |
|---|---|
| direct | 1.000 |
| RAG | 1.000 |
| CAG | 0.992 |
| KAG | 0.958 |

There were no serious errors and every tool result was correct. The architectures cannot be separated (ceiling effect). RAG is the Task 2 default because it uses 38% fewer tokens than CAG (decision T2-D8).

```bash
.venv/bin/python -m t2_grid.assistant ask "calendar spread arbitrage total variance"   # offline: passages and citations, needs the papers
```

**What is needed to use it.**

1. **The papers.** The assistant's corpus, CAG context and graph are built from the full text of the papers, which is not
   redistributed here. Download them as described in [`papers/README.md`](papers/README.md), then build the artefacts
   (deterministic; uses macOS PDFKit to read PDF pages):

   ```bash
   .venv/bin/python t1.py build
   .venv/bin/python -m t2_grid.assistant build
   .venv/bin/python -m t2_grid.kag build
   ```

   On the author's machine the rebuilt corpus and CAG context are byte-identical to those used in the evaluation; the
   knowledge graph also contains the components added after the evaluation (e.g. the Bachelier branch).
2. **A model backend** (optional):

   | Backend | Status |
   |---|---|
   | `offline` | Works without any model or credentials: returns the retrieved evidence and real tool results, generates no text. All automated assistant tests use it. |
   | `cli` | Claude Code in non-interactive mode with all tools disabled (`app/generator.py`); needs an installed Claude Code CLI signed in with `claude auth login`. Implemented; not exercised by the automated tests. |
   | `api` | Anthropic Python SDK with prompt caching of the fixed context; needs `pip install anthropic` and `ANTHROPIC_API_KEY`. Implemented; **not executed** in this project. |

   ```bash
   .venv/bin/python t1.py ask "Su quale obiettivo CHS2024 dimostrano la convergenza di Newton?" --backend offline --quote call,2.0,100,110,1.0
   ```

   `--architecture rag|kag|cag` selects the architecture; `--backend auto` tries `cli`, then `api`, then `offline`.
   The benchmark runs themselves were executed with Claude sub-agents through the harness in
   `t1_system/assistant/eval_harness.py` and `ai_evaluation/*/`; reproducing them needs an equivalent agent environment.

## Limitations and open points

- Three ThiopheneIV steps can leave up to ~100 ulp even in exact arithmetic (A41); the published polish removes it.
- SciPy's `erfcx` (Johnson's algorithm) is less accurate than the implementation recommended in LF2026 App. D; kept as a
  declared choice (DV8) because the polish removes the dependence.
- Engineering choices that the papers leave open are documented as deviations (DV1–DV9) and decisions (ENG-1–ENG-23);
  C1/C2 are engineering thresholds; open questions are in [`research_questions/OPEN_QUESTIONS.md`](research_questions/OPEN_QUESTIONS.md).
- OptionMetrics conventions not stated in the documentation (rate unit, 2025 curve construction) are determined from the
  data with declared, blocking checks (`docs/T1_OPTIONMETRICS.md`).
- The evaluation dataset's expected tool output for question TL03 predates the Bachelier branch: `check_dataset_v2.py`
  reports that the engine now returns `OK_MICRO_ATM_BACHELIER` for that case.
- Paper PDF text extraction (assistant build, citation checks, specification checks) uses macOS PDFKit; the solver,
  benchmark, pipeline and UI are plain Python plus one C++ library. Windows has not been tested.
- Timings are Python timings on one machine and are not comparable with the paper's Java latencies.
- **Task 2.** Why the OptionMetrics forward (a model forward from the closing index level, rates and projected dividends,
  IvyDB manual p. 22) differs from the forward implied by option prices is not established; telling the causes apart
  needs the index level at 15:59 (Q27).
  - No interpolation guarantees the absence of butterfly arbitrage. The grid reports arbitrage; repairing it is Task 5.
  - σ_ref = 0.1 and the equal spacing of the 17 delta points are choices (Q25).
  - The assistant evaluation reached a ceiling; harder questions are needed.

## References

- Le Floc'h, F. (2026). *Faster Monotone Implied Volatility Solver* (ThiopheneIV). arXiv:2605.22427, v3. https://doi.org/10.48550/arXiv.2605.22427
- Choi, J., Huh, J. and Su, N. (2024). Tighter "uniform bounds for Black–Scholes implied volatility" and the applications to root-finding. *Operations Research Letters* 57, 107189. https://doi.org/10.1016/j.orl.2024.107189 (arXiv:2302.08758, v2)
- Jäckel, P. (2015). Let's Be Rational. *Wilmott* 2015(75), 40–53. https://doi.org/10.1002/wilm.10395
- Le Floc'h, F. (2016). *Fast and Accurate Analytic Basis Point Volatility*. SSRN 2420757, v3.1. https://ssrn.com/abstract=2420757
- Brent, R. P. (1973). *Algorithms for Minimization without Derivatives*. Prentice-Hall.
- Virtanen, P. et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods* 17, 261–272. https://doi.org/10.1038/s41592-019-0686-2
- Mingone, A. (2023). Smiles in delta. *Quantitative Finance* 23(12), 1713–1728. arXiv:2209.00406, v1.
- Martini, C. and Mingone, A. (2023). *A closed form model-free approximation for the Initial Margin of option portfolios*. arXiv:2306.16346, v1.
- Mingone, A. (2022). No arbitrage global parametrization for the eSSVI volatility surface. *Quantitative Finance* 22(12), 2205–2217. arXiv:2204.00312, v1.
- Gatheral, J. and Jacquier, A. (2014). Arbitrage-free SVI volatility surfaces. *Quantitative Finance* 14(1), 59–71. arXiv:1204.0646, v4.
- Cohen, S. N., Reisinger, C. and Wang, S. (2020). Detecting and repairing arbitrage in traded option prices. *Applied Mathematical Finance* 27(5), 345–373. arXiv:2008.09454, v1.
- OptionMetrics (2021). *IvyDB US File and Data Reference Manual*, version 5.0.

## Licence

No licence has been chosen yet for the code written in this project; until one is added, all rights are reserved by the
author. The repository contains no third-party code; what must be obtained separately is listed in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
