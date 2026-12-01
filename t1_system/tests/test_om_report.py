"""Test di `t1.py om-report` (valutazione empirica, solo aggregati) su risultati SINTETICI della configurazione agosto 2025."""
import csv
import hashlib
import json
from pathlib import Path

import pytest

from t1_system import __main__ as cli
from t1_system.market import om_report as R
from t1_system.market.optionmetrics import process
from t1_system.market.pipeline import load_config

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "t1_system/market/fixtures/optionmetrics_spx_aug2025"
CFG = ROOT / "t1_system/configs/spx_aug2025_research.toml"


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    d = tmp_path_factory.mktemp("results")
    process(FIX / "option_prices.csv", FIX / "forward_price.csv", FIX / "zero_curve.csv", load_config(CFG), out_dir=d)
    return d


def _digest(d):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(d).iterdir())}


@pytest.fixture(scope="module")
def report(results, tmp_path_factory):
    before = _digest(results)
    out = tmp_path_factory.mktemp("report")
    rep, o = R.run_report(results, out, min_cell=5, timing_sample=300, reference_sample=120)
    assert _digest(results) == before                               # risultati in sola lettura
    return rep, o


def test_sections_and_files(report):
    rep, o = report
    assert (o / "om_report.md").exists() and (o / "om_report.json").exists()
    for k in ("A_provenance", "B_counts", "C_om_agreement", "D_by_group", "E_numerical", "F_accuracy_vs_mpmath", "G_timing"):
        assert k in rep
    assert rep["B_counts"]["n_ok_mid"] == 80 and rep["A_provenance"]["checks"]["P3_om_iv_agreement"] == "pass"


def test_om_agreement_statistics(report):
    c = report[0]["C_om_agreement"]
    d = c["diff_sigma_mid_minus_om"]
    assert d["n"] == 80 and d["abs_quantiles"]["p99"] < 1e-14                   # sintetico: IV OM = sigma vera
    assert c["share_om_inside_bid_ask_interval"] == 1.0
    t = c["time_convention_diagnostic"]
    assert t["n"] == 80 and t["diff_calendar_T_minus_om"]["abs_quantiles"]["p50"] > 1e-8   # T in giorni: differenza visibile


def test_groups_cover_sample_and_suppress_small_cells(report, results, tmp_path):
    g = report[0]["D_by_group"]
    assert sum(v["n"] for v in g["dte_days"].values() if isinstance(v["n"], int)) == 80
    assert set(g["option_type"]) == {"call", "put"}
    rep2, _ = R.run_report(results, tmp_path / "r", min_cell=1000, timing_sample=10, reference_sample=5)
    cells = [v for name, grp in rep2["D_by_group"].items() if name != "moneyness_x_dte_median_abs_diff"
             for v in grp.values()]
    assert cells and all(v.get("suppressed") and "median_abs_diff" not in v for v in cells)
    assert all(x == "<1000" for row in rep2["D_by_group"]["moneyness_x_dte_median_abs_diff"].values() for x in row.values())


def test_accuracy_vs_mpmath_and_timing(report):
    f = report[0]["F_accuracy_vs_mpmath"]
    assert f["sample_size"] == 80                                    # campione richiesto 120 > 80 disponibili
    assert f["by_solver"]["production"]["share_C1"] == 1.0 and f["by_solver"]["production"]["n_not_finite"] == 0
    assert set(f["by_solver"]) == set(R.SOLVERS)
    g = report[0]["G_timing"]["by_solver"]
    assert set(g) == set(R.SOLVERS) and all(v["us_per_call_best_of_3"] > 0 for v in g.values())


def test_no_row_level_data_in_outputs(report):
    rep, o = report
    text = (o / "om_report.md").read_text() + (o / "om_report.json").read_text()
    rows = list(csv.DictReader(open(FIX / "option_prices.csv", encoding="utf-8")))
    assert not any(r["optionid"] in text for r in rows)
    assert not any(r["symbol"] in text for r in rows)
    assert "best_bid" not in text and "optionid" not in text


def test_refuses_output_inside_results(results):
    with pytest.raises(R.ReportInputError, match="non può"):
        R.run_report(results, results / "report")
    with pytest.raises(R.ReportInputError):
        R.run_report(results, results)


def test_input_errors(tmp_path):
    with pytest.raises(R.ReportInputError, match="non trovata"):
        R.load_results(tmp_path / "manca")
    with pytest.raises(R.ReportInputError, match="parquet"):
        R.load_results(tmp_path)


def test_cli_om_report(results, tmp_path, capsys):
    rc = cli.main(["om-report", "--results", str(results), "--out", str(tmp_path / "rep"), "--timing-sample", "50",
                   "--reference-sample", "20", "--min-cell", "5"])
    out = json.loads(capsys.readouterr().out)
    assert rc == 0 and out["status"] == "OK" and out["n_ok_mid"] == 80
    rc = cli.main(["om-report", "--results", str(tmp_path / "manca"), "--out", str(tmp_path / "rep2")])
    out = json.loads(capsys.readouterr().out)
    assert rc == 3 and out["status"] == "INPUT_ERROR"
