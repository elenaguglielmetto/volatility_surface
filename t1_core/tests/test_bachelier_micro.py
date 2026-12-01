"""Test del ramo microscopico di Bachelier (LF2026 App. B.1; seed LF2016 LFK-4), aggiunto il 2026-11-21.

Riferimenti indipendenti in multiprecisione (mpmath): rapporto di Mills, inversa di Bachelier e inversa di Black
(bisezione su mp_ref.black_c; per l'ATM esatto la forma chiusa c = erf(v / (2 sqrt 2))).
"""
import math

import mpmath as mp
import pytest

from t1_core.bachelier_micro import (
    _LFK4_E, _LFK4_F, black_expansion, in_micro_box, lfk4_normal_vol, mills_gap, solve_micro,
)
from t1_core.tests import mp_ref

EPS = 2.0 ** -52


def _mills_gap_mp(a):
    with mp.workdps(60):
        a = mp.mpf(a)
        return 1 / a - mp.sqrt(mp.pi / 2) * mp.exp(a * a / 2) * mp.erfc(a / mp.sqrt(2))


def _black_root_mp(x, c):
    """v* esatta per l'input double (x, c): ATM in forma chiusa, altrimenti bisezione geometrica a 100 cifre."""
    with mp.workdps(100):
        if x == 0.0:
            return 2 * mp.sqrt(2) * mp.erfinv(mp.mpf(c))
        C, lo, hi = mp.mpf(c), mp.mpf("1e-320"), mp.mpf("1e-2")
        for _ in range(2000):
            mid = mp.sqrt(lo * hi)
            if mp_ref.black_c(x, mid) > C:
                hi = mid
            else:
                lo = mid
            if hi / lo - 1 < mp.mpf(10) ** -32:
                break
        return (lo + hi) / 2


@pytest.mark.parametrize("a", [0.1, 0.5, 1.0, 2.0, 2.99, 3.0, 4.0, 6.0, 10.0, 20.0, 37.0])
def test_mills_gap_accurate(a):
    """DV9: D(a) = 1/a - R(a) senza cancellazione (frazione continua per a >= 3)."""
    assert abs(mills_gap(a) / float(_mills_gap_mp(a)) - 1) <= 12 * EPS


def test_lfk4_text_coefficients_reproduce_lf2026_rc05():
    """LF2016 eq. (28) con beta_e = 300 ln 10 dà il v pubblicato in LF2026 App. B.1 (RC05) a meno di 1 ulp."""
    x, c = -1e-8, 1e-16
    v = lfk4_normal_vol(-x, c * math.exp(0.5 * x))
    assert abs(v / 1.9952018436169516e-9 - 1) <= 2 * EPS
    assert len(_LFK4_E) == 10 and len(_LFK4_F) == 8


@pytest.mark.parametrize("m,beta", [(1e-8, 1e-9), (1e-8, 5e-9), (1e-8, 2e-8), (1e-9, 1e-8), (1e-8, 1e-12),
                                    (1e-8, 1e-15), (0.0, 1e-7)])
def test_lfk4_close_to_bachelier_root(m, beta):
    """LFK-4 è un'approssimazione (LF2016 Table 1: errore < 1e-15): confronto con l'inversa esatta di Bachelier."""
    v = lfk4_normal_vol(m, beta)
    with mp.workdps(60):
        M, B = mp.mpf(m), mp.mpf(beta)
        price = lambda s: s * mp.npdf(M / s) - M * mp.ncdf(-M / s)
        ref = mp.findroot(lambda s: price(s) - B, mp.mpf(v))
    assert abs(v / float(ref) - 1) < 1e-14


def test_box_definition():
    assert in_micro_box(0.0, 1e-6) and in_micro_box(-1e-8, 1e-7)
    assert not in_micro_box(-2e-8, 1e-7) and not in_micro_box(0.0, 2e-6) and not in_micro_box(0.0, 0.0)


def test_expansion_vega_matches_black():
    """d beta / d v = phi(a) e^{-v^2/8} (LF2026 App. B.1): confronto con la vega di Black in multiprecisione."""
    m, v = 5e-9, 2e-9
    _, vega = black_expansion(m, v)
    with mp.workdps(60):
        d1 = mp.mpf(-m) / v + mp.mpf(v) / 2
        ref = mp.exp(mp.mpf(-m) / 2) * mp.npdf(d1)
    assert abs(vega / float(ref) - 1) < 1e-15


XS = [0.0, -1e-16, -1e-14, -1e-12, -1e-10, -1e-9, -5e-9, -1e-8]
CS = [1e-6, 3e-7, 1e-8, 1e-10, 1e-12, 1e-14, 1e-16, 1e-20, 1e-40, 1e-100, 1e-200, 1e-300]


@pytest.mark.parametrize("x", XS)
@pytest.mark.parametrize("c", CS)
def test_branch_accuracy_against_exact_root(x, c):
    """Su tutta la griglia del dominio microscopico: errore relativo su v entro 4 eps (misurato: <= 2 eps)."""
    v, path = solve_micro(x, c)
    assert path in ("deep_tail", "rational_seed")
    assert abs(mp.mpf(v) / _black_root_mp(x, c) - 1) <= 4 * EPS


def test_rc04_rc05_published_values():
    """Valori pubblicati in LF2026 App. B.1, a livello normalizzato (x, c esatti come nel paper).
    RC04: il paper dichiara 5.0e-15 di errore del proprio ramo; con DV9 si resta entro 4 eps dal riferimento a 120 cifre.
    RC05: v del seed razionale pubblicato, entro 2 eps."""
    v4, _ = solve_micro(-1e-14, 3.720075976020836e-44)
    assert abs(v4 / 9.155604419747139e-16 - 1) <= 4 * EPS
    v5, _ = solve_micro(-1e-8, 1e-16)
    assert abs(v5 / 1.9952018436169516e-9 - 1) <= 2 * EPS


def test_deep_tail_selected_as_in_paper():
    """RC04 (ln(m/beta) > 20, m/v > 4) usa la coda profonda; RC05 (ln(m/beta) < 20) il seed razionale."""
    assert solve_micro(-1e-14, 3.720075976020836e-44)[1] == "deep_tail"
    assert solve_micro(-1e-8, 1e-16)[1] == "rational_seed"
