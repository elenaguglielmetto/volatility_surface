"""Test del passo 5: tre passi (15)/(16) e protezioni DV6 (T1_IMPLEMENTATION_READINESS.md §6, passo 5).

Riferimenti: LF2026 v3 eq. (15) p. 6, eq. (16) p. 7, §3.5 Figura 3, App. F Theorem A1 (A7)–(A9), App. G
Theorem A2 (A25)–(A29); schede P4 S53–S65, I23–I25, C19–C20, A32–A34; P2 S16–S29, I12.

Tre livelli di controllo, tenuti separati:
  1. TEOREMI in multiprecisione: seed L3 esatto + 3 passi esatti -> iterate crescenti e <= v_*.
     È un controllo su punti, NON una prova (P4 I25).
  2. ERRORE DI METODO: v_* - v_3 in aritmetica esatta (nessun limite dimostrato dopo 3 passi, P4 A34). Misurato.
  3. DEVIAZIONE DA FLOATING POINT: v_double - v_3(mp). Tolleranza
         8 eps (1 + A kappa),   A = (N+ + N-)/(N+ - N-) sul ramo ln c (1 sul ramo ln(1-c)),
                                 kappa = |d ln v / d ln c| (o d ln(1-c)) in v_*.
     A kappa porta su v l'errore di erfcx (DV8, ~qualche eps per chiamata) amplificato dalla cancellazione (P2 A10).
     Massimo osservato il 2026-11-15: 2.54 eps (1 + A kappa).
Nessun test di questo file è un criterio di ACCETTAZIONE dell'accuratezza: Q4 non è deciso.
"""
import json
import math
from pathlib import Path

import mpmath as mp
import pytest

from t1_core import iterations as I
from t1_core.iterations import (
    N_STEPS, Branch, RefineStatus, Step, euler_chebyshev_step, halley_step, refine, solve_normalized, targets,
)
from t1_core.normalization_pricing import log_c, log_c_derivatives, log_one_minus_c, log_one_minus_c_derivatives
from t1_core.diagnostics.iterations_diagnostics import EXTRA, amplification, category, scope
from t1_core.diagnostics.seed_diagnostics import grid_points
from t1_core.tests import mp_ref

EPS = 2.0 ** -52
REF = Path(__file__).resolve().parents[1] / "reference"
CASES = {c["id"]: c for c in json.loads((REF / "LF2026_reference_cases.json").read_text(encoding="utf-8"))["cases"]}
POINTS = list(grid_points()) + EXTRA
IDS = [f"x={x:g},c={c:.3g}" for x, c, _ in POINTS]


def mp_chain(x, c):
    vs = mp_ref.vstar(x, c)
    v0 = mp_ref.l3_exact(x, c)[0]
    it = mp_ref.iterate_mp(x, c, v0, "ec" if c <= 0.5 else "halley")
    return vs, it


def float_tol(x, c, vs):
    return 8 * EPS * (1 + amplification(x, c, vs) * mp_ref.kappa_iv(x, c, vs))


# ================================================================== formule (15) e (16), senza protezioni
@pytest.mark.parametrize("x,v,c", [(-0.1, 0.25, 0.01), (-1.0, 0.5, 1e-4), (0.0, 0.1, 0.03), (-30.0, 3.0, 1e-50)])
def test_eq15_matches_manual_and_A8(x, v, c):
    """Eq. (15) = v + eta (1 + lambda/2) = (A8) v + eta (1 - q eta/2) (P4 S54, S58, I23)."""
    st = euler_chebyshev_step(x, v, math.log(c))
    g = log_c(x, v).value - math.log(c)
    d = log_c_derivatives(x, v)
    eta = -g / d.g1
    assert st.eta == eta and st.lam == -d.q * eta
    assert st.v_next == v + eta * (1 + 0.5 * st.lam)
    assert abs(st.v_next - (v + eta * (1 - 0.5 * d.q * eta))) <= 4 * EPS * abs(st.v_next)


@pytest.mark.parametrize("x,v,c", [(-1e-6, 7.0, 0.9999), (-0.01, 3.0, 0.9), (0.0, 2.0, 0.7)])
def test_eq16_matches_three_forms_of_A28(x, v, c):
    """Eq. (16) e le tre forme di T_H in (A28) (P4 S56, S63, I23)."""
    lq_t = math.log(1 - c)
    st = halley_step(x, v, lq_t)
    ell = log_one_minus_c(x, v).value - lq_t
    d = log_one_minus_c_derivatives(x, v)
    eta = -ell / d.l1
    assert eta > 0                                         # S56: eta_n > 0 sotto la radice
    G, G1, G2 = -ell, -d.l1, -d.r * d.l1                   # G = ln Q_* - ln Q, crescente (A26)
    form1 = v - (G / G1) / (1 - 0.5 * G * G2 / G1 ** 2)
    form3 = v + eta / (1 + 0.5 * d.r * eta)                # R = r: eq. (A28), terza forma
    for f in (form1, form3):
        assert abs(st.v_next - f) <= 8 * EPS * st.v_next


def test_mp_reference_derivatives_match_mpdiff():
    """Le identità di P2 I12 usate dal riferimento mp coincidono con la differenziazione numerica in mp."""
    for x, v in [(-0.1, 0.3), (-2.0, 1.5), (0.0, 0.05)]:
        g1, q = mp_ref.ln_c_derivatives_mp(x, v)
        with mp.workdps(mp_ref.DPS):
            xm, vm = mp.mpf(x), mp.mpf(v)
            cv = mp_ref.black_c(xm, vm)
            d1, dd1 = xm / vm + vm / 2, mp.mpf(1) / 2 - xm / vm ** 2
            assert abs(g1 - mp.npdf(d1) / cv) < mp.mpf(10) ** -60 * abs(g1)
            assert abs(q - (-d1 * dd1 - mp.npdf(d1) / cv)) < mp.mpf(10) ** -60 * (1 + abs(q))


def test_branch_selection_figure3():
    """Figura 3 (P4 S57): ln c se c <= 1/2, ln(1-c) se c > 1/2."""
    assert targets(0.5)[0] is Branch.LOG_C
    assert targets(math.nextafter(0.5, 1))[0] is Branch.LOG_ONE_MINUS_C
    assert N_STEPS == 3


# ================================================================== 1. teoremi in multiprecisione
@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_theorem_monotone_below_root_mp(x, c, tag):
    """Theorem A1 (c <= 1/2) e A2 (c > 1/2): dal seed L3 esatto, v0 <= v1 <= v2 <= v3 <= v_* (aritmetica esatta)."""
    vs, it = mp_chain(x, c)
    with mp.workdps(mp_ref.DPS):
        tol = mp.mpf(10) ** -(mp_ref.DPS - 25) * vs
        for a, b in zip(it, it[1:]):
            assert b >= a - tol
        assert all(v <= vs + tol for v in it)


@pytest.mark.parametrize("x,c,tag", [p for p in POINTS if p[1] > 0.5], ids=[i for p, i in zip(POINTS, IDS) if p[1] > 0.5])
def test_remark_s62_ec_also_monotone_above_half_mp(x, c, tag):
    """Remark di App. F (P4 S62): Theorem A1 vale anche per c > 1/2 sull'obiettivo ln c."""
    vs = mp_ref.vstar(x, c)
    it = mp_ref.iterate_mp(x, c, mp_ref.l3_exact(x, c)[0], "ec")
    with mp.workdps(mp_ref.DPS):
        tol = mp.mpf(10) ** -(mp_ref.DPS - 25) * vs
        assert all(b >= a - tol for a, b in zip(it, it[1:])) and all(v <= vs + tol for v in it)


@pytest.mark.parametrize("x,c", [(-1e-6, 0.9999), (-0.5, 0.7), (0.0, 0.999), (-2.0, 0.6)])
def test_theorem_A2_from_any_seed_below_root_mp(x, c):
    """Theorem A2 (P4 S63): Halley è monotono da QUALSIASI v0 in (0, v_*), non solo dal seed L3."""
    vs = mp_ref.vstar(x, c)
    for frac in ("0.1", "0.5", "0.9"):
        with mp.workdps(mp_ref.DPS):
            v0 = vs * mp.mpf(frac)
        it = mp_ref.iterate_mp(x, c, v0, "halley", n=6)
        with mp.workdps(mp_ref.DPS):
            assert all(b > a for a, b in zip(it, it[1:]) if vs - a > mp.mpf(10) ** -80 * vs)
            assert all(v <= vs * (1 + mp.mpf(10) ** -80) for v in it)


# ================================================================== 2. errore di metodo (aritmetica esatta)
def test_method_error_after_three_steps_is_measured_not_bounded():
    """P4 A34: nessun limite dimostrato dopo 3 passi. Misura (2026-11-15): <= 1.2e-14 relativo sulla griglia;
    > 1e-14 a |x/v| ~ 1 con v piccolo (RC01: 1.15e-14 ~ 66 ulp). Un 4° passo lo porterebbe sotto 1e-40, ma
    cambierebbe il metodo (C19): non è usato."""
    worst = 0.0
    for x, c, _ in POINTS:
        vs, it = mp_chain(x, c)
        with mp.workdps(mp_ref.DPS):
            worst = max(worst, float((vs - it[-1]) / vs))
    assert 1e-15 < worst < 1e-13
    x, c = -0.004987541511039051, 4.196019744216237e-4                        # RC01
    vs, it = mp_chain(x, c)
    it4 = mp_ref.iterate_mp(x, c, it[0], "ec", n=4)
    with mp.workdps(mp_ref.DPS):
        assert (vs - it[-1]) / vs > mp.mpf("1e-14")
        assert (vs - it4[-1]) / vs < mp.mpf("1e-40")


# ================================================================== 3. doppia precisione
@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_double_deviation_from_exact_iterates(x, c, tag):
    """In scope (DV1 escluso): stato OK, 3 passi, deviazione da v_3(mp) entro 8 eps (1 + A kappa)."""
    res = solve_normalized(x, c)
    assert res.status is RefineStatus.OK and res.refine.n_accepted == 3 and not res.seed.repaired
    vs, it = mp_chain(x, c)
    with mp.workdps(mp_ref.DPS):
        dev = float(abs(mp.mpf(res.v) - it[-1]) / it[-1])
    assert dev <= float_tol(x, c, vs)


def test_categories_covered():
    cats = {category(x, c, float(mp_ref.vstar(x, c))) for x, c, _ in POINTS}
    assert {"ATM", "near-ATM", "deep OTM", "quasi saturo", "estremo", "tipico"} <= cats
    scopes = {scope(x, c, float(mp_ref.vstar(x, c))) for x, c, _ in POINTS}
    assert scopes == {"CORE", "CORE_LIMITE_FORMULAZIONE"}


def test_formulation_limit_near_atm_small_v_documented():
    """Near-ATM con v <= 1e-3 (DV8, limite di formulazione): in scope, ma l'errore su v arriva a ~1e-10.
    Il test documenta il limite: non lo giudica."""
    x, c = -2e-8, 1e-7
    res = solve_normalized(x, c)
    vs = mp_ref.vstar(x, c)
    err = float(abs(mp.mpf(res.v) - vs) / vs)
    assert res.status is RefineStatus.OK and 1e-12 < err <= float_tol(x, c, vs)


# ================================================================== RC03 e casi di riferimento
def test_rc03_against_paper_and_mp():
    """App. A.3 (p. 14): x = -1e-6, c = 0.9999. Paper: v_* = 7.7811840154613839563, ThiopheneIV 7.781184015461386."""
    rc = CASES["RC03"]
    with mp.workdps(mp_ref.DPS):                       # parsing a piena precisione (non dipende da mp.mp.dps globale)
        pub_vstar = mp.mpf(rc["published_outputs"]["v_star_multiprecision"]["value"])
    pub_out = float(rc["published_outputs"]["thiopheneiv_output"]["value"])
    res = solve_normalized(-1e-6, 0.9999)
    vs = mp_ref.vstar(-1e-6, 0.9999)
    with mp.workdps(mp_ref.DPS):
        assert abs(vs - pub_vstar) < mp.mpf("1e-19")                         # riferimento indipendente = paper
    ulp = math.ulp(float(vs))
    assert res.refine.branch is Branch.LOG_ONE_MINUS_C and res.status is RefineStatus.OK
    assert mp_ref.ulp_distance(res.v, vs) <= 2.0                              # osservato 0.86 ulp
    assert abs(res.v - pub_out) <= 2 * ulp                                    # osservato: 1 ulp sotto il paper


REGRESSION = {   # valori osservati il 2026-11-15 (SciPy 1.18.0, macOS arm64); envelope 4 ulp, non accettazione
    "RC01": (-0.004987541511039051, 4.196019744216237e-4, 0.0050000000000000756),
    "RC02": (-9.999500033332494e-5, 0.9999978984589737, 9.486832980266964),
    "RC03": (-1e-6, 0.9999, 7.781184015461385),
    "RC06": (math.log(2.03e-313), math.nextafter(0.0, 1.0), 15.576566334796127),
}


@pytest.mark.parametrize("rc", sorted(REGRESSION))
def test_regression_reference_cases(rc):
    x, c, v_obs = REGRESSION[rc]
    res = solve_normalized(x, c)
    assert res.status is RefineStatus.OK
    assert abs(res.v - v_obs) <= 4 * math.ulp(v_obs)


# ================================================================== protezioni DV6
def _patched(monkeypatch, bad_at, step):
    real = I.euler_chebyshev_step
    calls = {"n": 0}

    def fake(x, v, t):
        calls["n"] += 1
        return step if calls["n"] == bad_at else real(x, v, t)
    monkeypatch.setattr(I, "euler_chebyshev_step", fake)


@pytest.mark.parametrize("bad_at,step,status", [
    (1, Step(False, math.nan, math.nan, math.nan, math.nan), RefineStatus.GUARD_PRICE_UNAVAILABLE),   # G1
    (2, Step(True, 0.1, math.inf, math.nan, math.inf), RefineStatus.GUARD_NONFINITE_STEP),         # G2
    (3, Step(True, 0.1, -1.0, 0.0, -0.5), RefineStatus.GUARD_NONPOSITIVE_STEP),                    # G3
])
def test_guards_keep_last_accepted_iterate(monkeypatch, bad_at, step, status):
    x, c = -0.1, 0.01
    clean = refine(x, c, 0.2)
    _patched(monkeypatch, bad_at, step)
    r = I.refine(x, c, 0.2)
    assert r.status is status and r.guard_step == bad_at and r.n_accepted == bad_at - 1
    assert r.v == clean.iterates[bad_at - 1] and r.iterates == clean.iterates[:bad_at]


def test_guard_g1_natural_trigger_with_non_l3_seed():
    """G1 senza iniezioni: un seed assurdo (non L3) manda erfcx in overflow. Dal seed L3 non è mai successo."""
    r = refine(-0.1, 0.3, 1e3)
    assert r.status is RefineStatus.GUARD_PRICE_UNAVAILABLE and r.v == 1e3 and r.n_accepted == 0


def test_non_monotone_double_steps_are_recorded_not_corrected():
    """Un passo che scende non è una protezione: il risultato è identico a quello senza alcun controllo."""
    for x, c, _ in POINTS:
        r = solve_normalized(x, c).refine
        for n in r.non_monotone_steps:
            assert r.iterates[n] < r.iterates[n - 1]


# ================================================================== fuori perimetro e input
@pytest.mark.parametrize("x,c", [(0.0, 1e-7), (-5e-9, 5e-7), (0.0, 1e-6)])
def test_micro_atm_uses_bachelier_branch(x, c):
    """Dominio microscopico: ramo di Bachelier (LF2026 App. B.1), senza seed L3 né passi (era DV1 fino al 2026-11-21)."""
    r = solve_normalized(x, c)
    assert r.status is RefineStatus.OK_MICRO_ATM_BACHELIER and r.v > 0 and r.seed is None
    assert abs(mp_ref.black_c(x, r.v) / c - 1) < 1e-14


@pytest.mark.parametrize("x,c", [(0.1, 0.3), (-1.0, 0.0), (-1.0, 1.0), (-1.0, math.nan)])
def test_invalid_inputs(x, c):
    with pytest.raises(ValueError):
        solve_normalized(x, c)


def test_refine_rejects_invalid_seed():
    for v0 in (0.0, -1.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            refine(-0.1, 0.01, v0)
