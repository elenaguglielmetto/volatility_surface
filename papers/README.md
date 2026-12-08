# Papers (not distributed)

The solver, the Task 2 grid code, tests, benchmarks, market pipeline and interface do **not** need these files. They are needed only by the
AI assistant (`python t1.py build`, citation checks), by the specification checker (`method_specs/tools/check_spec.py`)
and by the evaluation scripts in `ai_evaluation/`.

Download them from arXiv and place them with exactly these names:

| File | Source |
|---|---|
| `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` | https://arxiv.org/abs/2605.22427v3 (PDF) |
| `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex` | same page, "TeX Source" (file inside the archive) |
| `papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf` | https://arxiv.org/abs/2302.08758v2 (PDF) |
| `papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.tex` and `BSIV-Bounds.bbl` | same page, "TeX Source" |

**Task 2** (needed by `python -m t2_grid.assistant build`, `python -m t2_grid.kag build`, the T2 citation check and `ai_evaluation/t2_eval/`). For each paper, save the PDF and, in the source folder, the "TeX Source" archive as `arXiv-source.tar.gz` together with the `.tex` file extracted from it:

| PDF in `papers/pdf/` | Folder in `papers/source/` with the extracted `.tex` | Source |
|---|---|---|
| `M2023_SmilesInDelta__arXiv2209.00406v1.pdf` | `M2023_SmilesInDelta__arXiv2209.00406v1/combined.tex` | https://arxiv.org/abs/2209.00406v1 |
| `MM2023_InitialMargin__arXiv2306.16346v1.pdf` | `MM2023_InitialMargin__arXiv2306.16346v1/combined.tex` | https://arxiv.org/abs/2306.16346v1 |
| `M2022_GlobalESSVI__arXiv2204.00312v1.pdf` | `M2022_GlobalESSVI__arXiv2204.00312v1/combined.tex` | https://arxiv.org/abs/2204.00312v1 |
| `GJ2014_ArbFreeSVI__arXiv1204.0646v4.pdf` | `GJ2014_ArbFreeSVI__arXiv1204.0646v4/svi_revised_130316A.tex` | https://arxiv.org/abs/1204.0646v4 |
| `CRW2020_DetectRepairArbitrage__arXiv2008.09454v1.pdf` | `CRW2020_DetectRepairArbitrage__arXiv2008.09454v1/main.tex` | https://arxiv.org/abs/2008.09454v1 |

Check the downloads against `bibliography/pdf_checksums_sha256.txt` and `bibliography/source_checksums_sha256.txt` (Task 1) and `bibliography/t2_checksums_sha256.txt` (Task 2, paths relative to `papers/`)
(page numbers and line numbers cited throughout the project refer to these exact versions):

```bash
cd papers/pdf && shasum -a 256 LF2026_ThiopheneIV__arXiv2605.22427v3.pdf CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf
```

Then build the assistant data:

```bash
python t1.py build              # Task 1 corpus, CAG context and knowledge graph
python -m t2_grid.assistant build   # Task 2 corpus and CAG context
python -m t2_grid.kag build         # Task 2 knowledge graph
```

Other works cited by the project (Jäckel 2015, Le Floc'h 2016, the IvyDB manual) are not read by any program.
`papers/` is listed in `.gitignore` except for this file.
