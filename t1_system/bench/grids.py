"""Griglie di benchmark di LF2026 v3, App. A.1 (p. 13, LaTeX righe 1040-1090) e stress test aggiuntivi etichettati.

Costruzione (LF2026 App. A.1, "Normalisation and dataset construction"): F = S e^{rT}, F* = min(F,K), K* = max(F,K),
e^x = F*/K*, x = ln(e^x), v_ref = sigma sqrt(T); prezzo = Black OTM normalizzato in multiprecisione a v_ref,
arrotondato a double; filtri: ln c finito, -708 <= ln c <= -1e-15, c in (0,1). Tutte call (ITM via parity OTM).

Dataset riprodotti per intero: CLY-3D, CLY-20, CLY-80, Jackel, Market, Stress, HighVol. CLY-3D applica il filtro
"prezzo > 1e-20" di LF2026 dal 2026-11-21; i casi esclusi restano come "EXTRA-CLY3D-tail". Le griglie CLY sono descritte
solo in LF2026 App. A.1 ("comparison script"): non compaiono nel paper di Cui–Liu–Yao (2025).
Corners: il paper specifica completamente SOLO la griglia near-ATM small-price (gli altri sottoinsiemi non danno T e
sigma): si riproduce solo quella -> "Corners-nearATM (parziale)".
Stress test aggiuntivi (NON dal paper, etichettati "EXTRA-*"): saturazione, scadenze brevissime, ATM esatto,
log-moneyness microscopica, deep OTM estremo.
"""
import math

import numpy as np

from t1_system.engine.accuracy import black_c


def linspace(a, b, n):
    return [float(v) for v in np.linspace(a, b, n)]


def _cases(name, S, r, Ks, Ts, sigmas, source="LF2026 App. A.1", extra_filter=None):
    out = []
    for K in Ks:
        for T in Ts:
            for sig in sigmas:
                F = S * math.exp(r * T)
                ex = min(F, K) / max(F, K)
                x = math.log(ex)
                v = sig * math.sqrt(T)
                out.append(dict(dataset=name, source=source, S=S, r=r, K=K, T=T, sigma=sig, x=x, v_ref=v))
    return out


def raw_grids():
    g = {}
    g["CLY-3D"] = _cases("CLY-3D", 100, 0.03, linspace(105, 800, 40), linspace(0.01, 2, 40), linspace(0.01, 0.99, 40))
    g["CLY-20"] = _cases("CLY-20", 100, 0.03, linspace(105, 180, 40), linspace(0.1, 2, 40), [0.20])
    g["CLY-80"] = _cases("CLY-80", 100, 0.03, linspace(105, 800, 40), linspace(0.1, 2, 40), [0.80])
    g["Jackel"] = _cases("Jackel", 100, 0.0, [100 * k for k in linspace(0.5, 8, 30)], [0.01, 0.1, 0.25, 0.5, 1, 2],
                         linspace(0.02, 4, 30))
    g["Market"] = _cases("Market", 100, 0.03, [100 * k for k in linspace(0.7, 1.5, 30)],
                         [1 / 252, 5 / 252, 21 / 252, 63 / 252, 0.5, 1, 2, 5], linspace(0.05, 1.5, 30))
    g["Corners-nearATM"] = _cases("Corners-nearATM", 100, 0.0, [100.5, 101, 102, 105, 110], [0.001, 0.005, 0.01],
                                  [0.005, 0.01, 0.02, 0.05], source="LF2026 App. A.1 (solo griglia near-ATM; parziale)")
    g["Stress"] = _cases("Stress", 100, 0.03, [101, 102, 103, 110, 150, 200, 500, 1000, 2000, 5000, 10000,
                                               10, 20, 50, 80, 90, 95, 98, 99],
                         [0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1, 2, 5, 10],
                         [0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.50, 0.80, 0.99])
    g["HighVol"] = _cases("HighVol", 100, 0.0, [1, 2, 3, 4], [1, 2, 3, 5, 7, 10], [0.5, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5])
    # ---- stress test aggiuntivi, NON dal paper
    g["EXTRA-saturation"] = _cases("EXTRA-saturation", 100, 0.0, [100.01, 101, 110, 200], [5, 10, 30],
                                   [2.0, 3.0, 4.0, 5.0], source="aggiuntivo (non LF2026)")
    g["EXTRA-shortT"] = _cases("EXTRA-shortT", 100, 0.0, [99, 99.9, 100.1, 101, 105], [1e-5, 1e-4, 1 / 365 / 24],
                               [0.05, 0.2, 1.0], source="aggiuntivo (non LF2026)")
    g["EXTRA-ATM"] = _cases("EXTRA-ATM", 100, 0.0, [100.0], [1e-4, 0.01, 0.25, 1, 10], [0.001, 0.01, 0.2, 1.0, 3.0],
                            source="aggiuntivo (non LF2026)")
    g["EXTRA-microATM"] = [dict(dataset="EXTRA-microATM", source="aggiuntivo (dominio microscopico, LF2026 App. B.1)", S=1, r=0, K=math.exp(-x),
                                T=1, sigma=v, x=x, v_ref=v)
                           for x in (0.0, -1e-12, -5e-9) for v in (1e-9, 1e-7, 1e-6, 2e-6)]
    g["EXTRA-deepOTM"] = [dict(dataset="EXTRA-deepOTM", source="aggiuntivo (non LF2026)", S=1, r=0, K=math.exp(-x),
                               T=1, sigma=v, x=x, v_ref=v)
                          for x in (-50.0, -200.0, -600.0) for v in (0.5, 2.0, 10.0, 30.0)]
    return g


def build(datasets=None, filter_paper=True):
    """Restituisce i casi con c (double) e flag di filtro. c calcolato in multiprecisione e arrotondato."""
    out = []
    for name, cases in raw_grids().items():
        if datasets and name not in datasets:
            continue
        for cs in cases:
            c = float(black_c(cs["x"], cs["v_ref"]))
            cs["c"] = c
            ok = 0.0 < c < 1.0 and math.isfinite(math.log(c)) if c > 0 else False
            if ok and not name.startswith("EXTRA-"):     # filtri del paper solo sui dataset del paper
                lc = math.log(c)
                ok = -708.0 <= lc <= -1e-15
            if ok and name == "HighVol":
                ok = lc <= -0.05
            if ok and name == "CLY-3D" and below_cly_price_floor(cs):
                # LF2026 App. A.1: CLY-3D "filtered at price 1e-20". Fino al 2026-11-16 il filtro mancava
                # (60 454 casi invece di 51 321): i casi sotto soglia restano come stress test etichettato.
                cs["dataset"] = "EXTRA-CLY3D-tail"
                cs["source"] = "aggiuntivo: casi CLY-3D sotto il filtro di prezzo 1e-20 di LF2026"
            cs["kept"] = ok
            out.append(cs)
    return out


CLY_PRICE_FLOOR = 1e-20


def below_cly_price_floor(cs):
    """True se il prezzo OTM non scontato F*·c è <= 1e-20 (filtro di CLY-3D in LF2026 App. A.1).

    Con questa lettura del filtro restano 51 323 casi contro i 51 321 dichiarati da LF2026 (Table 3):
    la differenza di 2 casi non è spiegata (soglia sul prezzo scontato o arrotondamenti).
    """
    F = cs["S"] * math.exp(cs["r"] * cs["T"])
    return cs["c"] * min(F, cs["K"]) <= CLY_PRICE_FLOOR
