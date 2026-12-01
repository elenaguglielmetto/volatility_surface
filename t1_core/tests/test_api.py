"""Test end-to-end del passo 6: implied_volatility (quotazione -> sigma).

Riferimenti indipendenti: prezzo di Black in mp (formula da manuale), normalizzazione esatta in mp degli stessi
double, v_* della quotazione in mp senza arrotondamenti intermedi (t1_core/tests/mp_ref.py).
Casi pubblicati: LF2026 App. A.3 (RC01–RC03), App. B.1 (RC04–RC05), App. B.2 (RC06), Table 1 (RC07–RC09).

Scomposizione verificata per ogni quotazione OK (tutti i termini sono MISURATI, nessuno stimato):
    |v - v_*(quotazione)| <= |v_*(x, c) - v_*(quotazione)|    normalizzazione in double (P1 I07)
                            + |v_*(x, c) - v_3^mp(x, c)|        troncamento dopo 3 passi (A41)
                            + |v_3^mp(x, c) - v|                floating (<= 8 eps (1 + A kappa), passo 5)
Errore di normalizzazione: |c - c_esatto| / c_esatto <= 4 eps (1 + amplificazione ITM).
Nessun test è un criterio di accettazione (Q4 aperto).
"""
import json
import math
from pathlib import Path

import mpmath as mp
import pytest

from t1_core import api as A
from t1_core.api import DEVIATIONS, OPEN_ISSUES, Outcome, implied_volatility
from t1_core.diagnostics.api_diagnostics import quotes
from t1_core.diagnostics.iterations_diagnostics import amplification
from t1_core.iterations import Step, solve_normalized
from t1_core.tests import mp_ref

EPS = 2.0 ** -52
REF = Path(__file__).resolve().parents[1] / "reference"
CASES = {c["id"]: c for c in json.loads((REF / "LF2026_reference_cases.json").read_text(encoding="utf-8"))["cases"]}
QUOTES = quotes()
QIDS = [f"{o}-K{K:g}-T{T:g}-s{s:g}-D{D:g}" for o, _, _, K, T, D, s in QUOTES]


# ================================================================== end-to-end contro mp
@pytest.mark.parametrize("opt,price,F,K,T,D,sig", QUOTES, ids=QIDS)
def test_end_to_end_against_mp(opt, price, F, K, T, D, sig):
    is_call = opt == "call"
    res = implied_volatility(opt, price, F, K, T, D)
    x_ex, c_ex = mp_ref.normalize_exact(is_call, price, F, K, D)
    if res.outcome is not Outcome.OK:
        # Unico esito ammesso qui: prezzo senza valore temporale risolvibile in double (P1 I04, I07)
        assert res.outcome is Outcome.NOT_INVERTIBLE and res.status == "BELOW_INTRINSIC"
        with mp.workdps(mp_ref.DPS):
            assert c_ex <= 0 or c_ex * min(F, K) <= 4 * EPS * (price / D)   # valore temporale sotto la risoluzione
        assert math.isnan(res.sigma) and math.isnan(res.v)
        return
    d = res.diagnostics
    assert res.sigma == res.v / math.sqrt(T)
    assert d.n_accepted_steps == 3 and len(d.iterates) == 4
    assert res.v == solve_normalized(d.x, d.c).v                       # nessun altro metodo dietro l'interfaccia
    with mp.workdps(mp_ref.DPS):
        assert abs(mp.mpf(d.c) - c_ex) / c_ex <= 4 * EPS * (1 + d.itm_amplification)
        assert abs(mp.mpf(d.x) - x_ex) <= 2 * EPS + 2 * math.ulp(d.x)
        vq = mp_ref.vstar_quote(is_call, price, F, K, T, D)
        vs = mp_ref.vstar(d.x, d.c)
        it = mp_ref.iterate_mp(d.x, d.c, mp_ref.l3_exact(d.x, d.c)[0], "ec" if d.c <= 0.5 else "halley")
        floating = abs(mp.mpf(res.v) - it[-1])
        assert floating <= (8 * EPS * (1 + amplification(d.x, d.c, vs) * mp_ref.kappa_iv(d.x, d.c, vs))) * it[-1]
        bound = abs(vs - vq) + abs(vs - it[-1]) + floating
        assert abs(mp.mpf(res.v) - vq) <= bound * (1 + mp.mpf(10) ** -30)


def test_quote_set_covers_cases():
    outs = [implied_volatility(o, p, F, K, T, D) for o, p, F, K, T, D, _ in QUOTES]
    ok = [r for r in outs if r.outcome is Outcome.OK]
    assert {r.diagnostics.branch for r in ok} == {"LOG_C_EULER_CHEBYSHEV", "LOG_1MC_HALLEY"}
    assert any(r.diagnostics.was_itm for r in ok) and any(not r.diagnostics.was_itm for r in ok)
    assert any(o is Outcome.NOT_INVERTIBLE for o in (r.outcome for r in outs))


def test_put_call_parity_same_sigma():
    """Call ITM e put OTM sullo stesso strike danno la stessa (x, c) a meno dell'arrotondamento della parity."""
    F, K, T, D, sig = 100.0, 90.0, 0.5, 0.98, 0.25
    put = float(mp_ref.black_quote(False, F, K, sig, T, D))
    call = float(mp_ref.black_quote(True, F, K, sig, T, D))
    rp, rc = implied_volatility("put", put, F, K, T, D), implied_volatility("call", call, F, K, T, D)
    assert rp.outcome is rc.outcome is Outcome.OK
    assert not rp.diagnostics.was_itm and rc.diagnostics.was_itm
    assert abs(rc.sigma - rp.sigma) <= 64 * EPS * rc.diagnostics.itm_amplification * rp.sigma
    assert "ITM" in rc.message and "ITM" not in rp.message


def test_discount_factor_consistency():
    F, K, T, sig = 100.0, 110.0, 1.0, 0.3
    r1 = implied_volatility("call", float(mp_ref.black_quote(True, F, K, sig, T, 1.0)), F, K, T, 1.0)
    r2 = implied_volatility("call", float(mp_ref.black_quote(True, F, K, sig, T, 0.9)), F, K, T, 0.9)
    assert abs(r1.sigma - r2.sigma) <= 16 * EPS * sig


# ================================================================== casi pubblicati LF2026
def _published(rc, key):
    return float(CASES[rc]["published_outputs"][key]["value"])


@pytest.mark.parametrize("rc,F,K,T,sig", [("RC01", 100.0, 100.5, 0.01, 0.05), ("RC02", 100.0, 100.01, 10.0, 3.0)])
def test_rc01_rc02_from_quotes(rc, F, K, T, sig):
    """App. A.3: quotazione call con S = F (r = 0). x e v_ref coincidono con i valori pubblicati."""
    price = float(mp_ref.black_quote(True, F, K, sig, T))
    res = implied_volatility("call", price, F, K, T)
    assert res.outcome is Outcome.OK
    assert res.diagnostics.x == _published(rc, "x")                                       # bit per bit
    v_ref = _published(rc, "v_ref")
    d = res.diagnostics
    vq = mp_ref.vstar_quote(True, price, F, K, T)
    vs = mp_ref.vstar(d.x, d.c)
    x_ex, c_ex = mp_ref.normalize_exact(True, price, F, K)
    with mp.workdps(mp_ref.DPS):
        ulp = mp.mpf(math.ulp(v_ref))
        solver_part = float(abs(mp.mpf(res.v) - vs) / ulp)        # solver sugli (x, c) in double
        norm_part = (vs - vq) / ulp                                # effetto dell'arrotondamento di x e c
        # previsione al primo ordine con i delta MISURATI: dv/dc = 1/phi(d1), dv/dx = -e^{-x} Phi(d2)/phi(d1)
        d1 = x_ex / vq + vq / 2
        dvdc, dvdx = 1 / mp.npdf(d1), -mp.exp(-x_ex) * mp.ncdf(d1 - vq) / mp.npdf(d1)
        predicted = (dvdx * (mp.mpf(d.x) - x_ex) + dvdc * (mp.mpf(d.c) - c_ex)) / ulp
        assert abs(norm_part - predicted) <= mp.mpf("0.01") * abs(predicted) + 1
    if rc == "RC02":
        # Quasi saturo: c = C/F arrotondato costa ~eps/(1-c) su 1-c (1-c ≈ 2.1e-6): migliaia di ulp su v,
        # dello stesso ordine della risoluzione del prezzo quotato (ulp(100)/gap ≈ 7e-11). Solver: <= 2 ulp.
        assert d.branch == "LOG_1MC_HALLEY" and solver_part <= 2 and abs(norm_part) > 100
    else:   # RC01: A41 (troncamento 66 ulp) + floating DV8 (rumore ~340 ulp); x arrotondato: ~17 ulp
        assert d.branch == "LOG_C_EULER_CHEBYSHEV" and solver_part <= 1000


def test_rc03_from_quote():
    """App. A.3: x = -1e-6, c = 0.9999, T = 1. Quotazione: F = 1, K = e^{1e-6}; prezzo = c (call OTM)."""
    K = math.exp(1e-6)
    res = implied_volatility("call", 0.9999, 1.0, K, 1.0)
    assert res.outcome is Outcome.OK and res.diagnostics.branch == "LOG_1MC_HALLEY"
    vq = mp_ref.vstar_quote(True, 0.9999, 1.0, K, 1.0)
    assert mp_ref.ulp_distance(res.v, vq) <= 2
    # x della quotazione differisce da -1e-6 di qualche ulp: il risultato resta entro pochi ulp dal paper
    assert abs(res.v - _published("RC03", "thiopheneiv_output")) <= 4 * math.ulp(res.v)


@pytest.mark.parametrize("rc", ["RC04", "RC05"])
def test_rc04_rc05_bachelier_branch(rc):
    """App. B.1: dominio microscopico -> ramo di Bachelier (dal 2026-11-21; prima OUT_OF_SCOPE, DV1).
    Come quotazione (F = 1, K = e^{-x}) la x ricostruita differisce da quella pubblicata di circa 1 ulp ASSOLUTO,
    cioè di molto in termini relativi per |x| <= 1e-8: si confronta quindi con la radice esatta dell'input effettivo.
    Il confronto con i valori pubblicati, a livello normalizzato, è in test_bachelier_micro.py."""
    inp = {k: v["value"] for k, v in CASES[rc]["inputs"].items()}
    x = float(inp["x"])
    c = float(_published(rc, "c")) if rc == "RC04" else float(inp["c"])
    K = math.exp(-x)                         # F = 1, K = e^{-x}: x della quotazione = x pubblicato a meno di ulp
    res = implied_volatility("call", c, 1.0, K, float(inp["T"]))
    assert res.outcome is Outcome.OK and res.status == "OK_MICRO_ATM_BACHELIER"
    from t1_core.tests.test_bachelier_micro import _black_root_mp
    ref = _black_root_mp(res.diagnostics.x, res.diagnostics.c)
    assert abs(mp.mpf(res.v) / ref - 1) <= 4 * EPS
    assert res.diagnostics.branch == ("BACHELIER_MICRO_DEEP_TAIL" if rc == "RC04" else "BACHELIER_MICRO_RATIONAL_SEED")
    assert any("App. B.1" in t for t in res.trace)


def test_rc06_not_expressible_as_double_quote():
    """App. B.2: x ≃ -720, c = nextUp(0). Come quotazione serve F/K ≈ 2e-313: con F = 2.03e-313, K = 1 il prezzo
    c·F va in underflow a 0 -> NOT_INVERTIBLE. Il caso esiste solo a livello normalizzato (test di iterations)."""
    F = 2.03e-313
    price = math.nextafter(0.0, 1.0) * F
    assert price == 0.0
    res = implied_volatility("call", price, F, 1.0, 1.0)
    assert res.outcome is Outcome.NOT_INVERTIBLE and res.status == "BELOW_INTRINSIC"


@pytest.mark.parametrize("rc", ["RC07", "RC08", "RC09"])
def test_table1_round_trip(rc):
    """Table 1 (3 cifre significative): dal prezzo pubblicato si recupera v che, ripreziato in mp, ridà il prezzo,
    e che arrotondato a 3 cifre coincide con v pubblicato."""
    inp = {k: v["value"] for k, v in CASES[rc]["inputs"].items()}
    ratio, v_pub = float(inp["Fstar_over_Kstar"]), float(inp["v"])
    c_ref = _published(rc, "c_ref")
    res = implied_volatility("call", c_ref * ratio, ratio, 1.0, 1.0)   # F* = ratio, K* = 1: prezzo = c F*
    assert res.outcome is Outcome.OK
    c = res.diagnostics.c
    with mp.workdps(mp_ref.DPS):
        assert abs(mp_ref.black_c(res.diagnostics.x, res.v) - c) / c < 1e-11
    assert float(f"{res.v:.3g}") == v_pub


# ================================================================== categorie di esito
@pytest.mark.parametrize("args", [
    ("call", math.nan, 100.0, 100.0, 1.0), ("call", 1.0, -100.0, 100.0, 1.0), ("call", 1.0, 100.0, 0.0, 1.0),
    ("call", 1.0, 100.0, 100.0, 0.0), ("call", -1.0, 100.0, 100.0, 1.0), ("call", 1.0, 100.0, 100.0, math.inf),
    ("straddle", 1.0, 100.0, 100.0, 1.0), (None, 1.0, 100.0, 100.0, 1.0), ("call", "1.0", 100.0, 100.0, 1.0),
])
def test_invalid_input(args):
    res = implied_volatility(*args)
    assert res.outcome is Outcome.INVALID_INPUT and res.status == "INVALID_INPUT" and res.message
    assert math.isnan(res.sigma)


def test_invalid_discount():
    assert implied_volatility("put", 1.0, 100.0, 100.0, 1.0, 0.0).outcome is Outcome.INVALID_INPUT


@pytest.mark.parametrize("args,status", [
    (("call", 4.0, 100.0, 95.0, 1.0), "BELOW_INTRINSIC"),      # sotto l'intrinseco
    (("call", 100.0, 100.0, 95.0, 1.0), "ABOVE_UPPER_BOUND"),  # c = 1
    (("put", 0.0, 100.0, 95.0, 1.0), "BELOW_INTRINSIC"),       # prezzo nullo OTM
])
def test_not_invertible(args, status):
    res = implied_volatility(*args)
    assert res.outcome is Outcome.NOT_INVERTIBLE and res.status == status and math.isnan(res.sigma)


def test_out_of_scope_atm_tiny_price():
    res = implied_volatility("put", 5e-5, 100.0, 100.0, 1.0)     # c = 5e-7, x = 0 -> ramo di Bachelier
    assert res.outcome is Outcome.OK
    ref = 2 * mp.sqrt(2) * mp.erfinv(mp.mpf(5e-5) / 100)          # ATM esatto: c = erf(v / (2 sqrt 2))
    assert abs(res.v / float(ref) - 1) <= 2 * EPS


@pytest.mark.parametrize("bad,guard", [
    (Step(False, math.nan, math.nan, math.nan, math.nan), "G1"),
    (Step(True, 0.1, math.inf, math.nan, math.inf), "G2"),
    (Step(True, 0.1, -1.0, 0.0, -0.5), "G3"),
])
def test_safeguard_outcome(monkeypatch, bad, guard):
    from t1_core import iterations as I
    real, calls = I.euler_chebyshev_step, {"n": 0}

    def fake(x, v, t):
        calls["n"] += 1
        return bad if calls["n"] == 2 else real(x, v, t)
    monkeypatch.setattr(I, "euler_chebyshev_step", fake)
    res = implied_volatility("call", 2.0, 100.0, 110.0, 1.0)
    assert res.outcome is Outcome.SAFEGUARD and res.diagnostics.guard == guard and res.diagnostics.guard_step == 2
    assert math.isnan(res.sigma) and math.isnan(res.v)
    assert res.diagnostics.v_last_accepted == res.diagnostics.iterates[-1] and len(res.diagnostics.iterates) == 2


# ================================================================== tracciabilità e deviazioni dichiarate
def test_trace_and_declared_deviations():
    lo = implied_volatility("call", 2.0, 100.0, 110.0, 1.0)
    hi = implied_volatility("call", 99.0, 100.0, 101.0, 100.0)
    assert lo.outcome is hi.outcome is Outcome.OK
    assert any("eq. (15)" in t for t in lo.trace) and any("eq. (16)" in t for t in hi.trace)
    assert any("P3 S32" in t for t in lo.trace) and any("DV7" in t for t in lo.trace)
    assert lo.deviations == DEVIATIONS == ("DV2", "DV3", "DV4", "DV5", "DV6", "DV7", "DV8", "DV9")
    assert lo.open_issues == OPEN_ISSUES == ("A41", "Q4")
    assert "Q4" in lo.message and "A41" in lo.message


def test_regression_end_to_end():
    """Valori osservati il 2026-11-15 (SciPy 1.18.0, macOS arm64): envelope 4 ulp. Non sono criteri di accettazione."""
    for args, v_obs in [(("call", 0.9999, 1.0, math.exp(1e-6), 1.0), 7.781184015461385)]:
        res = implied_volatility(*args)
        assert abs(res.v - v_obs) <= 4 * math.ulp(v_obs)
