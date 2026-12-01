"""Test della pipeline dati di mercato (fixture sintetiche etichettate; nessun dato di mercato reale)."""
import json
import math
from pathlib import Path

import pytest

from t1_system.engine.api import implied_volatility
from t1_system.market.adapters import CSVAdapter, ProviderNotConfigured, SyntheticChainAdapter, TemplateProviderAdapter
from t1_system.market.forward import forward_parity
from t1_system.market.pipeline import export, load_config, run

FIX = Path(__file__).resolve().parents[1] / "market" / "fixtures"


@pytest.fixture(scope="module")
def cfg():
    return load_config()


def test_exact_mid_recovers_true_sigma():
    """Prezzo esatto (non arrotondato al tick) -> sigma vera entro 1e-12 relativo, per call e put, tutte le scadenze."""
    ad = SyntheticChainAdapter()
    for q in ad.fetch():
        T = q.T
        F = q.spot * math.exp((q.rate - q.dividend_yield) * T)
        D = math.exp(-q.rate * T)
        r = implied_volatility(q.option_type, q.extra["mid_exact"], F, q.strike, T, D)
        if r.status == "OK" and r.itm_amplification < 1e3:
            assert abs(r.sigma - q.extra["sigma_true"]) <= 1e-12 * q.extra["sigma_true"] * max(1, r.itm_amplification), q.instrument_id


def test_true_sigma_inside_bid_ask_interval(cfg):
    recs, _ = run(SyntheticChainAdapter().fetch(), cfg)
    sel = [r for r in recs if r["selected"] and r.get("sigma_bid") is not None and r.get("sigma_ask") is not None]
    assert len(sel) > 40
    assert all(r["sigma_bid"] <= r["sigma_true"] <= r["sigma_ask"] for r in sel)


def test_otm_selection(cfg):
    recs, _ = run(SyntheticChainAdapter().fetch(), cfg)
    for r in recs:
        if r["selected"] and r["forward"]:
            assert (r["option_type"] == "call") == (r["strike"] >= r["forward"]) or "ITM_QUOTE" in r["flags"]
    assert any("NOT_SELECTED_ITM_LEG" in r["flags"] for r in recs)


EXPECTED = {
    "crossed": "CROSSED_QUOTE", "missing_strike": "MISSING_FIELD", "american": "MODEL_INCOMPATIBLE",
    "unknown_exercise": "MODEL_INCOMPATIBLE", "expired": "EXPIRED", "zero_bid": "ZERO_BID",
    "below_intrinsic": "BELOW_INTRINSIC", "deep_itm_no_time_value": "BELOW_INTRINSIC",
    "wrong_currency": "CURRENCY_MISMATCH", "negative_price": "NEGATIVE_PRICE", "wide_spread": "WIDE_SPREAD",
}


def test_adverse_scenarios_flagged(cfg):
    recs, man = run(SyntheticChainAdapter(adverse=True).fetch(), cfg)
    by = {r["scenario"]: r for r in recs if r.get("scenario") not in (None, "regular")}
    assert set(by) == set(EXPECTED)
    for sc, flag in EXPECTED.items():
        assert flag in by[sc]["flags"].split(";"), (sc, by[sc]["flags"])
    for sc in ("crossed", "missing_strike", "american", "unknown_exercise", "expired", "wrong_currency",
               "negative_price", "below_intrinsic", "deep_itm_no_time_value"):
        assert by[sc]["blocking"] and by[sc].get("sigma_mid") is None, sc
    assert by["zero_bid"]["status_bid"] == "ZERO_BID_LOWER_BOUND"


def test_non_european_override_is_flagged(cfg):
    cfg2 = dict(cfg, allow_non_european_as_european=True)
    recs, _ = run(SyntheticChainAdapter(adverse=True).fetch(), cfg2)
    am = [r for r in recs if r.get("scenario") == "american"][0]
    assert "EXERCISE_OVERRIDE" in am["flags"] and "MODEL_INCOMPATIBLE" not in am["flags"]


def test_parity_forward_close_to_carry():
    qs = [q for q in SyntheticChainAdapter(rel_half_spread=0.0, tick=1e-8).fetch() if q.T > 0.2]
    g = [q for q in qs if q.expiry == qs[0].expiry]
    T = g[0].T
    D = math.exp(-g[0].rate * T)
    F, info = forward_parity(g, D)
    F_carry = g[0].spot * math.exp((g[0].rate - g[0].dividend_yield) * T)
    assert abs(F - F_carry) / F_carry < 1e-6 and info["pairs"] >= 5


def test_csv_adapter_fixtures(cfg):
    ad = CSVAdapter(FIX / "synthetic_chain.csv")
    qs = ad.fetch()
    assert len(qs) == 110 and not ad.parse_errors
    recs, man = run(qs, cfg)
    assert man["status_counts"]["mid"].get("OK", 0) > 40


def test_csv_parse_errors_are_reported_not_hidden(cfg):
    ad = CSVAdapter(FIX / "malformed.csv")
    qs = ad.fetch()
    assert len(qs) == 1 and len(ad.parse_errors) == 2
    recs, _ = run(qs, cfg)
    assert "ASSUMED_UTC" in recs[0]["flags"]


def test_adverse_csv_fixture(cfg):
    recs, _ = run(CSVAdapter(FIX / "adverse_chain.csv").fetch(), cfg)
    assert sum(r["blocking"] for r in recs) >= 8


def test_export_manifest(tmp_path, cfg):
    recs, man = run(SyntheticChainAdapter(adverse=True).fetch(), cfg)
    out = export(recs, man, tmp_path)
    m = json.loads((out / "t1_iv_manifest.json").read_text())
    assert m["engine_version"] and len(m["input_sha256"]) == 64 and set(m["outputs"]) == {"t1_iv.csv", "t1_iv.json"}
    assert (out / "t1_iv.parquet").exists()
    # riproducibilità: stesso input -> stessa impronta
    _, man2 = run(SyntheticChainAdapter(adverse=True).fetch(), cfg)
    assert man2["input_sha256"] == man["input_sha256"]


def test_template_provider_not_configured():
    with pytest.raises(ProviderNotConfigured):
        TemplateProviderAdapter().fetch(underlying="X")
