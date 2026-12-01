"""Test unitari del modulo t1_core.normalization_pricing (passo 3).

Riferimento indipendente: mpmath (80 cifre). Non si esegue alcun solver.

TOLLERANZE (dalla validazione t1_validation/special_functions/REPORT.md):
  - erfcx di SciPy: errore relativo per chiamata <= 4.6 eps nel dominio (max osservato). Si usa un fattore 8
    (margine circa 1.7x), più la sensibilità all'argomento (κ) e l'amplificazione della cancellazione:
        tol(ln c) = 8 eps * [N+ (1+κ+) + N- (1+κ-)] / (N+ - N-) + 8 eps * |prefattore|
    Il primo termine è l'errore dei valori di erfcx portato su ln(N+ - N-); il secondo è l'arrotondamento dei
    termini elementari (h^2 + t^2)/2, x/2, ln 2.
  - Si distinguono casi ben condizionati (amplificazione ~1, tolleranza ~ decine di eps) e mal condizionati
    (near-ATM con v piccolo: la stessa formula dà tolleranze molto più ampie, che vengono anche verificate).
  - ndtr (eq. (3) "da manuale") non è stata validata al passo 1. Nei test (2026-11-13) il suo errore relativo nella
    coda cresce come circa kappa_Phi * eps, con kappa_Phi = |z| phi(z)/Phi(z) ≈ z^2 (circa 129 eps a z=-20, 514 a z=-37):
    è l'arrotondamento dell'argomento interno (erfc(-z/sqrt 2)) amplificato dal condizionamento, non un'instabilità.
    Tolleranza:
        tol_rel = 8 eps * [Phi(d1)(1+kappa1) + e^{-x} Phi(d2)(1+kappa2)] / c + 8 eps
  - Quotazioni ITM: l'errore relativo di c cresce come eps * (prezzo / C_OTM) (P1 I07). Se il valore temporale è
    sotto la risoluzione del prezzo in double, c = 0 e lo stato è BELOW_INTRINSIC (informazione persa nel dato).
"""
import json
import math
from pathlib import Path

import mpmath as mp
import pytest

from t1_core.normalization_pricing import (
    MICRO_ABS_X_MAX, MICRO_C_MAX, Status, beta_from_c, black_normalized_cdf, log_c, log_c_derivatives,
    log_one_minus_c, log_one_minus_c_derivatives, normalize,
)

mp.mp.dps = 80
EPS = 2.0 ** -52
REF = Path(__file__).resolve().parents[1] / "reference"
CASES = {c["id"]: c for c in json.loads((REF / "LF2026_reference_cases.json").read_text(encoding="utf-8"))["cases"]}
MPCHK = json.loads((REF / "LF2026_reference_cases_mp_check.json").read_text(encoding="utf-8"))["mp_checks"]


# ------------------------------------------------------------------ riferimenti mpmath
def mp_erfcx(z):
    z = mp.mpf(z)
    return mp.erfc(z) * mp.exp(z * z)


def kappa(z, fz):
    z = mp.mpf(z)
    return abs(z * (2 * z * fz - 2 / mp.sqrt(mp.pi)) / fz)


def mp_terms(x, v):
    x, v = mp.mpf(x), mp.mpf(v)
    h, t = x / v, v / 2
    a_p, a_m = -(h + t) / mp.sqrt(2), -(h - t) / mp.sqrt(2)
    Np, Nm = mp_erfcx(a_p), mp_erfcx(a_m)
    b_p = (h + t) / mp.sqrt(2)
    Mp, Mm = mp_erfcx(b_p), Nm
    return dict(h=h, t=t, Np=Np, Nm=Nm, kNp=kappa(a_p, Np), kNm=kappa(a_m, Nm), Mp=Mp, Mm=Mm, kMp=kappa(b_p, Mp), kMm=kappa(a_m, Mm))


def mp_log_c(x, v):
    d = mp_terms(x, v)
    return -(d["h"] ** 2 + d["t"] ** 2) / 2 - mp.log(2) - mp.mpf(x) / 2 + mp.log(d["Np"] - d["Nm"]), d


def mp_log_q(x, v):
    d = mp_terms(x, v)
    return -(d["h"] + d["t"]) ** 2 / 2 - mp.log(2) + mp.log(d["Mp"] + d["Mm"]), d


def tol_log_c(x, d):
    erf = (d["Np"] * (1 + d["kNp"]) + d["Nm"] * (1 + d["kNm"])) / (d["Np"] - d["Nm"])
    pre = (d["h"] ** 2 + d["t"] ** 2) / 2 + abs(mp.mpf(x)) / 2 + mp.log(2)
    return float(8 * EPS * erf + 8 * EPS * pre)


def tol_log_q(d):
    erf = (d["Mp"] * (1 + d["kMp"]) + d["Mm"] * (1 + d["kMm"])) / (d["Mp"] + d["Mm"])
    pre = (d["h"] + d["t"]) ** 2 / 2 + mp.log(2)
    return float(8 * EPS * erf + 8 * EPS * pre)


def mp_black(F, K, v):
    F, K, v = mp.mpf(F), mp.mpf(K), mp.mpf(v)
    d1 = mp.log(F / K) / v + v / 2
    d2 = d1 - v
    return F * mp.ncdf(d1) - K * mp.ncdf(d2), K * mp.ncdf(-d2) - F * mp.ncdf(-d1)


# griglie (x, v): ben condizionate, estreme, mal condizionate near-ATM
TYPICAL = [(x, v) for x in (0.0, -1e-4, -0.01, -0.1, -0.5) for v in (0.005, 0.02, 0.1, 0.3, 1.0, 2.0)]
EXTREME = [(x, v) for x in (-5.0, -30.0, -200.0) for v in (0.01, 0.1, 1.0, 5.0)]
NEAR_ATM_SMALL_V = [(x, v) for x in (0.0, -1e-6, -1e-5) for v in (1e-5, 1e-4, 1e-3)]


def lower_grid():
    out = []
    for x, v in TYPICAL + EXTREME + NEAR_ATM_SMALL_V:
        lc, _ = mp_log_c(x, v)
        if lc <= mp.log(mp.mpf("0.5")):
            out.append((x, v))
    return out


def upper_grid():
    out = []
    for x, v in TYPICAL + EXTREME + [(-1e-6, 7.78), (-1e-4, 9.5), (0.0, 20.0)]:
        lc, _ = mp_log_c(x, v)
        if lc > mp.log(mp.mpf("0.5")):
            out.append((x, v))
    return out


# ================================================================== normalizzazione (P1 S04–S06, C01, C08)
def test_call_otm():
    q = normalize(1.234, F=100.0, K=110.0, T=0.5, is_call=True)
    assert q.status is Status.OK and not q.was_itm
    assert (q.F_star, q.K_star) == (100.0, 110.0)
    assert q.x == math.log(100.0 / 110.0) and q.c == 1.234 / 100.0 and q.itm_amplification == 1.0


def test_call_itm_uses_parity():
    q = normalize(12.0, F=110.0, K=100.0, T=0.5, is_call=True)
    assert q.was_itm and q.C_otm == 2.0 and (q.F_star, q.K_star) == (100.0, 110.0)
    assert q.c == 2.0 / 100.0 and q.itm_amplification == pytest.approx(6.0)


def test_put_otm():
    q = normalize(2.0, F=110.0, K=100.0, T=0.5, is_call=False)
    assert not q.was_itm and q.c == 2.0 / 100.0 and q.x == math.log(100.0 / 110.0)


def test_put_itm_uses_parity():
    q = normalize(12.0, F=100.0, K=110.0, T=0.5, is_call=False)
    assert q.was_itm and q.C_otm == 2.0 and q.c == 2.0 / 100.0


def test_atm_call_and_put_same_normalization():
    # put con F = K: C_OTM = P (P1 C08)
    qc = normalize(3.98, F=100.0, K=100.0, T=1.0, is_call=True)
    qp = normalize(3.98, F=100.0, K=100.0, T=1.0, is_call=False)
    assert qc.x == qp.x == 0.0 and qc.c == qp.c == 0.0398 and not qp.was_itm


def test_discount_factor_applied():
    D = 0.97
    q1 = normalize(1.234, 100.0, 110.0, 0.5, True)
    q2 = normalize(1.234 * D, 100.0, 110.0, 0.5, True, discount=D)
    assert abs(q2.c - q1.c) <= 2 * EPS * q1.c


@pytest.mark.parametrize("F,K,v", [(100.0, k, v) for k in (60.0, 90.0, 99.0, 100.0, 101.0, 110.0, 160.0)
                                   for v in (0.02, 0.2, 1.0)])
def test_call_put_parity_consistent(F, K, v):
    """Call e put allo stesso strike danno lo stesso (x, c) entro l'arrotondamento amplificato (P1 I02, I07)."""
    C, P = mp_black(F, K, v)
    qc = normalize(float(C), F, K, 1.0, True)
    qp = normalize(float(P), F, K, 1.0, False)
    c_exact = (min(C, P) if F != K else C) / min(F, K)
    assert qc.x == qp.x
    for q in (qc, qp):
        if q.was_itm and q.C_otm <= 0.0:
            # il valore temporale è sotto la risoluzione del prezzo ITM in double: informazione persa nel dato
            assert q.status is Status.BELOW_INTRINSIC
            continue
        tol = 4 * EPS * (q.itm_amplification + 1)
        assert abs(mp.mpf(q.c) - c_exact) / c_exact <= tol, (q, tol)
    # almeno la quotazione OTM resta sempre invertibile e accurata (C07)
    q_otm = qc if not qc.was_itm else qp
    assert q_otm.status is Status.OK and abs(mp.mpf(q_otm.c) - c_exact) / c_exact <= 4 * EPS


# ------------------------------------------------------------------ limiti e input non validi (P1 I04, C04)
def test_bounds_status():
    assert normalize(0.0, 100.0, 110.0, 1.0, True).status is Status.BELOW_INTRINSIC        # OTM a prezzo zero
    assert normalize(10.0, 110.0, 100.0, 1.0, True).status is Status.BELOW_INTRINSIC       # ITM = intrinseco
    assert normalize(9.0, 110.0, 100.0, 1.0, True).status is Status.BELOW_INTRINSIC        # sotto l'intrinseco
    assert normalize(100.0, 100.0, 110.0, 1.0, True).status is Status.ABOVE_UPPER_BOUND    # call OTM = F*
    assert normalize(150.0, 100.0, 110.0, 1.0, True).status is Status.ABOVE_UPPER_BOUND
    assert normalize(100.0, 110.0, 100.0, 1.0, False).status is Status.ABOVE_UPPER_BOUND   # put OTM = K = F*


@pytest.mark.parametrize("kwargs", [
    dict(price=1.0, F=0.0, K=100.0, T=1.0, is_call=True), dict(price=1.0, F=100.0, K=-1.0, T=1.0, is_call=True),
    dict(price=1.0, F=100.0, K=100.0, T=0.0, is_call=True), dict(price=1.0, F=100.0, K=100.0, T=1.0, is_call=True, discount=0.0),
    dict(price=-1.0, F=100.0, K=100.0, T=1.0, is_call=True), dict(price=math.nan, F=100.0, K=100.0, T=1.0, is_call=True),
    dict(price=1.0, F=math.inf, K=100.0, T=1.0, is_call=True), dict(price=1.0, F=100.0, K=100.0, T=1.0, is_call=1),
])
def test_invalid_inputs_raise(kwargs):
    with pytest.raises(ValueError):
        normalize(**kwargs)


@pytest.mark.parametrize("bad", [(0.1, 0.2), (-0.1, 0.0), (-0.1, -1.0), (math.nan, 0.2), (-0.1, math.inf)])
def test_pricing_rejects_invalid_xv(bad):
    for f in (log_c, log_one_minus_c, black_normalized_cdf):
        with pytest.raises(ValueError):
            f(*bad)


def test_micro_atm_scope():
    assert normalize(1e-7 * 100.0, 100.0, 100.0, 1.0, True).status is Status.MICRO_ATM
    # appena fuori dalla soglia di moneyness: torna nel perimetro
    F, K = 1.0, math.exp(2e-8)
    assert normalize(1e-7, F, K, 1.0, True).status is Status.OK
    # appena sopra la soglia di prezzo: nel perimetro
    assert normalize(2e-6 * 100.0, 100.0, 100.0, 1.0, True).status is Status.OK
    assert MICRO_C_MAX == 1e-6 and MICRO_ABS_X_MAX == 1e-8


def test_reference_bachelier_cases_in_micro_domain():
    # RC04: K* = 1, F* = e^x, C_OTM pubblicato (LF2026 App. B.1, p. 15)
    rc4 = CASES["RC04"]
    F = float(rc4["inputs"]["exp_x"]["value"])
    q = normalize(float(rc4["published_outputs"]["C_OTM_with_Kstar_1"]["value"]), F, 1.0, 1.0, True)
    assert q.status is Status.MICRO_ATM
    # RC05: c = 1e-16, e^x pubblicato (App. B.1, p. 16)
    rc5 = CASES["RC05"]
    F = float(rc5["inputs"]["exp_x"]["value"])
    q = normalize(1e-16 * F, F, 1.0, 1.0, True)
    assert q.status is Status.MICRO_ATM


def test_itm_cancellation_is_reported_not_corrected():
    """P1 S09 (nota b), I07: con una call molto ITM e poco valore temporale, l'errore relativo di c cresce
    come eps * (prezzo / C_OTM). Il modulo lo SEGNALA (itm_amplification) e non lo corregge."""
    F, K, v = 105.0, 100.0, 0.01     # valore temporale circa 1e-7 su un prezzo circa 5
    C, P = mp_black(F, K, v)
    q = normalize(float(C), F, K, 1.0, True)
    c_exact = P / K
    rel_err = abs(mp.mpf(q.c) - c_exact) / c_exact
    assert q.was_itm and q.itm_amplification > 1e6
    assert rel_err <= 4 * EPS * (q.itm_amplification + 1)
    # la quotazione OTM equivalente (la put) non soffre del problema (C07)
    qp = normalize(float(P), F, K, 1.0, False)
    assert abs(mp.mpf(qp.c) - c_exact) / c_exact <= 4 * EPS


def test_beta_eq2():
    for (F, K, otm) in [(100.0, 110.0, 1.234), (90.0, 100.0, 0.5)]:
        q = normalize(otm, F, K, 1.0, True)
        beta_exact = mp.mpf(otm) / mp.sqrt(mp.mpf(F) * K)
        assert abs(mp.mpf(beta_from_c(q.x, q.c)) - beta_exact) / beta_exact <= 4 * EPS


# ================================================================== prezzi (P1 S11; P2 S16–S29)
@pytest.mark.parametrize("x,v", lower_grid())
def test_log_c_eq5_against_mpmath(x, v):
    lc = log_c(x, v)
    ref, d = mp_log_c(x, v)
    assert lc.ok
    assert abs(mp.mpf(lc.value) - ref) <= tol_log_c(x, d)


@pytest.mark.parametrize("x,v", upper_grid())
def test_log_one_minus_c_eq7_against_mpmath(x, v):
    lq = log_one_minus_c(x, v)
    ref, d = mp_log_q(x, v)
    assert lq.ok
    assert abs(mp.mpf(lq.value) - ref) <= tol_log_q(d)


@pytest.mark.parametrize("x,v", [p for p in TYPICAL])
def test_textbook_cdf_eq3_against_mpmath(x, v):
    c = black_normalized_cdf(x, v)
    X, V = mp.mpf(x), mp.mpf(v)
    d1 = X / V + V / 2
    d2 = d1 - V
    k = lambda d: abs(d) * mp.npdf(d) / mp.ncdf(d)      # condizionamento relativo di Phi
    terms = mp.ncdf(d1) * (1 + k(d1)) + mp.exp(-X) * mp.ncdf(d2) * (1 + k(d2))
    exact = mp.ncdf(d1) - mp.exp(-X) * mp.ncdf(d2)
    if exact < mp.mpf(2.2250738585072014e-308):
        # prezzo non rappresentabile in double: la formula da manuale va in underflow (eq. (5) no: P2 S21)
        assert c == 0.0 and log_c(x, v).ok
        return
    assert abs(mp.mpf(c) - exact) / exact <= 8 * EPS * terms / exact + 8 * EPS


def test_cdf_path_underflows_where_erfcx_log_does_not():
    """Deep OTM (Remark 1, P2 S21): la formula da manuale va in underflow; eq. (5) resta calcolabile."""
    x, v = -200.0, 2.0
    assert black_normalized_cdf(x, v) == 0.0
    lc = log_c(x, v)
    ref, d = mp_log_c(x, v)
    assert lc.ok and lc.value < -700 and abs(mp.mpf(lc.value) - ref) <= tol_log_c(x, d)


def test_near_atm_cancellation_is_quantified():
    """P2 A10: vicino all'ATM con v piccolo la cancellazione N+ - N- amplifica l'errore. La tolleranza (dalla
    validazione) cresce con l'amplificazione, e il test verifica che l'errore resti DENTRO quel limite."""
    x, v = 0.0, 1e-5
    lc = log_c(x, v)
    ref, d = mp_log_c(x, v)
    amp = float((d["Np"] + d["Nm"]) / (d["Np"] - d["Nm"]))
    assert amp > 1e4                                   # mal condizionato
    assert lc.ok and abs(mp.mpf(lc.value) - ref) <= tol_log_c(x, d)


@pytest.mark.parametrize("x,v", lower_grid())
def test_log_c_derivatives_eq9_11(x, v):
    der = log_c_derivatives(x, v)
    _, d = mp_log_c(x, v)
    h, t = d["h"], d["t"]
    g1 = 2 / mp.sqrt(2 * mp.pi) / (d["Np"] - d["Nm"])
    A = (h + t) * (h - t) / v
    q = A - g1
    B = (-3 * h * h - t * t + (h * h - t * t) ** 2) / mp.mpf(v) ** 2
    r3 = B - 3 * g1 * q - g1 * g1
    amp = (d["Np"] * (1 + d["kNp"]) + d["Nm"] * (1 + d["kNm"])) / (d["Np"] - d["Nm"])
    rel = 8 * EPS * (amp + 1)
    assert der.ok
    assert abs(mp.mpf(der.g1) - g1) <= rel * g1
    assert abs(mp.mpf(der.q) - q) <= 8 * EPS * abs(A) + rel * g1
    assert abs(mp.mpf(der.r3) - r3) <= 16 * EPS * abs(B) + 4 * rel * (3 * abs(g1 * q) + g1 * g1) + 48 * EPS * abs(g1 * A)


@pytest.mark.parametrize("x,v", upper_grid())
def test_log_one_minus_c_derivatives_eq12_13(x, v):
    der = log_one_minus_c_derivatives(x, v)
    _, d = mp_log_q(x, v)
    h, t = d["h"], d["t"]
    S = d["Mp"] + d["Mm"]
    l1 = -2 / (mp.sqrt(2 * mp.pi) * S)
    A = -(h + t) * (mp.mpf(1) / 2 - mp.mpf(x) / mp.mpf(v) ** 2)
    r = A + 2 / (mp.sqrt(2 * mp.pi) * S)
    rel = 8 * EPS * ((d["Mp"] * (1 + d["kMp"]) + d["Mm"] * (1 + d["kMm"])) / S + 1)
    assert der.ok
    assert abs(mp.mpf(der.l1) - l1) <= rel * abs(l1)
    assert abs(mp.mpf(der.r) - r) <= 8 * EPS * abs(A) + rel * abs(l1)


# ================================================================== casi di riferimento LF2026 (passo 2)
def test_rc01_corners_near_atm():
    x = float(CASES["RC01"]["published_outputs"]["x"]["value"])
    v = float(CASES["RC01"]["published_outputs"]["v_ref"]["value"])
    lc = log_c(x, v)
    ref, d = mp_log_c(x, v)
    assert abs(mp.mpf(lc.value) - ref) <= tol_log_c(x, d)                 # contro il valore CALCOLATO
    c_pub = float(CASES["RC01"]["published_outputs"]["c"]["value"])
    # contro il PUBBLICATO: nostro errore documentato (DV8, cancellazione near-ATM) + errore del valore
    # pubblicato (A39: circa 2e-14)
    assert abs(math.exp(lc.value) - c_pub) / c_pub <= tol_log_c(x, d) + 5e-14
    # dal prezzo di mercato (S, K, T, sigma) si ritrovano esattamente x e c* del paper
    q = normalize(c_pub * 100.0, F=100.0, K=100.5, T=0.01, is_call=True)
    assert q.status is Status.OK and q.x == x


def test_rc02_saturated_upper_branch():
    po = CASES["RC02"]["published_outputs"]
    x, v = float(po["x"]["value"]), float(po["v_ref"]["value"])
    lq = log_one_minus_c(x, v)
    ref, d = mp_log_q(x, v)
    assert abs(mp.mpf(lq.value) - ref) <= tol_log_q(d)
    q_mp_published = mp.mpf(MPCHK["RC02"]["one_minus_c_mp"])
    assert abs(mp.exp(lq.value) - q_mp_published) / q_mp_published <= 1e-15
    q_pub = float(po["one_minus_c"]["value"])
    assert abs(math.exp(lq.value) - q_pub) / q_pub <= 1e-9                 # PUBBLICATO: solo ~9 cifre (A39)


def test_rc03_upper_half_regression_price():
    x = -1e-6
    v_star = mp.mpf(MPCHK["RC03"]["v_star_mp"])
    v = float(v_star)
    lq = log_one_minus_c(x, v)
    ref, d = mp_log_q(x, v)
    assert abs(mp.mpf(lq.value) - ref) <= tol_log_q(d)
    # a v* (arrotondato a double) il prezzo complementare ritorna 1 - 0.9999, entro l'effetto dell'arrotondamento di v*
    target = 1 - mp.mpf(0.9999)
    sens = abs(2 / (mp.sqrt(2 * mp.pi) * (d["Mp"] + d["Mm"]))) * abs(mp.mpf(v) - v_star)
    assert abs(mp.mpf(lq.value) - mp.log(target)) <= tol_log_q(d) + sens


@pytest.mark.parametrize("cid,ratio,v,c_pub", [("RC08", 0.955, 5.00e-2, 4.94e-3), ("RC09", 0.995, 6.30e-3, 7.65e-4),
                                               ("RC07", 0.925, 0.15 * math.sqrt(10 / 252), 4.42e-5)])
def test_rc07_09_table1_three_digits(cid, ratio, v, c_pub):
    """Table 1 (p. 4): c_ref a 3 cifre. Per RC07 si usa l'ipotesi AI T = 10/252 (vedi reference/*.md)."""
    x = math.log(ratio)
    lc = log_c(x, v)
    ref, d = mp_log_c(x, v)
    assert abs(mp.mpf(lc.value) - ref) <= tol_log_c(x, d)
    assert float(f"{math.exp(lc.value):.2e}") == c_pub
