"""Test indipendenti delle baseline T1 (Newton sul log-prezzo, CHS2024 Prop. 6; Brent con bracket [L3, U1]).

Riferimenti: mpmath (t1_core/tests/mp_ref.py: Black da manuale, v_* con Newton da L3 a 100 cifre), e qui sotto
la mappa G di CHS e il limite U1 riscritti in mp in modo indipendente dal codice testato.

TOLLERANZE (pavimento di rumore del double, misurato il 2026-11-16: errore <= 2.65 volte il pavimento):
  Newton (obiettivo ln c per TUTTI i c, come CHS):
      floor = eps [1 + (A + pre) kappa_c],  A = (N+ + N-)/(N+ - N-),  pre = (h^2+t^2)/2 + |x|/2 + ln 2,
      kappa_c = c / (v phi(d1)) = |d ln v / d ln c|
    'pre' conta l'arrotondamento assoluto dei termini di eq. (5): vicino a c = 1, ln c è minuscolo e quei termini
    no (prima stima senza 'pre': fino a 51 volte il pavimento, tutto vicino alla saturazione).
  Brent (stesso obiettivo a rami di ThiopheneIV): floor = eps [1 + A kappa] come al passo 5.
  Tolleranza nei test = 8 * floor. Nessun test è un criterio di accettazione (Q4 aperto) né un confronto di velocità.
"""
import math

import mpmath as mp
import pytest

from t1_baselines import baselines as B
from t1_baselines.baselines import (
    BaselineStatus, brent, chs_G, implied_vol_baseline, newton_log_price, upper_bound_U1,
)
from t1_core.api import implied_volatility
from t1_core.diagnostics.iterations_diagnostics import EXTRA, amplification
from t1_core.diagnostics.seed_diagnostics import grid_points
from t1_core.normalization_pricing import ErfcxLog
from t1_core.tests import mp_ref

EPS = 2.0 ** -52
POINTS = list(grid_points()) + EXTRA
IDS = [f"x={x:g},c={c:.3g}" for x, c, _ in POINTS]


def floor_newton(x, c, vs):
    with mp.workdps(mp_ref.DPS):
        x, vs = mp.mpf(x), mp.mpf(vs)
        h, t = x / vs, vs / 2
        ex = lambda z: mp.erfc(z) * mp.exp(z * z)
        Np, Nm = ex(-(h + t) / mp.sqrt(2)), ex(-(h - t) / mp.sqrt(2))
        A = (Np + Nm) / (Np - Nm)
        kc = mp_ref.black_c(x, vs) / (vs * mp.npdf(h + t))
        pre = (h * h + t * t) / 2 + abs(x) / 2 + mp.log(2)
        return float(EPS * (1 + (A + pre) * kc))


def floor_brent(x, c, vs):
    return EPS * (1 + amplification(x, c, vs) * mp_ref.kappa_iv(x, c, vs))


def rel(a, vs):
    with mp.workdps(mp_ref.DPS):
        return float(abs(mp.mpf(a) - vs) / vs)


def G_mp(x, c, y):
    """CHS Prop. 6 in mp: G(y) = y + [d1^2/2 - log R + log(c sqrt(2 pi))] R, R = c(y)/phi(d1) (da Black, no erfcx)."""
    with mp.workdps(mp_ref.DPS):
        x, c, y = mp.mpf(x), mp.mpf(c), mp.mpf(y)
        d1 = x / y + y / 2
        R = mp_ref.black_c(x, y) / mp.npdf(d1)
        return y + (d1 ** 2 / 2 - mp.log(R) + mp.log(c * mp.sqrt(2 * mp.pi))) * R


# ================================================================== formula di CHS Prop. 6
@pytest.mark.parametrize("x,c,y", [(-0.1, 0.01, 0.2), (-1.0, 1e-4, 0.5), (0.0, 0.3, 0.6), (-3.0, 0.9, 5.0)])
def test_G_is_newton_on_log_price_mp(x, c, y):
    """G(y) = y - g/g', g = log c(y) - log c, con g' da differenziazione numerica in mp (indipendente da CHS)."""
    with mp.workdps(mp_ref.DPS):
        xm = mp.mpf(x)
        f = lambda w: mp.log(mp.ncdf(xm / w + w / 2) - mp.exp(-xm) * mp.ncdf(xm / w - w / 2))
        ym = mp.mpf(y)
        newton = ym - (f(ym) - mp.log(mp.mpf(c))) / mp.diff(f, ym)
        assert abs(G_mp(x, c, y) - newton) < mp.mpf(10) ** -60 * abs(newton)


@pytest.mark.parametrize("x,c,y", [(-0.1, 0.01, 0.2), (-1.0, 1e-4, 0.5), (0.0, 0.3, 0.6), (-30.0, 1e-50, 3.0)])
def test_chs_G_double_matches_mp(x, c, y):
    g, R = chs_G(x, math.log(c), y)
    vs = mp_ref.vstar(x, c)
    assert R > 0 and rel(g, G_mp(x, c, y)) <= 64 * floor_newton(x, c, vs) / EPS * EPS


@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_prop6_monotone_from_L3_mp(x, c, tag):
    """CHS Prop. 6 in aritmetica esatta: da L3 le iterate crescono e restano <= v_* (controllo su punti)."""
    vs = mp_ref.vstar(x, c)
    with mp.workdps(mp_ref.DPS):
        ys = [mp_ref.l3_exact(x, c)[0]]
        for _ in range(8):
            ys.append(G_mp(x, c, ys[-1]))
        tol = mp.mpf(10) ** -(mp_ref.DPS - 25) * vs
        assert all(b >= a - tol for a, b in zip(ys, ys[1:])) and all(y <= vs + tol for y in ys)


# ================================================================== bracket di Brent
@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_U1_is_upper_bound_mp(x, c, tag):
    """CHS Prop. 1 (Tehranchi): U1 = -2 Phi^{-1}((1-c)/(1+e^k)) >= v_*. In mp, e confronto con il double."""
    vs = mp_ref.vstar(x, c)
    with mp.workdps(mp_ref.DPS):
        k, cm = -mp.mpf(x), mp.mpf(c)
        q = (1 - cm) / (1 + mp.exp(k))
        z = mp_ref.ndtri_mp(q)
        U1 = -2 * z
        assert U1 >= vs
        # condizionamento di z = Phi^{-1}(q) relativo: q / (phi(z) |z|) (grande per q -> 1/2, cioè ATM e c piccolo)
        kap = float(q / (mp.npdf(z) * abs(z)))
    assert rel(upper_bound_U1(x, c), U1) <= 16 * EPS * (1 + kap)


# ================================================================== accuratezza in doppia precisione
@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_newton_log_price_vs_mp(x, c, tag):
    r = newton_log_price(x, c)
    vs = mp_ref.vstar(x, c)
    assert r.converged and r.n_iter <= 30 and not r.seed_repaired
    assert rel(r.v, vs) <= 8 * floor_newton(x, c, vs)
    # B-N1 (b): dopo il primo passo mai un passo indietro. Il PRIMO può scendere: in double il seed L3 può superare
    # v_* di pochi ulp (P3 I21; all'ATM L3 = v_* esattamente).
    assert all(b >= a for a, b in zip(r.iterates[1:], r.iterates[2:]))
    if r.iterates[1] < r.iterates[0]:
        assert rel(r.iterates[0], vs) <= 8 * floor_newton(x, c, vs) + 64 * EPS


@pytest.mark.parametrize("x,c,tag", POINTS, ids=IDS)
def test_brent_vs_mp(x, c, tag):
    r = brent(x, c)
    vs = mp_ref.vstar(x, c)
    assert r.status is BaselineStatus.CONVERGED
    a, b = r.bracket
    with mp.workdps(mp_ref.DPS):
        assert mp.mpf(a) * (1 - 1e-12) <= vs <= mp.mpf(b) * (1 + 1e-12)       # il bracket contiene la radice
    assert rel(r.v, vs) <= 8 * floor_brent(x, c, vs)


def test_near_saturation_newton_is_ill_conditioned_not_broken():
    """Newton su ln c (scelta uniforme di CHS) vicino a c = 1: errore grande ma entro il SUO pavimento.
    Brent sul ramo ln(1-c) (come ThiopheneIV) resta accurato sullo stesso input."""
    x, c = -1e-4, 1 - 1e-14
    vs = mp_ref.vstar(x, c)
    rn, rb = newton_log_price(x, c), brent(x, c)
    assert rel(rn.v, vs) > 1e-3 and rel(rn.v, vs) <= 8 * floor_newton(x, c, vs)
    assert rel(rb.v, vs) <= 1e-15


# ================================================================== stesso problema di ThiopheneIV
@pytest.mark.parametrize("opt,price,F,K,T,D", [
    ("call", 2.0, 100.0, 110.0, 1.0, 1.0), ("put", 3.5, 100.0, 95.0, 0.5, 0.97), ("call", 99.0, 100.0, 101.0, 100.0, 1.0),
    ("call", 0.5, 100.0, 100.5, 0.01, 1.0), ("put", 12.0, 100.0, 90.0, 2.0, 0.99),
])
def test_same_normalized_problem_as_thiophene(opt, price, F, K, T, D):
    th = implied_volatility(opt, price, F, K, T, D)
    for m in ("newton_log_price", "brent"):
        sigma, r, status = implied_vol_baseline(m, opt, price, F, K, T, D)
        assert status == "OK" and r.converged
        vs = mp_ref.vstar(th.diagnostics.x, th.diagnostics.c)           # stessi (x, c) di ThiopheneIV
        fl = floor_newton if m == "newton_log_price" else floor_brent
        assert rel(r.v, vs) <= 8 * fl(th.diagnostics.x, th.diagnostics.c, vs)
        assert sigma == r.v / math.sqrt(T)


def test_quote_not_invertible_and_invalid():
    assert implied_vol_baseline("brent", "call", 4.0, 100.0, 95.0, 1.0)[2] == "BELOW_INTRINSIC"
    assert implied_vol_baseline("brent", "call", 100.0, 100.0, 95.0, 1.0)[2] == "ABOVE_UPPER_BOUND"
    with pytest.raises(ValueError):
        implied_vol_baseline("brent", "straddle", 1.0, 100.0, 100.0, 1.0)
    with pytest.raises(ValueError):
        implied_vol_baseline("newton_log_price", "call", 1.0, 100.0, 100.0, -1.0)


# ================================================================== casi di riferimento LF2026 (livello normalizzato)
@pytest.mark.parametrize("rc,x,c", [
    ("RC01", -0.004987541511039051, 4.196019744216237e-4), ("RC02", -9.999500033332494e-5, 0.9999978984589737),
    ("RC03", -1e-6, 0.9999), ("RC06", math.log(2.03e-313), math.nextafter(0.0, 1.0)),
])
def test_reference_cases(rc, x, c):
    vs = mp_ref.vstar(x, c)
    rn, rb = newton_log_price(x, c), brent(x, c)
    assert rn.converged and rel(rn.v, vs) <= 8 * floor_newton(x, c, vs)
    assert rb.converged and rel(rb.v, vs) <= 8 * floor_brent(x, c, vs)


# ================================================================== fallimenti dichiarati
def test_newton_price_unavailable(monkeypatch):
    monkeypatch.setattr(B, "erfcx", lambda z: math.nan)
    r = B.newton_log_price(-0.1, 0.01)
    assert r.status is BaselineStatus.PRICE_UNAVAILABLE and r.n_iter == 0 and r.v == r.seed_v


def test_newton_nonfinite_step(monkeypatch):
    monkeypatch.setattr(B, "chs_G", lambda x, lc, y: (-1.0, 0.5))
    r = B.newton_log_price(-0.1, 0.01)
    assert r.status is BaselineStatus.NONFINITE_STEP and r.v == r.seed_v


def test_newton_max_iter():
    r = newton_log_price(-0.1, 0.008751768145809595, max_iter=1)      # seed ~30% sotto: 1 passo non basta
    assert r.status is BaselineStatus.MAX_ITER and not r.converged and len(r.iterates) == 2


def test_brent_bracket_failed(monkeypatch):
    monkeypatch.setattr(B, "brent_objective", lambda x, c: (lambda v: -1.0))
    r = B.brent(-0.1, 0.01)
    assert r.status is BaselineStatus.BRACKET_FAILED and math.isnan(r.v) and r.n_widen == B.BRACKET_MAX_WIDEN


def test_brent_price_unavailable(monkeypatch):
    monkeypatch.setattr(B, "log_c", lambda x, v: ErfcxLog(math.nan, 1.0, 1.0, False))
    r = B.brent(-0.1, 0.01)
    assert r.status is BaselineStatus.PRICE_UNAVAILABLE and math.isnan(r.v)


@pytest.mark.parametrize("x,c", [(0.1, 0.3), (-1.0, 0.0), (-1.0, 1.0), (math.nan, 0.3), (-1.0, True)])
def test_invalid_inputs(x, c):
    for fn in (newton_log_price, brent):
        with pytest.raises(ValueError):
            fn(x, c)


def test_dv1_domain_flagged_not_excluded():
    r = brent(0.0, 5e-7)
    assert r.in_dv1_domain
