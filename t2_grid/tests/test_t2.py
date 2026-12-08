"""Test T2 con riferimenti indipendenti (mpmath ad alta precisione, formule chiuse, verità sintetica nota)."""
import math
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from t2_grid import arbitrage, coordinates as C, forward as FW
from t2_grid.grid import GridSpec, build_smiles, grid_values
from t2_grid.pipeline import run
from t2_grid.smile import Smile, iv_from_normalized_call, normalized_call
from t2_grid.synthetic import SSVI, Market, black_call_put, chain

mp.mp.dps = 40


# ---------------------------------------------------------------- coordinate
@pytest.mark.parametrize("k,s,T", [(-0.3, 0.25, 0.05), (0.0, 0.15, 0.25), (0.08, 0.12, 0.02), (-0.01, 0.4, 1.0)])
def test_delta_matches_mpmath(k, s, T):
    sq = mp.mpf(s) * mp.sqrt(T)
    ref = mp.ncdf(-mp.mpf(k) / sq + sq / 2)
    assert abs(C.call_delta(k, s, T) - float(ref)) <= 1e-15


@pytest.mark.parametrize("delta,s,T", [(0.015, 0.1, 7 / 365), (0.5, 0.2, 0.25), (0.985, 0.3, 90 / 365), (0.25, 0.15, 1.0)])
def test_k_from_delta_inverts_delta(delta, s, T):
    """Remark 2.1 di M2023: (delta, sigma) -> k e ritorno; riferimento mpmath."""
    k = C.k_from_delta(delta, s, T)
    sq = mp.mpf(s) * mp.sqrt(T)
    assert abs(float(mp.ncdf(-mp.mpf(k) / sq + sq / 2)) - delta) < 1e-14


def test_reference_grid_mm2023():
    d = C.reference_delta_grid()
    assert d.size == 17 and d[0] == 0.015 and d[-1] == 0.985
    k = C.reference_k_grid(0.25, d, 0.1)
    assert np.all(np.diff(k) < 0)                     # delta crescente <=> k decrescente (d1 decrescente in k)
    # "triangolare": l'ampiezza in k cresce con la scadenza [MM2023 §3.1.1]
    assert np.ptp(C.reference_k_grid(90 / 365, d)) > np.ptp(C.reference_k_grid(7 / 365, d))


def test_monotonicity_detects_violation():
    T = 0.1
    k = np.linspace(-0.2, 0.2, 21)
    good = 0.2 - 0.3 * k + 0.5 * k * k
    assert C.monotonicity_report(k, good, T)["d1_decreasing"]
    bad = 0.2 + 5.0 * np.maximum(k, 0)                 # ala destra troppo ripida: d1 cresce per k grande
    assert not C.monotonicity_report(k, bad, T)["d1_decreasing"]


def test_k_of_delta_on_smile_roundtrip():
    s = SSVI()
    T = 30 / 365
    sm = lambda kk: float(s.sigma(kk, T))
    for dl in (0.1, 0.25, 0.5, 0.75, 0.9):
        k = C.k_of_delta_on_smile(dl, sm, -0.5, 0.3, T)
        assert abs(float(C.call_delta(k, sm(k), T)) - dl) < 1e-12
    assert math.isnan(C.k_of_delta_on_smile(0.999999, sm, -0.05, 0.05, T))   # fuori immagine: nessuna estrapolazione


# ---------------------------------------------------------------- forward
def _pairs(F, D, T, Ks, sig=0.2, noise=None):
    Cb, Ca, Pb, Pa = [], [], [], []
    for K in Ks:
        c, p = black_call_put(F, K, T, sig, D)
        hc, hp = (noise(c), noise(p)) if noise else (0.0, 0.0)
        Cb.append(c - hc); Ca.append(c + hc); Pb.append(p - hp); Pa.append(p + hp)
    return np.array(Ks, float), np.array(Cb), np.array(Ca), np.array(Pb), np.array(Pa)


@pytest.mark.parametrize("method", FW.METHODS)
def test_parity_recovers_forward_exact_prices(method):
    F, D, T = 6431.7, 0.9912, 0.1
    K = np.arange(6200, 6700, 25.0)
    est = FW.estimate(*_pairs(F, D, T, K), D, method=method)
    assert abs(est["F"] / F - 1) < 1e-12
    if method == "ols_regression":
        assert abs(est["D_estimated"] / D - 1) < 1e-10


def test_parity_interval_contains_true_forward_with_spreads():
    F, D, T = 6431.7, 0.9912, 0.1
    K = np.arange(6200, 6700, 25.0)
    est = FW.estimate(*_pairs(F, D, T, K, noise=lambda p: 0.05 + 0.01 * p), D, method="interval")
    lo, hi = est["interval"]
    assert est["feasible"] and lo <= F <= hi


def test_median_method_is_t1_code_unchanged():
    """Il metodo di T1 è riusato tale e quale: stessa stima della funzione T1 su oggetti equivalenti."""
    from types import SimpleNamespace
    from t1_system.market.forward import forward_parity
    F, D, T = 6431.7, 0.9912, 0.1
    K, Cb, Ca, Pb, Pa = _pairs(F, D, T, np.arange(6200, 6700, 25.0), noise=lambda p: 0.1)
    g = [SimpleNamespace(strike=k, option_type=t, bid=b, ask=a, exercise_style="european")
         for k, cb, ca, pb, pa in zip(K, Cb, Ca, Pb, Pa) for t, b, a in (("call", cb, ca), ("put", pb, pa))]
    assert FW.estimate(K, Cb, Ca, Pb, Pa, D)["F"] == forward_parity(g, D)[0]


# ---------------------------------------------------------------- smile
@pytest.mark.parametrize("method", ["linear_iv", "linear_w", "cubic_iv", "pchip_price"])
def test_smile_reproduces_nodes_and_no_extrapolation(method):
    T = 30 / 365
    k = np.linspace(-0.2, 0.1, 13)
    s = SSVI().sigma(k, T)
    sm = Smile(k, s, T, method)
    assert np.max(np.abs(sm(k) - s)) < 1e-10
    assert math.isnan(sm(-0.21)) and math.isnan(sm(0.11))


def test_iv_from_normalized_call_matches_mpmath():
    for k, s, T in [(-0.2, 0.3, 0.05), (0.05, 0.12, 0.2), (0.0, 0.18, 0.1)]:
        c = normalized_call(k, s, T)
        assert abs(iv_from_normalized_call(c, k, T) - s) < 1e-12


# ---------------------------------------------------------------- griglia
def test_flat_surface_grid_is_exact():
    """Black-Scholes piatto: varianza totale lineare in T a k fisso -> l'interpolazione è esatta."""
    sig = 0.2
    slices = [dict(T=d / 365, k=list(np.linspace(-0.5, 0.3, 30)), sigma=[sig] * 30) for d in (7, 20, 45, 90)]
    rows = grid_values(build_smiles(slices, "linear_iv"), GridSpec(tau_days=(3, 7, 14, 30, 60, 90)))
    ok = [r for r in rows if np.isfinite(r["sigma"])]
    assert len(ok) > 60 and max(abs(r["sigma"] - sig) for r in ok) < 1e-14
    assert not [r for r in rows if r["status"] == "BEYOND_LAST_MATURITY"]


def test_grid_beyond_last_maturity_is_empty():
    slices = [dict(T=d / 365, k=[-0.2, 0.0, 0.1], sigma=[0.2, 0.18, 0.19]) for d in (7, 30)]
    rows = grid_values(build_smiles(slices, "linear_iv"), GridSpec(tau_days=(60,), coordinate="k", k_nodes=(0.0,)))
    assert rows[0]["status"] == "BEYOND_LAST_MATURITY" and math.isnan(rows[0]["sigma"])


def test_time_interpolation_preserves_calendar_monotonicity():
    """GJ2014 Lemma 2.1: w(k,.) non decrescente. Se le scadenze osservate lo sono, i nodi interpolati pure."""
    s = SSVI()
    slices = [dict(T=d / 365, k=list(np.linspace(-0.4, 0.2, 61)), sigma=list(s.sigma(np.linspace(-0.4, 0.2, 61), d / 365)))
              for d in (7, 21, 49, 90)]
    spec = GridSpec(tau_days=tuple(range(7, 91)), coordinate="k", k_nodes=tuple(np.linspace(-0.3, 0.15, 10)))
    rows = grid_values(build_smiles(slices, "linear_iv"), spec)
    by_k = {}
    for r in rows:
        by_k.setdefault(r["node"], []).append((r["tau"], r["w"]))
    for v in by_k.values():
        w = np.array([x[1] for x in sorted(v)])
        assert np.all(np.diff(w[np.isfinite(w)]) >= -1e-15)


# ---------------------------------------------------------------- arbitraggio
def test_arbitrage_check_clean_and_detects_violations():
    s = SSVI()
    T, m, c = [], [], []
    for d in (14, 30, 60):
        for k in np.linspace(-0.3, 0.1, 15):
            T.append(d / 365); m.append(math.exp(k)); c.append(normalized_call(k, float(s.sigma(k, d / 365)), d / 365))
    assert arbitrage.check(T, m, c)["arbitrage_free"]
    c_bad = list(c)
    c_bad[7] += 0.01                                     # rompe la convessità in strike (butterfly)
    assert arbitrage.check(T, m, c_bad)["butterfly_violations"] > 0
    c_cal = list(c)
    c_cal[15 + 7] = c[7] - 1e-4                          # 30 giorni più economica di 14 giorni a pari strike: calendario
    assert arbitrage.check(T, m, c_cal)["spread_violations"] > 0


# ---------------------------------------------------------------- pipeline
def test_pipeline_end_to_end_synthetic():
    s, mk = SSVI(), Market(days=(7, 14, 30, 60, 90))
    obs, grid, diag = run(chain(s, mk, noisy=False), GridSpec())
    assert max(abs(o["sigma"] - o["sigma_true"]) for o in obs) < 1e-12
    ok = [r for r in grid if np.isfinite(r["sigma"])]
    assert len(ok) == len(grid) and all(g["arbitrage_free"] for g in diag["grid_checks"])
    on = [r for r in ok if r["status"] == "OK_ON_MATURITY"]
    # sulle scadenze osservate resta solo l'errore dell'interpolazione lineare in k (strike ogni 5 punti)
    assert max(abs(r["sigma"] - float(s.sigma(r["k"], r["tau"]))) for r in on) < 2e-5   # E2: 1.0e-5 a 7 giorni
    # tra scadenze distanti 30 giorni l'errore dell'interpolazione temporale è più grande (misurato nel benchmark)
    assert max(abs(r["sigma"] - float(s.sigma(r["k"], r["tau"]))) for r in ok) < 5e-3


def test_pipeline_parity_path_recovers_forward():
    s, mk = SSVI(), Market(days=(7, 30, 90))
    _, _, diag = run(chain(s, mk, noisy=False), GridSpec(), forward_mode="parity", check_grid=False)
    assert max(abs(x["F"] / mk.F(x["T"]) - 1) for x in diag["slices"]) < 1e-12


# ---------------------------------------------------------------- assistente (strumento e citazioni)
def test_assistant_tool_matches_library_and_rejects_bad_requests():
    from t2_grid.assistant import execute
    r = execute({"tool": "t2_coordinates_grid", "op": "coordinates",
                 "args": {"strike": 6600, "forward": 6400, "sigma": 0.1245827980015196, "maturity": 30 / 365}})
    assert abs(r["result"]["k"] - math.log(6600 / 6400)) < 1e-15
    assert abs(r["result"]["delta"] - C.call_delta(math.log(6600 / 6400), 0.1245827980015196, 30 / 365)) == 0
    r2 = execute({"tool": "t2_coordinates_grid", "op": "strike_from_delta",
                  "args": {"delta": r["result"]["delta"], "sigma": 0.1245827980015196, "maturity": 30 / 365, "forward": 6400}})
    assert abs(r2["result"]["strike"] - 6600) < 1e-9
    with pytest.raises(ValueError):
        execute({"tool": "t2_coordinates_grid", "op": "price_anything", "args": {}})


def test_assistant_numbers_traceable_to_tool():
    """Separazione tra accuratezza del calcolo (strumento) e del testo: ogni numero lungo deve venire dallo strumento."""
    from t1_system.assistant.verify import check_numbers
    from t2_grid.assistant import execute
    r = execute({"tool": "t2_coordinates_grid", "op": "coordinates",
                 "args": {"strike": 6600, "forward": 6400, "sigma": 0.12, "maturity": 0.1}})
    good = f"La delta è {r['result']['delta']!r}."
    bad = "La delta è 0.3123456789."
    assert check_numbers(good, [r])["untraced"] == []
    assert len(check_numbers(bad, [r])["untraced"]) == 1


@pytest.mark.skipif(not (Path(__file__).resolve().parents[2] / "papers/pdf/M2023_SmilesInDelta__arXiv2209.00406v1.pdf").exists(),
                    reason="servono i PDF delle fonti T2")
def test_assistant_citation_check_t2_sources():
    from t2_grid.assistant import check_citations
    ok = check_citations('MM2023 p. 26: "use the put-call-parity on mid prices to extrapolate forward and discount factors".')
    assert ok["n_bad_pages"] == 0 and ok["n_unverified_quotes"] == 0
    bad = check_citations('GJ2014 p. 99: "the surface is always arbitrage free by construction".')
    assert bad["n_bad_pages"] == 1 and bad["n_unverified_quotes"] == 1


# ---------------------------------------------------------------- coordinata delta (E7/E8)
@pytest.mark.parametrize("method", ["linear_iv_delta", "linear_w_delta"])
def test_delta_interpolation_reproduces_nodes(method):
    T = 30 / 365
    k = np.linspace(-0.2, 0.08, 15)
    s = SSVI().sigma(k, T)
    sm = Smile(k, s, T, method)
    assert sm.n_dropped == 0 and np.max(np.abs(sm(k) - s)) < 1e-12
    mid = 0.5 * (k[1:] + k[:-1])
    assert np.max(np.abs(sm(mid) - SSVI().sigma(mid, T))) < 5e-3


def test_delta_interpolation_drops_non_monotone_points():
    T = 0.1
    k = np.linspace(-0.2, 0.2, 21)
    bad = 0.2 + 5.0 * np.maximum(k, 0)                   # delta non decrescente nell'ala destra
    assert Smile(k, bad, T, "linear_iv_delta").n_dropped > 0


def test_market_delta_nodes_have_the_requested_delta():
    s, mk = SSVI(), Market(days=(7, 30, 90))
    _, grid, _ = run(chain(s, mk, noisy=False), GridSpec(coordinate="delta_market"), check_grid=False)
    ok = [r for r in grid if np.isfinite(r["sigma"])]
    assert len(ok) > 0.9 * len(grid)
    assert max(abs(float(C.call_delta(r["k"], r["sigma"], r["tau"])) - r["node"]) for r in ok) < 1e-10


def test_leave_one_out_runs_on_observations():
    from t2_grid.pipeline import leave_one_out
    obs, _, _ = run(chain(SSVI(), Market(days=(30,), strike_step=25.0), noisy=False), GridSpec(), check_grid=False)
    loo, fails = leave_one_out(obs, ("linear_w", "linear_iv_delta"))
    assert loo["linear_w"] and max(loo["linear_w"]) < 1e-3 and fails["linear_w"] == 0


# ---------------------------------------------------------------- KAG T2
@pytest.mark.skipif(not (Path(__file__).resolve().parents[1] / "assistant_data/kag_graph.json").exists(), reason="grafo non costruito")
def test_kag_paper_mode_returns_only_source_text():
    from t2_grid import kag
    r = kag.query("Lemma 2.1 calendar spread arbitrage total variance", mode="paper")
    ev = r["layers"]["source_evidence"]
    assert ev and all(e["id"].startswith("T2P") for e in ev) and "project" not in r["layers"]
    assert any(e["source"] == "GJ2014" and e["page"] == 3 for e in ev)
    full = kag.query("delta strike conversion monotonicity", mode="full")
    assert "project" in full["layers"]
