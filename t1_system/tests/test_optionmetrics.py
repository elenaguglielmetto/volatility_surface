"""Test dell'adapter OptionMetrics IvyDB US (esportazioni WRDS). SOLO fixture sintetiche: nessun dato reale.

Le fixture (t1_system/market/fixtures/optionmetrics/) hanno esattamente le colonne verificate in WRDS; truth.csv dà la
sigma vera e i flag attesi. Le semantiche non verificate sono quelle della configurazione di default (DA CONFERMARE).
"""
import csv
import json
import math
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from t1_system import __main__ as cli
from t1_system.market import optionmetrics as OM
from t1_system.market.pipeline import load_config

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "t1_system/market/fixtures/optionmetrics"
CFG_PATH = ROOT / "t1_system/configs/optionmetrics_default.toml"
OPT, FWD, ZERO = FIX / "option_prices.csv", FIX / "forward_price.csv", FIX / "zero_curve.csv"


@pytest.fixture(scope="module")
def cfg():
    return load_config(CFG_PATH)


@pytest.fixture(scope="module")
def result(cfg):
    return OM.process(OPT, FWD, ZERO, cfg)


@pytest.fixture(scope="module")
def truth():
    return {r["optionid"]: r for r in csv.DictReader(open(FIX / "truth.csv", encoding="utf-8"))}


def by_id(records):
    return {r["optionid"]: r for r in records}


# ------------------------------------------------------------------ fixture: formato esatto
def test_fixture_columns_are_exactly_the_verified_wrds_fields():
    for path, kind in ((OPT, "options"), (FWD, "forward"), (ZERO, "zero")):
        assert next(csv.reader(open(path, encoding="utf-8"))) == OM.TABLE_FIELDS[kind]


def test_default_config_mapping_matches_code_defaults(cfg):
    c = OM.om_config(cfg)
    assert c["columns"] == OM.DEFAULTS["columns"]
    assert c["strike_divisor"] == 1000.0 and cfg["forward_mode"] == "given"


# ------------------------------------------------------------------ unità elementari
@pytest.mark.parametrize("s", ["2026-03-02", "20260302", "02MAR2026", "2026-03-02 00:00:00"])
def test_parse_date_formats(s):
    assert OM.parse_date(s, OM.DEFAULTS["date_formats"]) == date(2026, 3, 2)


def test_parse_date_rejects_garbage():
    with pytest.raises(ValueError):
        OM.parse_date("2026-13-45", OM.DEFAULTS["date_formats"])


@pytest.mark.parametrize("vals,exp", [
    ([("am_settlement", "1"), ("am_set_flag", "1.0")], ("AM", None)),
    ([("am_settlement", "0"), ("am_set_flag", "")], ("PM", None)),
    ([("am_settlement", "1"), ("am_set_flag", "0")], (None, "SETTLEMENT_CONFLICT")),
    ([("am_settlement", ""), ("am_set_flag", None)], (None, "SETTLEMENT_UNKNOWN")),
    ([("am_settlement", "X")], (None, "SETTLEMENT_UNKNOWN")),
])
def test_parse_settlement(vals, exp):
    assert OM.parse_settlement(vals, OM.DEFAULTS["settlement"])[:2] == exp


def test_parse_exercise():
    e = OM.DEFAULTS["exercise"]
    assert [OM.parse_exercise(v, e) for v in ("E", "e", "A", "", "Q")] == ["european", "european", "american", None, None]


def _curves(rows, **zc):
    c = OM.om_config({"optionmetrics": {"zero_curve": zc}} if zc else {})
    errs = []
    return OM.ZeroCurves(rows, c, errs), errs


def test_zero_curve_linear_interpolation_and_ends():
    rows = [dict(date="2026-03-02", days=d, rate=r) for d, r in (("10", "2.0"), ("30", "4.0"), ("100", "5.0"))]
    zc, _ = _curves(rows)
    d = date(2026, 3, 2)
    assert zc.rate(d, 20)[0] == pytest.approx(0.03, abs=1e-15)
    assert zc.rate(d, 30) == (pytest.approx(0.04), None)
    assert zc.rate(d, 65)[0] == pytest.approx(0.045, abs=1e-15)
    assert zc.rate(d, 5) == (pytest.approx(0.02), "CURVE_EXTRAPOLATED_SHORT")
    assert zc.rate(d, 101) == (None, "CURVE_OUT_OF_RANGE")
    assert zc.rate(date(2026, 3, 3), 20) == (None, "CURVE_MISSING_DATE")
    zf, _ = _curves(rows, short_end="forbid", long_end="flat")
    assert zf.rate(d, 5) == (None, "CURVE_OUT_OF_RANGE") and zf.rate(d, 500) == (pytest.approx(0.05), "CURVE_EXTRAPOLATED_LONG")


@pytest.mark.parametrize("rows,reason", [
    ([("10", "2.0"), ("10", "2.1")], "duplicato"),
    ([("0", "2.0"), ("10", "2.1")], "intero positivo"),
    ([("7.5", "2.0")], "intero positivo"),
    ([("10", "40.0")], "fuori da"),                          # 40% -> fuori da rate_bounds
])
def test_zero_curve_strict_validation(rows, reason):
    zc, _ = _curves([dict(date="2026-03-02", days=d, rate=r) for d, r in rows], rate_unit="percent",
                    expected_rate_range_decimal=None)
    assert zc.rate(date(2026, 3, 2), 10)[1] == "CURVE_INVALID"
    assert reason in zc.report()["invalid"][0]["reason"]


def test_rate_unit_declared_decimal_incompatible_with_percent_data_fails_safe():
    rows = list(csv.DictReader(open(ZERO, encoding="utf-8")))
    with pytest.raises(OM.ConventionCheckFailed, match="incompatibile"):
        _curves(rows, rate_unit="decimal")                   # 3.9 letto come 390%: fuori dall'intervallo atteso


def test_rate_unit_verify_resolves_only_when_unambiguous():
    pct = [dict(date="2026-03-02", days=d, rate=r) for d, r in (("30", "4.00"), ("730", "4.25"))]
    dec = [dict(date="2026-03-02", days=d, rate=r) for d, r in (("30", "0.0400"), ("730", "0.0425"))]
    assert _curves(pct)[0].unit == "percent" and _curves(dec)[0].unit == "decimal"
    with pytest.raises(OM.ConventionCheckFailed, match="non determinabile"):
        _curves([dict(date="2026-03-02", days="30", rate="0.5")])   # 0.5% e 50%: nessuna lettura plausibile
    with pytest.raises(OM.OptionMetricsSchemaError):
        _curves(pct, expected_rate_range_decimal=[0.001, 0.5])       # letture non disgiunte: 'verify' rifiutato


@pytest.mark.parametrize("over", [
    {"zero_curve": {"rate_unit": "bps"}}, {"zero_curve": {"interpolation": "cubic"}}, {"saturday_expiry": "monday"},
    {"forward_source": "spot"}, {"timezone": "Mars/Olympus"}, {"strike_divisor": 0},
])
def test_invalid_config_is_rejected(over):
    with pytest.raises(Exception):
        OM.om_config({"optionmetrics": over})


def test_missing_required_column_raises(tmp_path, cfg):
    df = pd.read_csv(OPT, dtype=str, keep_default_na=False).drop(columns=["best_offer"])
    p = tmp_path / "opt.csv"
    df.to_csv(p, index=False)
    with pytest.raises(OM.OptionMetricsSchemaError, match="best_offer"):
        OM.OptionMetricsAdapter(p, FWD, ZERO, cfg).fetch()


def test_forward_mode_must_be_given(cfg):
    with pytest.raises(OM.OptionMetricsSchemaError):
        OM.process(OPT, FWD, ZERO, dict(cfg, forward_mode="parity"))


# ------------------------------------------------------------------ end-to-end sulle fixture
def test_end_to_end_recovers_true_sigma(result, truth):
    recs = by_id(result[0])
    checked = 0
    for oid, t in truth.items():
        if t["sigma_true"] and recs[oid]["selected"]:
            r = recs[oid]
            assert r["status_mid"] == "OK", (t["scenario"], r["flags"])
            assert r["sigma_mid"] == pytest.approx(float(t["sigma_true"]), abs=1e-12)
            assert r["sigma_bid"] < r["sigma_mid"] < r["sigma_ask"]                 # intervallo denaro/lettera
            checked += 1
    assert checked >= 25


def test_end_to_end_expected_flags(result, truth):
    recs = by_id(result[0])
    for oid, t in truth.items():
        if t["scenario"] == "bad_date":
            assert oid not in recs
            continue
        fl = set(recs[oid]["flags"].split(";"))
        for f in filter(None, t["expected_flags"].split(";")):
            assert f in fl, (t["scenario"], f, fl)
        if t["scenario"] not in ("regular", "saturday_expiry", "zero_bid", "nonstandard_contract_size", "am_set_flag_disagrees",
                                 "om_iv_sentinel", "forward_mismatch_option_table", "div_convention_mismatch"):
            assert recs[oid]["blocking"], t["scenario"]


def test_parse_errors_reported_not_hidden(result):
    pe = result[1]["parse_errors"]
    assert len(pe) == 1 and pe[0]["table"] == "options" and "2026-13-45" in pe[0]["error"]


def test_strike_divided_by_1000(result):
    for r in result[0]:
        if r["strike_price_raw"] is not None:
            assert r["strike"] == r["strike_price_raw"] / 1000


def test_am_and_pm_same_exdate_use_their_own_forward(result):
    recs = [r for r in result[0] if r["exdate"] == "2026-03-20" and not r["blocking"]]
    fw = {s: {r["forward"] for r in recs if r["settlement_ampm"] == s} for s in ("AM", "PM")}
    assert len(fw["AM"]) == 1 and len(fw["PM"]) == 1 and fw["AM"] != fw["PM"]
    tab = pd.read_csv(FWD, dtype=str)
    tab = tab[tab.expiration == "2026-03-20"]
    exp = {("AM" if a == "1" else "PM"): float(f) for a, f in zip(tab.amsettlement, tab.forwardprice)}
    assert fw["AM"] == {exp["AM"]} and fw["PM"] == {exp["PM"]}
    am_exp = {r["expiry"] for r in recs if r["settlement_ampm"] == "AM"}
    pm_exp = {r["expiry"] for r in recs if r["settlement_ampm"] == "PM"}
    assert am_exp == {"2026-03-20T13:30:00+00:00"} and pm_exp == {"2026-03-20T20:00:00+00:00"}   # EDT dal 8/3


def test_pm_options_never_take_am_forward(tmp_path, cfg):
    tab = pd.read_csv(FWD, dtype=str, keep_default_na=False)
    tab = tab[~((tab.expiration == "2026-03-20") & (tab.amsettlement == "0"))]          # tolgo il forward PM
    p = tmp_path / "fwd.csv"
    tab.to_csv(p, index=False)
    recs, _ = OM.process(OPT, p, ZERO, cfg)
    pm = [r for r in recs if r["exdate"] == "2026-03-20" and r["settlement_ampm"] == "PM"]
    am = [r for r in recs if r["exdate"] == "2026-03-20" and r["settlement_ampm"] == "AM"]
    assert pm and all("FORWARD_NOT_MATCHED" in r["flags"] and r["blocking"] and r["forward"] is None for r in pm)
    assert am and all(not r["blocking"] for r in am if r["selected"])


def test_quote_time_and_discount_conventions(result):
    r = next(x for x in result[0] if x["exdate"] == "2026-06-19" and x["settlement_ampm"] == "AM" and not x["blocking"])
    assert r["quote_time"] == "2026-03-02T20:59:00+00:00"                                # 15:59 EST (manuale p. 19)
    assert r["discount_factor"] == pytest.approx(math.exp(-r["zero_rate"] * r["T"]), rel=1e-15)
    t_days = r["T"] * 365
    assert 91 < t_days < 182
    w = (t_days - 91) / (182 - 91)
    assert r["zero_rate"] == pytest.approx((4.10 + w * 0.05) / 100, abs=1e-15)


def test_case_insensitive_headers_and_custom_mapping(tmp_path, cfg, result):
    df = pd.read_csv(OPT, dtype=str, keep_default_na=False)
    df.columns = [c.upper() for c in df.columns]
    df = df.rename(columns={"BEST_OFFER": "ASK_PRICE"})
    p = tmp_path / "opt.csv"
    df.to_csv(p, index=False)
    c2 = json.loads(json.dumps(cfg))
    c2["optionmetrics"]["columns"]["options"]["best_offer"] = "ask_price"
    recs, _ = OM.process(p, FWD, ZERO, c2)
    a, b = by_id(recs), by_id(result[0])
    assert set(a) == set(b)
    assert all(a[k]["sigma_mid"] == b[k]["sigma_mid"] and a[k]["flags"] == b[k]["flags"] for k in a)


def test_tab_delimited_and_parquet_inputs(tmp_path, cfg, result):
    base = by_id(result[0])
    for kind, writer in (("txt", lambda df, p: df.to_csv(p, sep="\t", index=False)),
                         ("parquet", lambda df, p: df.to_parquet(p, index=False))):
        paths = []
        for src in (OPT, FWD, ZERO):
            df = pd.read_csv(src, dtype=str, keep_default_na=False)
            p = tmp_path / f"{src.stem}.{kind}"
            writer(df, p)
            paths.append(p)
        recs, _ = OM.process(*paths, cfg)
        got = by_id(recs)
        assert all(got[k]["sigma_mid"] == base[k]["sigma_mid"] for k in base)


def test_saturday_expiry_policies(cfg):
    def sat(rule):
        c2 = json.loads(json.dumps(cfg))
        c2["optionmetrics"]["saturday_expiry"] = rule
        return [r for r in OM.process(OPT, FWD, ZERO, c2)[0] if r["exdate"] == "2026-03-21"]
    keep, rej = sat("keep"), sat("reject")
    assert all("SATURDAY_EXPIRY_KEPT" in r["flags"] and r["expiry"].startswith("2026-03-21") for r in keep)
    assert all("SATURDAY_EXPIRY_REJECTED" in r["flags"] and r["blocking"] for r in rej)


def test_forward_fallback_to_option_table_is_flagged(cfg):
    c2 = json.loads(json.dumps(cfg))
    c2["optionmetrics"]["forward_source"] = "forward_table_then_option_table"
    recs = by_id(OM.process(OPT, FWD, ZERO, c2)[0])
    r = next(r for r in recs.values() if r["exdate"] == "2026-03-13")
    assert "FORWARD_FROM_OPTION_TABLE" in r["flags"] and r["forward"] is not None


def test_om_iv_comparison_annotated(result, truth):
    reg_ids = {k for k, t in truth.items() if t["sigma_true"]}           # i casi avversi hanno IV OM fittizia 0.2
    regular = [r for r in result[0] if r["optionid"] in reg_ids and r["sigma_mid"] is not None]
    assert regular and all(abs(r["om_iv_diff_mid"]) < 1e-12 for r in regular)   # sintetico: IV OM = sigma vera


def test_export_and_manifest(tmp_path, cfg):
    recs, man = OM.process(OPT, FWD, ZERO, cfg, out_dir=tmp_path)
    for f in ("t1_iv_optionmetrics.csv", "t1_iv_optionmetrics.json", "t1_iv_optionmetrics.parquet",
              "t1_iv_optionmetrics_manifest.json"):
        assert (tmp_path / f).exists()
    m = json.loads((tmp_path / "t1_iv_optionmetrics_manifest.json").read_text())
    om = m["optionmetrics"]
    assert set(om["files"]) == {"options", "forward", "zero"} and all(len(v["sha256"]) == 64 for v in om["files"].values())
    assert om["zero_curve"]["n_dates_invalid"] == 1 and om["forward"]["n_keys_ambiguous"] == 1
    assert "non verificate" in om["semantics_status"] and om["checks_pre"] and om["checks_post"]


def test_cli_optionmetrics_synthetic(tmp_path, capsys):
    assert cli.main(["optionmetrics", "--synthetic", "--out", str(tmp_path)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["n_quotes"] == 74 and out["parse_errors"] == 1 and out["n_ok_mid"] >= 25
    assert set(out) <= {"status", "output_dir", "n_quotes", "n_selected", "n_blocking", "n_ok_mid", "status_mid",
                        "flag_counts", "parse_errors", "rate_unit_used", "input_rows", "sample_exclusions", "checks",
                        "controls"}                                              # solo aggregati, nessuna riga di dati
    assert (tmp_path / "t1_iv_optionmetrics_manifest.json").exists()


def test_existing_generic_pipeline_unchanged_by_adapter_hooks():
    from t1_system.market.adapters import SyntheticChainAdapter
    from t1_system.market.pipeline import run
    recs, _ = run(SyntheticChainAdapter().fetch(), load_config())
    assert all(r["status_mid"] in ("OK", "NOT_COMPUTED") for r in recs)
