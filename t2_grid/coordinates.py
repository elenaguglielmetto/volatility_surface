"""T2 — coordinate della smile: log-forward-moneyness, varianza totale, d1/d2, delta, griglia in delta di riferimento.

Fonti (specifica: method_specs/T2_COORDINATES_GRID_SPEC.md):
  [M2023]  A. Mingone, "Smiles in delta", arXiv:2209.00406v1 (2022; Quantitative Finance 23(12), 2023).
           §2 p. 2: k = log-forward-moneyness (strike F e^k), d_{1,2}(k, s) = -k/(s sqrt T) ± s sqrt T / 2,
           eq. (1) p. 2: delta(k) := N(d1(k, sigma(k)));  Remark 2.1 p. 2: k = (-N^{-1}(delta) + s sqrt T/2) s sqrt T.
           Remark 2.4 p. 4 (condizioni necessarie di Fukasawa): niente arbitraggio butterfly => k -> d1(k), k -> d2(k)
           strettamente decrescenti.  Lemma 4.1 p. 6 e Proposition 4.2 p. 7: la smile in strike si trasforma in
           modo univoco in una smile in delta (e ritorno) se k -> d1(k, sigma(k)) è strettamente decrescente e suriettiva.
  [GJ2014] J. Gatheral, A. Jacquier, "Arbitrage-free SVI volatility surfaces", arXiv:1204.0646v4: varianza totale
           w(k, t) = sigma^2 t (§1, Notations, p. 2).
  [MM2023] C. Martini, A. Mingone, arXiv:2306.16346v1, §3.1.1 p. 5 (griglia in delta preferita: in k è "triangolare")
           e §6.3 p. 26 (17 punti di delta da 0.015 a 0.985, k calcolato con una volatilità "simbolica" 0.1).

Scelte nostre (dichiarate nella specifica): spaziatura uniforme dei 17 punti (il paper dà solo estremi e numero);
la delta è la delta forward non scontata della call, come in [M2023] eq. (1).
"""
import math

import numpy as np
from scipy.special import ndtr, ndtri


def log_moneyness(strike, forward):
    """k = ln(K / F) [M2023 §2]."""
    return np.log(np.asarray(strike, float) / np.asarray(forward, float))


def total_variance(sigma, T):
    """w = sigma^2 T [GJ2014 §1]."""
    return np.asarray(sigma, float) ** 2 * np.asarray(T, float)


def d1(k, sigma, T):
    s = np.asarray(sigma, float) * np.sqrt(np.asarray(T, float))
    return -np.asarray(k, float) / s + 0.5 * s


def d2(k, sigma, T):
    s = np.asarray(sigma, float) * np.sqrt(np.asarray(T, float))
    return -np.asarray(k, float) / s - 0.5 * s


def call_delta(k, sigma, T):
    """delta(k) = N(d1(k, sigma(k))) [M2023 eq. (1)]: delta forward (non scontata) della call."""
    return ndtr(d1(k, sigma, T))


def k_from_delta(delta, sigma, T):
    """Inversa puntuale [M2023 Remark 2.1]: k = (-N^{-1}(delta) + s/2) s, con s = sigma sqrt T."""
    s = np.asarray(sigma, float) * np.sqrt(np.asarray(T, float))
    return (-ndtri(np.asarray(delta, float)) + 0.5 * s) * s


def reference_delta_grid(n=17, lo=0.015, hi=0.985):
    """Punti di delta della griglia [MM2023 §6.3]: 17 punti da 0.015 a 0.985 (spaziatura uniforme: scelta nostra)."""
    return np.linspace(lo, hi, n)


def reference_k_grid(T, deltas, sigma_ref=0.1):
    """k dei nodi per una scadenza T con volatilità di riferimento costante [MM2023 §6.3 + M2023 Remark 2.1].

    Con sigma_ref costante la mappa delta -> k è deterministica: la griglia è fissa in (T, delta_ref) e
    "triangolare" in (T, k) [MM2023 §3.1.1]. Non è la delta di mercato dei nodi (quella dipende dalla smile).
    """
    return k_from_delta(np.asarray(deltas, float), sigma_ref, T)


def monotonicity_report(k, sigma, T, rtol=0.0):
    """Controllo empirico delle condizioni necessarie di Fukasawa [M2023 Remark 2.4] su una smile osservata.

    Ordina per k e verifica che d1 e d2 siano strettamente decrescenti. Con dati discreti è solo una condizione
    necessaria (non implica assenza di arbitraggio) e si controlla solo tra punti osservati consecutivi.
    """
    k = np.asarray(k, float)
    sigma = np.asarray(sigma, float)
    o = np.argsort(k)
    k, sigma = k[o], sigma[o]
    a, b = d1(k, sigma, T), d2(k, sigma, T)
    da, db = np.diff(a), np.diff(b)
    tol_a = rtol * np.maximum(np.abs(a[:-1]), 1.0)
    tol_b = rtol * np.maximum(np.abs(b[:-1]), 1.0)
    bad1 = np.flatnonzero(da >= -tol_a)
    bad2 = np.flatnonzero(db >= -tol_b)
    return {"n": int(k.size), "d1_decreasing": bool(bad1.size == 0), "d2_decreasing": bool(bad2.size == 0),
            "d1_violations": int(bad1.size), "d2_violations": int(bad2.size),
            "delta_range": [float(ndtr(a[-1])), float(ndtr(a[0]))] if k.size else None}


def k_of_delta_on_smile(delta, smile_sigma, k_lo, k_hi, T, tol=1e-14, maxit=200):
    """k tale che N(d1(k, sigma(k))) = delta sulla smile interpolata sigma(.) definita in [k_lo, k_hi].

    Richiede k -> d1(k, sigma(k)) strettamente decrescente sull'intervallo [M2023 Lemma 4.1]: allora la soluzione,
    se delta è nell'immagine dell'intervallo, è unica. Bisezione su k (robusta; nessuna derivata della smile).
    Restituisce nan se delta è fuori dall'immagine (nessuna estrapolazione).
    """
    f = lambda kk: float(ndtr(d1(kk, smile_sigma(kk), T))) - delta
    flo, fhi = f(k_lo), f(k_hi)
    if not (flo >= 0 >= fhi):
        return math.nan
    a, b = k_lo, k_hi
    for _ in range(maxit):
        m = 0.5 * (a + b)
        fm = f(m)
        if fm > 0:
            a = m
        else:
            b = m
        if b - a <= tol * max(1.0, abs(m)):
            break
    return 0.5 * (a + b)
