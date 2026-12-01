"""Let's Be Rational (P. Jäckel) per T1: codice di riferimento C++ ORIGINALE, revisione 1520 (2024-02-16).

Dal 2026-11-22 (decisione ENG-22, docs/T1_DECISIONS.md). Motivo: LF2026 (ThiopheneIV+, App. C) usa le regioni del
valutatore di prezzo di Jäckel con eta = -13, cioè la versione 2024; il port Python usato prima (py_lets_be_rational 1.1.2,
non incluso in questa copia) riproduce la versione 2013–2014 (eta = -10). Per coerenza con il paper il polish del motore
e il solver di confronto `lbr` usano ora la versione 2024.

Provenienza:
  - archivio `LetsBeRational.7z` da www.jaeckel.org, scaricato dalla studentessa il 2026-11-22; il codice non è incluso nel
    repository: va scaricato ed estratto in `third_party/` (impronte in `t1_lbr/LetsBeRational_r1520.sha256`); licenza: uso, copia e distribuzione liberi conservando la nota di copyright
    ("Copyright © 2013-2024 Peter Jäckel. Permission to use, copy, modify, and distribute this software is freely
    granted, provided that this notice is preserved.").
  - compilato in locale con `t1_lbr/build_r1520.sh` (clang, -O3 -ffp-contract=fast, SENZA -Ofast): libreria
    `t1_lbr/_lib/libletsberational_r1520.dylib`, chiamata con ctypes. Sorgente non modificato (solo una copia di lavoro
    con il carattere '½' rinominato in un identificatore, come prevede il Makefile dell'autore).

Convenzioni: x = ln(F*/K*) <= 0, c = C_OTM/F* (come t1_core). Jäckel usa il prezzo normalizzato
beta = C/sqrt(F K) = c e^{x/2} (= LF2026 eq. (2)) e la volatilità totale s = sigma sqrt(T) = v.
Segnali dell'originale: -DBL_MAX (prezzo sotto l'intrinseco) e +DBL_MAX (sopra il massimo) -> qui nan.
"""
import ctypes
import math
from pathlib import Path

_LIB_DIR = Path(__file__).resolve().parent / "_lib"   # copia GitHub: .dylib (macOS) oppure .so (Linux)
_LIB_PATH = next((p for p in (_LIB_DIR / "libletsberational_r1520.dylib", _LIB_DIR / "libletsberational_r1520.so") if p.exists()),
                 _LIB_DIR / "libletsberational_r1520.dylib")
if not _LIB_PATH.exists():
    raise ImportError(f"Libreria di Jäckel non trovata: {_LIB_PATH}. Scaricare il codice (third_party/README.md) ed eseguire sh t1_lbr/build_r1520.sh")
_L = ctypes.CDLL(str(_LIB_PATH))
_D = ctypes.c_double
_L.NormalisedBlack.argtypes = [_D, _D, _D]
_L.NormalisedBlack.restype = _D
_L.NormalisedImpliedBlackVolatility.argtypes = [_D, _D, _D]
_L.NormalisedImpliedBlackVolatility.restype = _D
_L.NormalisedVega.argtypes = [_D, _D]
_L.NormalisedVega.restype = _D

VERSION = "Let's Be Rational, codice di riferimento C++ di P. Jäckel, revisione 1520 (2024-02-16)"
_DBL_MAX = 1.7976931348623157e308


def beta_from_c(x, c):
    return c * math.exp(0.5 * x)


def normalised_black_call(x, v):
    """b(x, v) di Jäckel (prezzo call normalizzato su sqrt(F K)), valutatore 2024 (regioni con eta = -13)."""
    return _L.NormalisedBlack(x, v, 1.0)


def c_from_v(x, v):
    """Prezzo OTM normalizzato su F* (convenzione t1_core) dal valutatore di Jäckel: c = b e^{-x/2}."""
    return _L.NormalisedBlack(x, v, 1.0) * math.exp(-0.5 * x)


def normalised_vega(x, v):
    return _L.NormalisedVega(x, v)


def implied_v(x, c, iterations=None):
    """Volatilità totale v dal prezzo OTM normalizzato c (call OTM, x <= 0), con il numero di iterazioni di default
    dell'originale. nan se l'originale segnala prezzo sotto l'intrinseco o sopra il massimo."""
    if iterations is not None:
        raise ValueError("Il numero di iterazioni non è modificabile nella libreria compilata (default di Jäckel)")
    v = _L.NormalisedImpliedBlackVolatility(beta_from_c(x, c), x, 1.0)
    return v if abs(v) < _DBL_MAX else math.nan
