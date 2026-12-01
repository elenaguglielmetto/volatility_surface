"""Repository-level pytest configuration (added for the public repository; no test is modified).

The AI assistant reads three artefacts built from the full text of the two Task 1 papers
(t1_system/assistant/data/corpus_chunks.json, cag_context.md, kag_graph.json). They are not
redistributed (see THIRD_PARTY_NOTICES.md); `python t1.py build` recreates them once the papers
are placed in papers/ (see papers/README.md). Until then, the tests that need them are reported
as skipped, with the reason, instead of failing.
"""
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent / "t1_system" / "assistant" / "data"
NEEDED = ("corpus_chunks.json", "cag_context.md", "kag_graph.json")

NEEDS_PAPER_DATA = {
    "test_assistant.py": {
        "test_rag_hits_have_identifiers_and_diagnostics",
        "test_rag_glossary_expansion",
        "test_citation_check_detects_bad_page_and_invented_quote",
        "test_kag_graph_structure",
        "test_kag_paper_mode_excludes_project_content",
        "test_kag_full_mode_links_deviation_ambiguity_and_tests",
        "test_kag_cross_paper_query",
        "test_cag_context_deterministic_and_complete",
        "test_orchestrator_offline_never_generates_text",
        "test_orchestrator_tool_round_trip",
        "test_orchestrator_flags_invented_number",
        "test_cli_ask_offline_with_quote",
    },
    "test_ui.py": {"test_ask_returns_passages_and_tool_result"},
}


def pytest_collection_modifyitems(config, items):
    missing = [f for f in NEEDED if not (DATA / f).exists()]
    if not missing:
        return
    skip = pytest.mark.skip(reason=f"assistant data not built ({', '.join(missing)}): "
                                   "add the papers (papers/README.md) and run `python t1.py build`")
    for item in items:
        if item.originalname in NEEDS_PAPER_DATA.get(item.path.name, ()):
            item.add_marker(skip)
