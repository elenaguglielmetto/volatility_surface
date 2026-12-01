"""Test della libreria di Jäckel revisione 1520 (2024), usata da t1_lbr dal 2026-11-22 (ENG-22)."""
import hashlib
import math
from pathlib import Path

import mpmath as mp
import pytest

import t1_lbr

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE_SHA256 = "da2f6870b213e04ef35b4d309269ee5ce12be5830d9733e5f29542bf7b652470"


def _b_mp(x, s):
    x, s = mp.mpf(x), mp.mpf(s)
    return mp.exp(x / 2) * mp.ncdf(x / s + s / 2) - mp.exp(-x / 2) * mp.ncdf(x / s - s / 2)


GRID = [(x, s) for x in (-1e-8, -1e-4, -0.01, -0.1, -0.5, -1.0, -3.0, -10.0, -50.0)
        for s in (1e-3, 0.01, 0.05, 0.2, 0.5, 1.0, 2.0, 5.0)]


def test_archive_hash_and_version():
    arc = ROOT / "papers/code/LetsBeRational.7z"
    if arc.exists():
        assert hashlib.sha256(arc.read_bytes()).hexdigest() == ARCHIVE_SHA256
    else:  # copia GitHub: il codice di Jäckel è scaricato dall'utente; si controllano i sorgenti usati dalla compilazione
        src = ROOT / "third_party/LetsBeRational"
        if not (src / "lets_be_rational.cpp").exists():
            pytest.skip("sorgenti di Jäckel non presenti in third_party/ (libreria compilata altrove)")
        for line in (ROOT / "t1_lbr/LetsBeRational_r1520.sha256").read_text().splitlines():
            h, f = line.split(maxsplit=1)
            assert hashlib.sha256((src / f).read_bytes()).hexdigest() == h, f
    assert "1520" in t1_lbr.VERSION


@pytest.mark.parametrize("x,s", GRID)
def test_price_matches_mpmath(x, s):
    with mp.workdps(60):
        ref = _b_mp(x, s)
        if ref < mp.mpf("1e-290"):
            pytest.skip("prezzo sotto il campo utile")
        b = t1_lbr.normalised_black_call(x, s)
        # accuratezza raggiungibile (README di Jäckel): (1 + |s b'/b|) eps, con margine 8
        vega = mp.npdf(mp.mpf(x) / s + mp.mpf(s) / 2) * mp.exp(mp.mpf(x) / 2)
        att = (1 + abs(s * vega / ref)) * mp.mpf(2) ** -52
        assert abs(mp.mpf(b) / ref - 1) <= 8 * att


@pytest.mark.parametrize("x,s", GRID)
def test_implied_v_round_trip_mpmath(x, s):
    with mp.workdps(60):
        ref = _b_mp(x, s)
        if ref < mp.mpf("1e-290"):
            pytest.skip("prezzo sotto il campo utile")
        beta = float(ref)
        c = beta * math.exp(-0.5 * x)
        v = t1_lbr.implied_v(x, c)
        # radice esatta per il beta double effettivo: confronto relativo con tolleranza da condizionamento
        vega = mp.npdf(mp.mpf(x) / s + mp.mpf(s) / 2) * mp.exp(mp.mpf(x) / 2)
        kappa = max(1, abs(ref / (s * vega)))
        assert abs(v / s - 1) <= 32 * kappa * 2.0 ** -52 + 1e-300


def test_signals_map_to_nan():
    assert math.isnan(t1_lbr.implied_v(-0.1, -1e-3 * math.exp(0.05)))      # sotto l'intrinseco
    assert math.isnan(t1_lbr.implied_v(-0.1, 2.0 * math.exp(0.05)))        # sopra il massimo
    with pytest.raises(ValueError):
        t1_lbr.implied_v(-0.1, 0.01, iterations=1)

