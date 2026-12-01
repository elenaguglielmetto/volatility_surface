"""Test del motore di produzione T1 contro riferimenti indipendenti (mpmath) e dei percorsi di fallback.

Riferimento: t1_core/tests/mp_ref.py (Black da manuale e v* a 100 cifre, indipendenti da erfcx e da Jäckel).
Criterio C1 (t1_system/engine/accuracy.py): E_iv <= 16 eps max(1, kappa_c).
"""
import hashlib
import math
from pathlib import Path

import mpmath as mp
import pytest

import t1_lbr
from t1_core.diagnostics.iterations_diagnostics import EXTRA
from t1_core.diagnostics.seed_diagnostics import grid_points
from t1_core.tests import mp_ref
from t1_system.engine import production as P
from t1_system.engine.api import SOLVERS, implied_volatility, solve_normalized

EPS = 2.0 ** -52
POINTS = list(grid_points()) + EXTRA + [(0.0, 5e-7, "micro"), (-5e-9, 1e-7, "micro"), (0.0, 1e-6, "micro")]
IDS = [f"x={x:g},c={c:.3g}" for x, c, _ in POINTS]


def c1(x, c, v):
    vs = mp_ref.vstar(x, c)
    with mp.workdps(mp_ref.DPS):
        e = float(abs(mp.mpf(v) - vs) / vs)
        kc = float(mp_ref.black_c(x, vs) / (vs * mp.npdf(x / vs + vs / 2)))
    return e, 16 * EPS * max(1.0, kc)


@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_production_C1_against_mp(x, c, tag):
    r = P.solve(x, c)
    assert r.status.value.startswith("OK")
    e, tol = c1(x, c, r.v)
    assert e <= tol
    assert math.isfinite(r.residual) and r.residual <= P.res_tol(c)


def test_micro_atm_uses_bachelier_branch():
    r = P.solve(0.0, 5e-7)
    assert r.status is P.EngineStatus.OK_MICRO_ATM_BACHELIER and r.path == ["bachelier_micro_rational_seed"]
    assert r.residual <= P.res_tol(5e-7)


def test_micro_atm_falls_back_to_lbr(monkeypatch):
    """Se il ramo di Bachelier non dà un valore accettabile, la riserva è Let's Be Rational (ENG-1/ENG-21)."""
    monkeypatch.setattr(P, "solve_micro", lambda x, c: (math.nan, "zero_vol_limit"))
    r = P.solve(0.0, 5e-7)
    assert r.status is P.EngineStatus.OK_MICRO_ATM_LBR and r.path == ["bachelier_micro_zero_vol_limit", "lbr_micro_atm"]


def test_polish_only_lower_branch():
    assert "polish_jaeckel_newton" not in P.solve(-0.5, 0.9).path


def test_residual_tolerance_scales_with_log_c():
    assert P.res_tol(0.5) == P.RES_TOL          # |ln 0.5| < 1
    assert math.isclose(P.res_tol(1e-200), P.RES_TOL * abs(math.log(1e-200)))


# ------------------------------------------------------------------ fallback (iniezione di guasti)
def test_fallback_to_lbr_when_core_fails(monkeypatch):
    from t1_core.iterations import CoreResult, RefineStatus
    monkeypatch.setattr(P, "_thiophene", lambda x, c: CoreResult(math.nan, RefineStatus.GUARD_NONFINITE_STEP, None, None))
    r = P.solve(-0.1, 0.01)
    assert r.status is P.EngineStatus.OK_FALLBACK_LBR or r.status is P.EngineStatus.OK_FALLBACK_BRENT
    assert "fallback_lbr" in r.path and "fallback_brent" in r.path
    e, tol = c1(-0.1, 0.01, r.v)
    assert e <= tol


def test_fallback_to_brent_when_core_and_lbr_fail(monkeypatch):
    from t1_core.iterations import CoreResult, RefineStatus
    monkeypatch.setattr(P, "_thiophene", lambda x, c: CoreResult(math.nan, RefineStatus.GUARD_PRICE_UNAVAILABLE, None, None))
    monkeypatch.setattr(P, "_lbr", lambda x, c: math.nan)
    r = P.solve(-0.1, 0.01)
    assert r.status is P.EngineStatus.OK_FALLBACK_BRENT


def test_all_fail_reports_failed(monkeypatch):
    from t1_baselines.baselines import BaselineResult, BaselineStatus
    from t1_core.iterations import CoreResult, RefineStatus
    monkeypatch.setattr(P, "_thiophene", lambda x, c: CoreResult(math.nan, RefineStatus.GUARD_PRICE_UNAVAILABLE, None, None))
    monkeypatch.setattr(P, "_lbr", lambda x, c: math.nan)
    monkeypatch.setattr(P, "_brent", lambda x, c: BaselineResult(math.nan, BaselineStatus.BRACKET_FAILED, "brent", 0, 0.1, False, False))
    r = P.solve(-0.1, 0.01)
    assert r.status is P.EngineStatus.FAILED and math.isnan(r.v)


def test_accuracy_warning_when_residual_high(monkeypatch):
    """Se nessun candidato rispetta la tolleranza: ACCURACY_WARNING con la migliore stima (mai un OK falso)."""
    monkeypatch.setattr(P, "res_tol", lambda c: 0.0)
    r = P.solve(-0.1, 0.01)
    assert r.status in (P.EngineStatus.ACCURACY_WARNING, P.EngineStatus.OK, P.EngineStatus.OK_FALLBACK_LBR,
                        P.EngineStatus.OK_FALLBACK_BRENT)
    if r.residual > 0:
        assert r.status is P.EngineStatus.ACCURACY_WARNING


# ------------------------------------------------------------------ API pubblica
@pytest.mark.parametrize("solver", sorted(SOLVERS))
def test_all_solvers_same_problem(solver):
    r = implied_volatility("call", 2.0, 100.0, 110.0, 1.0, 1.0, solver=solver)
    assert r.status == "OK"
    x, c = r.x, r.c
    e, tol = c1(x, c, r.v)
    assert e < 1e-12     # tutti risolvono lo stesso problema (non tutti a livello C1)


@pytest.mark.parametrize("args,status", [
    (("call", math.nan, 100.0, 100.0, 1.0), "INVALID_INPUT"),
    (("straddle", 1.0, 100.0, 100.0, 1.0), "INVALID_INPUT"),
    (("call", 4.0, 100.0, 95.0, 1.0), "BELOW_INTRINSIC"),
    (("call", 100.0, 100.0, 95.0, 1.0), "ABOVE_UPPER_BOUND"),
    (("put", 5e-5, 100.0, 100.0, 1.0), "OK_MICRO_ATM_BACHELIER"),
])
def test_statuses(args, status):
    assert implied_volatility(*args).status == status


def test_unknown_solver_is_invalid_input():
    assert implied_volatility("call", 2.0, 100.0, 110.0, 1.0, solver="nope").status == "INVALID_INPUT"


def test_itm_flags():
    r = implied_volatility("call", 40.00000023021227, 100.0, 60.0, 0.25)
    assert "ITM_QUOTE" in r.flags and "ITM_TIME_VALUE_SMALL" in r.flags and r.status == "OK"


def test_research_core_unchanged_and_reproducible():
    """thiophene_core = t1_core senza modifiche (RC03: valore di regressione del passo 5)."""
    assert solve_normalized(-1e-6, 0.9999, "thiophene_core").v == 7.781184015461385


def test_lbr_price_evaluator_accurate_near_atm():
    for x, v in [(-1e-7, 1e-4), (-0.005, 0.005), (0.0, 1e-3)]:
        with mp.workdps(60):
            ce = mp_ref.black_c(x, v)
            assert abs(mp.mpf(t1_lbr.c_from_v(x, v)) - ce) / ce < 1e-15


def test_cly3d_price_floor_matches_lf2026_filter():
    """LF2026 App. A.1: CLY-3D è filtrata a prezzo 1e-20 (prezzo OTM non scontato F*·c, S=100, r=0.03)."""
    from t1_system.bench.grids import below_cly_price_floor

    base = dict(S=100.0, r=0.03, K=514.871795, T=0.520256)
    assert below_cly_price_floor(dict(base, c=3.851742e-308))   # il caso FAILED di lbr del 2026-11-16
    assert not below_cly_price_floor(dict(base, c=1e-15))
