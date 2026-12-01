# Papers (not distributed)

The solver, tests, benchmark, market pipeline and interface do **not** need these files. They are needed only by the
AI assistant (`python t1.py build`, citation checks), by the specification checker (`method_specs/tools/check_spec.py`)
and by the evaluation scripts in `ai_evaluation/`.

Download them from arXiv and place them with exactly these names:

| File | Source |
|---|---|
| `papers/pdf/LF2026_ThiopheneIV__arXiv2605.22427v3.pdf` | https://arxiv.org/abs/2605.22427v3 (PDF) |
| `papers/source/LF2026_ThiopheneIV__arXiv2605.22427v3/thiophene_iv_mdpi.tex` | same page, "TeX Source" (file inside the archive) |
| `papers/pdf/CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf` | https://arxiv.org/abs/2302.08758v2 (PDF) |
| `papers/source/CHS2024_TighterIVBounds__arXiv2302.08758v2/BSIV-Bounds.tex` and `BSIV-Bounds.bbl` | same page, "TeX Source" |

Check the downloads against `bibliography/pdf_checksums_sha256.txt` and `bibliography/source_checksums_sha256.txt`
(page numbers and line numbers cited throughout the project refer to these exact versions):

```bash
cd papers/pdf && shasum -a 256 LF2026_ThiopheneIV__arXiv2605.22427v3.pdf CHS2024_TighterIVBounds__arXiv2302.08758v2.pdf
```

Then build the assistant data:

```bash
python t1.py build
```

Other works cited by the project (Jäckel 2015, Le Floc'h 2016, the IvyDB manual) are not read by any program.
`papers/` is listed in `.gitignore` except for this file.
