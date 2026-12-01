"""Test del seed L3 e della riparazione (passo 4, T1_IMPLEMENTATION_READINESS.md §6).

Test richiesti dalla readiness:
  (a) seed calcolato contro L3 in multiprecisione: errore relativo documentato;
  (b) conteggio dei casi con seed > v_* (in floating point possono esserci, P3 I21);
  (c) esattezza all'ATM;
  (d) il caso x ≈ -720 (RC06) e la riparazione danno un valore finito positivo.

TOLLERANZA del seed contro L3 esatto (stessi double x, c):
    tol = 8 eps * (1 + kappa),   kappa = (p_usato/phi(z3) + |z3|) / sqrt(z3^2 + 2k)
kappa porta su v un errore relativo di qualche eps su p_usato (p3 o 1-p3, DV2/DV3) e l'errore di ndtri
(<= 2.92 ulp di z3, t1_validation). Nella diagnostica del 2026-11-15 l'errore massimo osservato è 0.97 eps (1+kappa).
Serie ATM (A6): troncamento <= 1.4e-17 relativo (P3 I19) + arrotondamento.
"""
import math

import mpmath as mp
import numpy as np
import pytest

from t1_core import seed as S
from t1_core.seed import P_MAX, P_MIN, SeedSource, initial_seed, l3_seed, repair_seed
from t1_core.diagnostics.seed_diagnostics import grid_points
from t1_core.tests import mp_ref

EPS = 2.0 ** -52
POINTS = grid_points()
IDS = [f"x={x:g},c={c:.3g}" for x, c, _ in POINTS]


def rel(a, b):
    with mp.workdps(mp_ref.DPS):
        return float(abs(mp.mpf(a) - b) / abs(b))


def tol_seed(x, c):
    _, p_used, z, k = mp_ref.l3_exact(x, c)
    return 8 * EPS * (1 + mp_ref.kappa_seed(p_used, z, k))


TOL_SERIES = 2e-17 + 4 * EPS


# ================================================================== (a) seed contro L3 esatto
@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_a_seed_vs_l3_exact(x, c, tag):
    s = initial_seed(x, c)
    assert not s.repaired and math.isfinite(s.v0) and s.v0 > 0
    v_l3 = mp_ref.l3_exact(x, c)[0]
    tol = TOL_SERIES if s.source is SeedSource.L3_ATM_SERIES else tol_seed(x, c)
    assert rel(s.v0, v_l3) <= tol


def test_a_grid_covers_branches():
    srcs = {initial_seed(x, c).source for x, c, _ in POINTS}
    assert {SeedSource.L3, SeedSource.L3_ATM, SeedSource.L3_ATM_SERIES} <= srcs
    comp = {l3_seed(x, c).used_complement for x, c, _ in POINTS if x != 0.0}
    assert comp == {True, False}
    assert len(POINTS) >= 100


# ================================================================== (b) lower bound: mp sempre, double con conteggio
@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_b_lower_bound(x, c, tag):
    """In multiprecisione L3 <= v_* (CHS2024 Cor. 5.2, qui solo controllato su punti: non è una prova).
    In doppia precisione il seed può superare v_*, ma solo entro l'errore di arrotondamento di (a) (P3 I21)."""
    v_l3 = mp_ref.l3_exact(x, c)[0]
    vs = mp_ref.vstar(x, c)
    with mp.workdps(mp_ref.DPS):
        assert v_l3 <= vs * (1 + mp.mpf(10) ** -80)
        s = initial_seed(x, c)
        excess = float((mp.mpf(s.v0) - vs) / vs)
    tol = TOL_SERIES if s.source is SeedSource.L3_ATM_SERIES else tol_seed(x, c)
    assert excess <= tol


def test_b_count_recorded():
    """Il conteggio non è un criterio di accettazione: viene registrato (seed_diagnostics.json)."""
    n_above = 0
    for x, c, _ in POINTS:
        vs = mp_ref.vstar(x, c)
        with mp.workdps(mp_ref.DPS):
            n_above += mp.mpf(initial_seed(x, c).v0) > vs
    assert 0 <= n_above < len(POINTS)
    print(f"seed double > v_*: {n_above} su {len(POINTS)}")


# ================================================================== (c) ATM
@pytest.mark.parametrize("c", [1.5e-6, 1e-5, 5e-5, 9.99e-5, 1e-4, 2e-4, 1e-3, 0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.999, 1 - 1e-12])
def test_c_atm_exact(c):
    """(A5) è esatta all'ATM (P3 I19): L3 esatto = v_*. In double: entro la tolleranza; serie (A6) per c < 1e-4."""
    v_l3 = mp_ref.l3_exact(0.0, c)[0]
    with mp.workdps(mp_ref.DPS):
        vs = 2 * mp_ref.ndtri_mp((1 + mp.mpf(c)) / 2)
        assert abs(v_l3 - vs) <= mp.mpf(10) ** -80 * vs
        assert abs(mp_ref.black_c(0.0, vs) - c) <= mp.mpf(10) ** -80
    s = l3_seed(0.0, c)
    if c < 1e-4:
        assert s.branch is SeedSource.L3_ATM_SERIES
        assert rel(s.v, vs) <= TOL_SERIES
    else:
        assert s.branch is SeedSource.L3_ATM and s.used_complement
        assert rel(s.v, vs) <= tol_seed(0.0, c)


def test_c_series_below_exact_in_mp():
    """I19: la serie (A6) in aritmetica esatta resta sotto il valore esatto nei punti testati (non è una prova)."""
    with mp.workdps(mp_ref.DPS):
        for c in (1e-6, 1e-5, 3e-5, 9.99e-5):
            cm = mp.mpf(c)
            series = mp.sqrt(2 * mp.pi) * cm * (1 + mp.pi * cm ** 2 / 12)
            exact = 2 * mp_ref.ndtri_mp((1 + cm) / 2)
            # I19 riporta "<= 1.4e-17" (arrotondato): il valore vero a c = 9.99e-5 è 1.43e-17 (prima esecuzione)
            assert series < exact and (exact - series) / exact < mp.mpf("1.5e-17")


def test_c_atm_threshold_and_tiny_k():
    assert l3_seed(0.0, math.nextafter(1e-4, 0)).branch is SeedSource.L3_ATM_SERIES
    assert l3_seed(0.0, 1e-4).branch is SeedSource.L3_ATM
    # k > 0 minuscolo: (A2) senza soglie (P3 A16, C16), con DV2 nessuna perdita di cifre
    s = l3_seed(-1e-300, 0.3)
    assert s.branch is SeedSource.L3 and rel(s.v, mp_ref.l3_exact(-1e-300, 0.3)[0]) <= tol_seed(-1e-300, 0.3)


# ================================================================== (d) RC06 e riparazione
RC06_X = math.log(2.03e-313)
RC06_C = math.nextafter(0.0, 1.0)


def test_d_rc06_literal_A2_is_nonfinite():
    """Riproduce l'affermazione di App. B.2: con (A2) scritta letteralmente p3 non è finita in double."""
    with np.errstate(over="ignore", invalid="ignore"):
        E = np.exp(np.float64(-RC06_X))
        p3 = np.float64(RC06_C) * (np.float64(RC06_C) + E) / (2.0 * np.float64(RC06_C) + E - 1.0)
    assert np.isinf(E) and not np.isfinite(p3)


def test_d_rc06_dv2_seed_is_finite_l3():
    """Con DV2 lo stesso input dà un seed L3 finito, sotto v_*: la riparazione NON scatta (differenza dal paper)."""
    s = initial_seed(RC06_X, RC06_C)
    assert s.source is SeedSource.L3 and not s.repaired and not s.l3.clamped
    assert math.isfinite(s.v0) and s.v0 > 0
    assert rel(s.v0, mp_ref.l3_exact(RC06_X, RC06_C)[0]) <= tol_seed(RC06_X, RC06_C)
    with mp.workdps(mp_ref.DPS):
        assert mp.mpf(s.v0) < mp_ref.vstar(RC06_X, RC06_C)


def test_d_rc06_repair_path():
    """La riparazione di App. B.2 su RC06 dà un valore finito positivo (ramo asintotico OTM)."""
    v0, src = repair_seed(RC06_X, RC06_C)
    assert src is SeedSource.REPAIR_ASYMPTOTIC and math.isfinite(v0) and v0 > 0
    D = math.sqrt(-2 * math.log(RC06_C) - math.log(2 * math.pi))
    assert v0 == -2 * RC06_X / (D + math.sqrt(D * D - 2 * RC06_X))


def test_d_initial_seed_uses_repair_when_l3_invalid(monkeypatch):
    """Percorso integrato: se L3 non è valido, initial_seed passa alla riparazione."""
    bad = S.L3Result(float("nan"), False, SeedSource.L3, float("nan"), float("nan"), float("nan"), False, False, True)
    monkeypatch.setattr(S, "l3_seed", lambda x, c: bad)
    s = S.initial_seed(RC06_X, RC06_C)
    assert s.repaired and s.source is SeedSource.REPAIR_ASYMPTOTIC and math.isfinite(s.v0) and s.v0 > 0
    s = S.initial_seed(-0.005, 1e-5)
    assert s.repaired and s.source is SeedSource.REPAIR_NEAR_ATM
    assert s.v0 == math.sqrt(0.005 ** 2 + 2 * math.pi * 1e-10)


def test_repair_branches():
    v0, src = repair_seed(-0.005, 1e-5)                      # c < 1e-4 e |x| < 0.01
    assert src is SeedSource.REPAIR_NEAR_ATM and v0 == math.sqrt(0.005 ** 2 + 2 * math.pi * 1e-5 ** 2)
    v0, src = repair_seed(-0.5, 0.01)                        # ramo asintotico
    assert src is SeedSource.REPAIR_ASYMPTOTIC and v0 > 0
    v0, src = repair_seed(-0.005, 2e-4)                      # c >= 1e-4: niente ramo near-ATM
    assert src is SeedSource.REPAIR_ASYMPTOTIC
    v0, src = repair_seed(0.0, 0.3)                          # asintotico dà 0 -> terminale con floor (A40)
    assert src is SeedSource.REPAIR_TERMINAL and v0 == 1e-10
    v0, src = repair_seed(0.0, 1e-200)                       # near-ATM dà 0 (c^2 underflow) -> terminale (A40)
    assert src is SeedSource.REPAIR_TERMINAL and v0 == 1e-10


# ================================================================== DV2, DV3, DV4 e input
@pytest.mark.parametrize("x,c", [(-1.0, 0.1), (-0.3, 0.05), (-3.0, 1e-4), (-10.0, 1e-6), (-0.5, 0.7)])
def test_dv2_identity_with_literal_A2(x, c):
    """Dove (A2) letterale è ben condizionata, DV2 dà lo stesso p3 entro pochi eps."""
    E = math.exp(-x)
    p3_lit = c * (c + E) / (2 * c + E - 1)
    assert abs(l3_seed(x, c).p3 - p3_lit) <= 8 * EPS * p3_lit


def test_dv2_fixes_small_k_cancellation():
    """P3 I22 punto 1: k=1e-12, c=1e-13. (A2) letterale perde cifre; DV2 no."""
    x, c = -1e-12, 1e-13
    with mp.workdps(mp_ref.DPS):
        k, cm = -mp.mpf(x), mp.mpf(c)
        E = mp.exp(k)
        p3_exact = cm * (cm + E) / (2 * cm + E - 1)
    E = math.exp(1e-12)
    p3_lit = c * (c + E) / (2 * c + E - 1)
    assert rel(p3_lit, p3_exact) > 1e-6
    assert rel(l3_seed(x, c).p3, p3_exact) <= 8 * EPS


def test_dv3_complement_near_one():
    """P3 I22 punto 2: c = 1 - 1e-12, k = 0.5. Con il complemento z3 è accurato (validazione: 7.1003091 vs 7.1002970)."""
    x, c = -0.5, 1 - 1e-12
    s = l3_seed(x, c)
    _, _, z, _ = mp_ref.l3_exact(x, c)
    assert s.used_complement
    assert rel(s.z3, z) <= 16 * EPS


def test_dv4_clamp():
    assert S._clamp(0.0) == (P_MIN, True)
    assert S._clamp(1.0) == (P_MAX, True)
    assert S._clamp(0.25) == (0.25, False)


@pytest.mark.parametrize("x,c", [(0.1, 0.3), (-1.0, 0.0), (-1.0, 1.0), (float("nan"), 0.3), (-1.0, float("inf")), (-1.0, True)])
def test_invalid_inputs(x, c):
    with pytest.raises(ValueError):
        l3_seed(x, c)
    with pytest.raises(ValueError):
        repair_seed(x, c)


# ================================================================== casi di riferimento LF2026 (diagnostica)
@pytest.mark.parametrize("rc,x,c", [
    ("RC01", -0.004987541511039051, 4.196019744216237e-4),
    ("RC02", -9.999500033332494e-5, 0.9999978984589737),
    ("RC03", -1e-6, 0.9999),
])
def test_reference_cases_seed(rc, x, c):
    s = initial_seed(x, c)
    assert s.source is SeedSource.L3 and not s.repaired
    assert rel(s.v0, mp_ref.l3_exact(x, c)[0]) <= tol_seed(x, c)
    with mp.workdps(mp_ref.DPS):
        assert mp.mpf(s.v0) <= mp_ref.vstar(x, c)
