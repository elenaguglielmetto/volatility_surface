"""Test della configurazione di ricerca SPX agosto 2025 (configs/spx_aug2025_research.toml). SOLO dati sintetici.

Verificano: filtri di campione contati per motivo; campione omogeneo SPXW PM 7-90 giorni; selezione OTM rispetto al
forward abbinato; IV media con intervallo denaro/lettera; solver di controllo; e soprattutto che ogni convenzione non
convalidabile faccia FALLIRE in modo sicuro l'elaborazione (nessuna IV esportata, solo rapporto aggregato).
"""
import csv
import json
from pathlib import Path

import pandas as pd
import pytest

from t1_system import __main__ as cli
from t1_system.market import optionmetrics as OM
from t1_system.market.pipeline import load_config

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "t1_system/market/fixtures/optionmetrics_spx_aug2025"
CFG = ROOT / "t1_system/configs/spx_aug2025_research.toml"
OPT, FWD, ZERO = FIX / "option_prices.csv", FIX / "forward_price.csv", FIX / "zero_curve.csv"


@pytest.fixture(scope="module")
def cfg():
    return load_config(CFG)


@pytest.fixture(scope="module")
def run(cfg):
    return OM.process(OPT, FWD, ZERO, cfg)


@pytest.fixture(scope="module")
def truth():
    return {r["optionid"]: r for r in csv.DictReader(open(FIX / "truth.csv", encoding="utf-8"))}


def _frames():
    return {k: pd.read_csv(p, dtype=str, keep_default_na=False) for k, p in (("o", OPT), ("f", FWD), ("z", ZERO))}


def _write(tmp_path, fr):
    paths = []
    for k, name in (("o", "option_prices.csv"), ("f", "forward_price.csv"), ("z", "zero_curve.csv")):
        p = tmp_path / name
        fr[k].to_csv(p, index=False)
        paths.append(p)
    return paths


def _fails(tmp_path, cfg, fr, check_id, c2=None):
    out = tmp_path / "out"
    with pytest.raises(OM.ConventionCheckFailed) as ei:
        OM.process(*_write(tmp_path, fr), c2 or cfg, out_dir=out)
    rep = json.loads((out / "t1_iv_optionmetrics_CHECKS_FAILED.json").read_text())
    ids = [c["id"] for c in rep.get("checks_pre", []) + rep.get("checks_post", []) if c["status"] == "FAIL"]
    assert check_id in ids or rep.get("check") == check_id, (ids, rep.get("check"))
    assert not (out / "t1_iv_optionmetrics.csv").exists()                 # nessuna IV esportata
    assert "records" not in rep                                           # solo aggregati
    return rep


# ------------------------------------------------------------------ configurazione
def test_research_config_choices(cfg):
    c = OM.om_config(cfg)
    s = c["sample"]
    assert s == {"enabled": True, "secids": [108105], "date_from": "2025-08-01", "date_to": "2025-08-29",
                 "dte_min": 7, "dte_max": 90, "settlement": "PM", "roots": ["SPXW"]}
    assert c["strict"]["enabled"] and c["controls"]["solvers"] == ["brent", "thiophene_core"]
    assert cfg["solver"] == "production" and cfg["sides"] == ["bid", "mid", "ask"] and cfg["otm_only"]
    assert c["quote_time"] == "15:59" and c["settlement"]["options_fields"] == ["am_settlement"]
    assert c["zero_curve"]["rate_unit"] == "verify" and c["zero_curve"]["expected_rate_range_decimal"] == [0.02, 0.07]


def test_symbol_parsing_and_cross_check():
    from datetime import date
    assert OM.parse_symbol("SPXW 250808C6350000")["root"] == "SPXW"
    assert OM.parse_symbol("SPXW250808C6350000")["root"] == "SPXW"
    assert OM.parse_symbol("SPX.XO") is None
    ok = OM.verify_root("SPXW 250808C6350000", date(2025, 8, 8), "C", 6350000)
    assert ok == ("SPXW", "ok")
    assert OM.verify_root("SPXW 250808C6350000", date(2025, 8, 15), "C", 6350000)[1] == "symbol_date_mismatch"
    assert OM.verify_root("SPXW 250808C6350000", date(2025, 8, 8), "P", 6350000)[1] == "symbol_cp_mismatch"
    assert OM.verify_root("SPXW 250808C6350000", date(2025, 8, 8), "C", 6355000)[1] == "symbol_strike_mismatch"


# ------------------------------------------------------------------ esecuzione di riferimento (tutti i controlli superati)
def test_all_checks_pass_and_exclusions_counted(run, truth):
    om = run[1]["optionmetrics"]
    assert all(c["status"] == "pass" for c in om["checks_pre"] + om["checks_post"])
    from collections import Counter
    exp = Counter(t["scenario"].split(":", 1)[1] for t in truth.values() if t["scenario"] != "in_sample")
    assert om["sample_exclusions"] == dict(exp)
    assert set(exp) == {"secid", "date", "settlement_not_PM", "dte_below_min", "dte_above_max"}
    assert om["zero_curve"]["rate_unit_used"] == "percent"
    assert om["files"]["options"]["rows"] == sum(om["sample_exclusions"].values()) + run[1]["n_quotes"]


def test_sample_is_homogeneous_spxw_pm_7_to_90(run, truth):
    recs = run[0]
    assert recs and all(r["root"] == "SPXW" and r["settlement_ampm"] == "PM" and 7 <= r["dte"] <= 90 and
                        r["secid"] == "108105" and "2025-08-01" <= r["obs_date"] <= "2025-08-29" for r in recs)
    assert {truth[r["optionid"]]["scenario"] for r in recs} == {"in_sample"}
    assert sum(1 for t in truth.values() if t["scenario"] == "in_sample") == len(recs)
    assert {r["dte"] for r in recs} >= {7, 90}                                                          # estremi inclusi
    assert {int(t["dte"]) for t in truth.values() if t["scenario"].endswith("dte_below_min")} == {6}
    assert 91 in {int(t["dte"]) for t in truth.values() if t["scenario"].endswith("dte_above_max")}
    assert {r["quote_time"] for r in recs if r["obs_date"] == "2025-08-01"} == {"2025-08-01T19:59:00+00:00"}  # 15:59 EDT
    assert {r["expiry"][-15:] for r in recs if r["exdate"] == "2025-08-08"} == {"T20:00:00+00:00"}     # 16:00 EDT
    assert {r["expiry"][-15:] for r in recs if r["exdate"] == "2025-11-21"} == {"T21:00:00+00:00"}     # 16:00 EST


def test_pm_sample_uses_pm_forward_not_am(run, truth):
    sep = [r for r in run[0] if r["exdate"] == "2025-09-19"]          # SPXW PM e SPX AM sulla stessa exdate
    tab = pd.read_csv(FWD, dtype=str)
    pm = tab[(tab.expiration == "2025-09-19") & (tab.amsettlement == "0") & (tab.secid == "108105")]
    am = tab[(tab.expiration == "2025-09-19") & (tab.amsettlement == "1") & (tab.secid == "108105")]
    assert sep and {r["obs_date"] for r in sep} == {"2025-08-01", "2025-08-29"}
    for r in sep:
        assert r["forward"] == float(pm[pm.date == r["obs_date"]].forwardprice.iloc[0])
        assert r["forward"] != float(am[am.date == r["obs_date"]].forwardprice.iloc[0])


def test_otm_selection_relative_to_matched_forward(run):
    for r in run[0]:
        if r["selected"]:
            assert (r["option_type"] == "call") == (r["strike"] >= r["forward"])
        else:
            assert "NOT_SELECTED_ITM_LEG" in r["flags"]


def test_mid_iv_recovers_truth_with_bid_ask_interval(run, truth):
    sel = [r for r in run[0] if r["selected"]]
    assert len(sel) == sum(1 for t in truth.values() if t["scenario"] == "in_sample") // 2
    for r in sel:
        assert r["status_mid"] == "OK"
        assert r["sigma_mid"] == pytest.approx(float(truth[r["optionid"]]["sigma_true"]), abs=1e-12)
        assert r["sigma_bid"] < r["sigma_mid"] < r["sigma_ask"]


def test_numerical_controls(run):
    ctl = run[1]["optionmetrics"]["controls"]
    assert set(ctl) == {"brent", "thiophene_core"}
    n_sel = sum(1 for r in run[0] if r["selected"])
    assert all(v["n"] == n_sel and v["max_abs_diff"] < 1e-12 for v in ctl.values())
    r = next(r for r in run[0] if r["selected"])
    assert r["sigma_mid_brent"] is not None and r["sigma_mid_thiophene_core"] is not None


def test_am_set_flag_only_reported(run):
    om = run[1]["optionmetrics"]
    assert om["report_only_crosstab_options"] and all(k.startswith("am_set_flag=") for k in om["report_only_crosstab_options"])


# ------------------------------------------------------------------ fallimenti sicuri
def test_fail_rate_unit_declared_wrong(tmp_path, cfg):
    fr = _frames()
    fr["z"]["rate"] = (fr["z"]["rate"].astype(float) / 100).map(repr)          # dati decimali
    c2 = json.loads(json.dumps(cfg))
    c2["optionmetrics"]["zero_curve"]["rate_unit"] = "percent"                    # dichiarata percentuale
    _fails(tmp_path, cfg, fr, "rate_unit", c2)


def test_rate_unit_verify_accepts_decimal_data(tmp_path, cfg):
    fr = _frames()
    fr["z"]["rate"] = (fr["z"]["rate"].astype(float) / 100).map(repr)
    recs, man = OM.process(*_write(tmp_path, fr), cfg)
    assert man["optionmetrics"]["zero_curve"]["rate_unit_used"] == "decimal"
    base = {r["optionid"]: r["sigma_mid"] for r in OM.process(OPT, FWD, ZERO, cfg)[0]}
    assert all(r["sigma_mid"] == pytest.approx(base[r["optionid"]], abs=1e-14) for r in recs if r["sigma_mid"])


def test_fail_rate_unit_ambiguous(tmp_path, cfg):
    fr = _frames()
    fr["z"]["rate"] = "0.5"                                                        # né 0.5% né 50% plausibili
    _fails(tmp_path, cfg, fr, "rate_unit")


def test_fail_undocumented_settlement_code(tmp_path, cfg):
    fr = _frames()
    fr["o"].loc[fr["o"].index[:5], "am_settlement"] = "2"
    _fails(tmp_path, cfg, fr, "C2_settlement_codes")


def test_fail_settlement_codes_inconsistent_with_cboe(tmp_path, cfg):
    fr = _frames()
    for k, col in (("o", "am_settlement"), ("f", "amsettlement")):
        fr[k][col] = fr[k][col].map({"0": "1", "1": "0"})                         # codifica invertita
    _fails(tmp_path, cfg, fr, "C5_cboe_consistency")


def test_fail_symbol_format_not_verifiable(tmp_path, cfg):
    fr = _frames()
    fr["o"]["symbol"] = "SPXW.XX" + fr["o"]["optionid"]
    _fails(tmp_path, cfg, fr, "C4_symbol_root")


def test_fail_curve_missing_for_sample_date(tmp_path, cfg):
    fr = _frames()
    fr["z"] = fr["z"][fr["z"].date != "2025-08-29"]
    _fails(tmp_path, cfg, fr, "C9_curve_coverage")


def test_fail_curve_too_short(tmp_path, cfg):
    fr = _frames()
    fr["z"] = fr["z"][fr["z"].days.astype(int) <= 60]
    _fails(tmp_path, cfg, fr, "C9_curve_coverage")


def test_fail_non_european_in_sample(tmp_path, cfg):
    fr = _frames()
    m = fr["o"].symbol.str.startswith("SPXW") & (fr["o"].exdate == "2025-08-29")
    fr["o"].loc[m, "exercise_style"] = "A"
    fr["f"].loc[fr["f"].expiration == "2025-08-29", "exercise_style"] = "A"
    _fails(tmp_path, cfg, fr, "C7_european")


def test_fail_forward_missing(tmp_path, cfg):
    fr = _frames()
    fr["f"] = fr["f"][fr["f"].amsettlement == "1"]                                # solo forward AM
    _fails(tmp_path, cfg, fr, "C10_forward_match")


def test_fail_prices_per_contract(tmp_path, cfg):
    fr = _frames()
    for col in ("best_bid", "best_offer"):
        fr["o"][col] = (fr["o"][col].astype(float) * 100).map(repr)
    _fails(tmp_path, cfg, fr, "P1_prices_per_unit")


def test_fail_disagreement_with_optionmetrics_iv(tmp_path, cfg):
    fr = _frames()
    fr["o"]["impl_volatility"] = (fr["o"]["impl_volatility"].astype(float) + 0.05).map(repr)
    _fails(tmp_path, cfg, fr, "P3_om_iv_agreement")


def test_fail_empty_sample(tmp_path, cfg):
    fr = _frames()
    fr["o"]["secid"] = "1"
    fr["f"]["secid"] = "1"
    _fails(tmp_path, cfg, fr, "C6_sample_nonempty")


# ------------------------------------------------------------------ CLI
def test_cli_research_synthetic_ok(tmp_path, capsys):
    rc = cli.main(["optionmetrics", "--synthetic", "spx_aug2025", "--config", str(CFG), "--out", str(tmp_path)])
    out = json.loads(capsys.readouterr().out)
    assert rc == 0 and out["status"] == "OK" and out["n_ok_mid"] == out["n_selected"] > 0
    assert all(v == "pass" for v in out["checks"].values())


def test_cli_research_fail_safe_exit_code(tmp_path, capsys):
    fr = _frames()
    fr["z"]["rate"] = "0.5"
    p = _write(tmp_path, fr)
    rc = cli.main(["optionmetrics", "--options", str(p[0]), "--forward", str(p[1]), "--zero", str(p[2]),
                   "--config", str(CFG), "--out", str(tmp_path / "o")])
    out = json.loads(capsys.readouterr().out)
    assert rc == 2 and out["status"] == "CHECKS_FAILED" and "nessuna IV" in out["message"]
    assert out["failed_checks"] and all(f["hint"] for f in out["failed_checks"])
    assert not (tmp_path / "o" / "t1_iv_optionmetrics.csv").exists()


def test_cli_input_errors_exit_3(tmp_path, capsys):
    rc = cli.main(["optionmetrics", "--options", str(tmp_path / "manca.csv"), "--forward", str(FWD), "--zero", str(ZERO),
                   "--config", str(CFG), "--out", str(tmp_path / "o")])
    out = json.loads(capsys.readouterr().out)
    assert rc == 3 and out["status"] == "INPUT_ERROR" and out["missing_files"]
    fr = _frames()
    fr["o"] = fr["o"].drop(columns=["am_settlement"])
    p = _write(tmp_path, fr)
    rc = cli.main(["optionmetrics", "--options", str(p[0]), "--forward", str(p[1]), "--zero", str(p[2]),
                   "--config", str(CFG), "--out", str(tmp_path / "o")])
    out = json.loads(capsys.readouterr().out)
    assert rc == 3 and "am_settlement" in out["message"]


def test_cli_output_has_no_row_level_data(tmp_path, capsys):
    cli.main(["optionmetrics", "--synthetic", "spx_aug2025", "--config", str(CFG), "--out", str(tmp_path)])
    text = capsys.readouterr().out
    oids = [r["optionid"] for r in csv.DictReader(open(OPT, encoding="utf-8"))]
    assert not any(o in text for o in oids)                          # nessun identificativo di contratto stampato
    assert "best_bid" not in text and "SPXW 25" not in text


def test_early_close_expiry_uses_nyse_close(tmp_path, cfg):
    fr = _frames()
    for k, col in (("o", "exdate"), ("f", "expiration")):
        fr[k].loc[fr[k][col] == "2025-11-21", col] = "2025-11-28"
    fr["o"]["symbol"] = fr["o"]["symbol"].str.replace(" 251121", " 251128", regex=False)
    c2 = json.loads(json.dumps(cfg))
    c2["optionmetrics"]["strict"]["enabled"] = False          # prezzi sintetici non ricalcolati per la nuova scadenza
    c2["optionmetrics"]["sample"]["dte_max"] = 120            # 28/11 è a 91 giorni dal 29/8: fuori dalla finestra di ricerca
    recs, _ = OM.process(*_write(tmp_path, fr), c2)
    nov = [r for r in recs if r["exdate"] == "2025-11-28"]
    assert nov and all(r["expiry"].endswith("T18:00:00+00:00") and "EARLY_CLOSE_EXPIRY" in r["flags"] for r in nov)


def test_early_close_observation_is_blocked(tmp_path, cfg):
    c2 = json.loads(json.dumps(cfg))
    c2["optionmetrics"]["early_close"] = {"2025-08-01": "13:00"}
    c2["optionmetrics"]["strict"]["enabled"] = False
    recs, _ = OM.process(OPT, FWD, ZERO, c2)
    d1 = [r for r in recs if r["obs_date"] == "2025-08-01"]
    assert d1 and all("EARLY_CLOSE_OBSERVATION" in r["flags"] and r["blocking"] for r in d1)


def test_no_sample_expiry_hits_a_2025_early_close(cfg):
    """Con osservazioni 1-29/8 e 7-90 giorni le scadenze vanno dall'8/8 al 27/11/2025: nessuna chiusura anticipata."""
    from datetime import date, timedelta
    c = OM.om_config(cfg)
    lo, hi = date(2025, 8, 1) + timedelta(days=7), date(2025, 8, 29) + timedelta(days=90)
    assert (lo, hi) == (date(2025, 8, 8), date(2025, 11, 27))
    assert not [d for d in c["early_close"] if lo <= date.fromisoformat(d) <= hi]
