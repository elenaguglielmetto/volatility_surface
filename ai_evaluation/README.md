# Evaluation of the AI assistant (Task 1)

Files are in Italian; this page is the English map. The design and the final choice are summarised in
`../docs/T1_AI_ARCHITECTURE.md`; the results are those of Section 11 of the report.

| Folder / file | Content |
|---|---|
| `ARCHITECTURE_COMPARISON_PLAN.md` | Plan of the comparison between source pack (CAG), RAG and KAG, written before the systems were built. |
| `dataset_v2/` | The 30 questions (27 primary) with reference answers, rubric points and the basis of each point (`source`, `tool`, `deduction`, `interpretation`); build and check scripts; `agent_package/` is the only part given to the agents under test; `HUMAN_REVIEW_SHEET_v2.md` lists the 7 questions flagged for review. |
| `arch_eval_v1/` | **The comparison reported**: prompts, blind key, isolated runs of RAG, CAG, KAG and direct (`runs/2026-11-17/<arch>/{A,B}/` with answers, access logs and tool calls), scores of the 4 blind scorers, automatic citation checks, token usage, `RESULTS.md`. |
| `pilot_arch_v1/` | Scripts reused by the comparison (workspace builder, equivalence checks, scoring helpers, tool and search templates). |
| `T1_source_fidelity/QUESTIONS.md` | Questions of the first fidelity test; `dataset_v2/check_dataset_v2.py` reads them to check that the new questions do not repeat them. |

**Scoring.** Each answer was scored blind (architecture hidden behind the letters A–D in `BLIND_KEY.json`) by four Claude
sub-agents, one per batch of 7 questions; the primary score counts only rubric points grounded in the sources or in the
tool output. The scores were then checked by the author.

**Status labels.** Files generated during the project carry the review status recorded at generation time
(for example `DRAFT` or `pending human review` in `dataset_v2.json` and `REFERENCE_ANSWERS_v2.md`). They are left
unchanged because the dataset fingerprint recorded in the runs depends on them.

**Reproducing.** The scripts need the papers (`../papers/README.md`). `dataset_v2/check_dataset_v2.py` re-checks every
anchor against the PDF and LaTeX sources and re-runs the tool cases; with engine 1.2.0 it reports one tool case (TL03)
whose expected output predates the Bachelier branch. Re-running the agents requires an agent environment equivalent to
the one used (Claude sub-agents with isolated workspaces, see `arch_eval_v1/PROMPTS.md`; local paths are replaced by
`<WORK_DIR>`).
