"""T2 — forward implicito dalla put–call parity: stime per strike e metodi di aggregazione a confronto.

Relazione di partenza (opzioni europee, stesso strike K e stessa scadenza T, prezzi scontati pagati oggi):
    C(K,T) - P(K,T) = D(T) [F(T) - K]   =>   F_K = K + (C - P) / D.
È la put–call parity, vincolo di non arbitraggio statico tra call e put europee [CRW2020 §2, nota 1 p. 4;
usata per stimare forward e sconto da MM2023 §6.3 p. 26, "put-call-parity on mid prices ... for each quoted maturity
having at least two put-call couples"]. MM2023 non specifica la procedura di aggregazione.

Cosa c'era in T1: t1_system/market/forward.py::forward_parity (mediana delle F_K sulle 6 coppie più vicine
all'ATM, prezzi medi, D dato). Qui è riusato SENZA modifiche come metodo "median_near_atm" e confrontato con:
  wls_spread     media pesata delle F_K con pesi 1/h_K^2, h_K = semi-ampiezza dell'intervallo di parità da bid/ask
                 (proxy dell'incertezza della singola stima: scelta nostra, motivata nella specifica)
  ols_regression regressione lineare C_mid - P_mid = a + b K sulle coppie vicine all'ATM: D = -b, F = a / D
                 (stima congiunta di forward e sconto, come in MM2023 §6.3; procedura esatta nostra)
  interval       intersezione degli intervalli di parità [lo_K, hi_K] con
                 lo_K = K + (C_bid - P_ask)/D,  hi_K = K + (C_ask - P_bid)/D   (derivazione diretta dalla parità:
                 ogni F fuori da un intervallo consentirebbe un arbitraggio eseguibile ai prezzi bid/ask, a costi
                 nulli); punto medio dell'intersezione, o nessuna stima se l'intersezione è vuota.
  interval_consensus  variante robusta nostra di "interval": il tratto di forward contenuto nel MAGGIOR NUMERO di
                 intervalli di parità (con quotazioni corrette il vero F sta in tutti; una coppia anomala ne esce),
                 punto medio del tratto; si riporta la quota di coppie coerenti. Nessuna fonte: scelta nostra,
                 giustificata dalla derivazione sopra e verificata nel benchmark sintetico (E1).
  interval_trimmed    variante robusta nostra: limiti dell'intersezione presi escludendo la quota `trim` (default 5%,
                 almeno uno per lato se ci sono >= 10 coppie) dei limiti più estremi: L = (t+1)-esimo lo più grande,
                 H = (t+1)-esimo hi più piccolo. Una coppia anomala sposta un solo limite e viene esclusa.
                 Se anche così l'intersezione è vuota si ripiega su interval_consensus (segnalato in `fallback`).
Nessun metodo è assunto migliore a priori: il confronto è nell'esperimento E1 di t2_grid/bench/run_bench.py.
"""
import math
from types import SimpleNamespace

import numpy as np

from t1_system.market.forward import forward_parity as t1_forward_parity

METHODS = ("median_near_atm", "wls_spread", "ols_regression", "interval", "interval_consensus", "interval_trimmed")


def _ok(*v):
    return all(x is not None and isinstance(x, (int, float)) and math.isfinite(x) for x in v)


def pairs_from_records(records):
    """Coppie call/put per strike da record T1 dello STESSO gruppo (stessa data, scadenza e regolamento).

    record: dict con option_type, strike, price_bid, price_ask. Si tengono solo strike con entrambe le gambe e
    bid/ask validi (0 <= bid <= ask). Restituisce array ordinati per strike: K, Cb, Ca, Pb, Pa.
    """
    legs = {}
    for r in records:
        b, a = r.get("price_bid"), r.get("price_ask")
        if not _ok(b, a) or not (0 <= b <= a):
            continue
        legs.setdefault(float(r["strike"]), {})[r["option_type"]] = (float(b), float(a))
    ks = sorted(k for k, v in legs.items() if "call" in v and "put" in v)
    K = np.array(ks)
    Cb = np.array([legs[k]["call"][0] for k in ks])
    Ca = np.array([legs[k]["call"][1] for k in ks])
    Pb = np.array([legs[k]["put"][0] for k in ks])
    Pa = np.array([legs[k]["put"][1] for k in ks])
    return K, Cb, Ca, Pb, Pa


def strike_estimates(K, Cb, Ca, Pb, Pa, D):
    """F_K da prezzi medi e intervallo di parità [lo_K, hi_K] per ogni coppia."""
    Cm, Pm = 0.5 * (Cb + Ca), 0.5 * (Pb + Pa)
    F = K + (Cm - Pm) / D
    lo = K + (Cb - Pa) / D
    hi = K + (Ca - Pb) / D
    return F, lo, hi


def _nearest(K, F0, n):
    if n is None or n >= K.size:
        return np.arange(K.size)
    return np.sort(np.argsort(np.abs(K - F0))[:n])


def estimate(K, Cb, Ca, Pb, Pa, D, method="median_near_atm", n_nearest=6, trim=0.05):
    """Forward implicito con il metodo indicato. Restituisce dict con F (o nan), D usato e diagnostica."""
    out = {"method": method, "pairs": int(K.size), "F": math.nan, "D": D}
    if K.size == 0 or not (D and D > 0):
        out["reason"] = "no_pairs" if K.size == 0 else "no_discount"
        return out
    Fk, lo, hi = strike_estimates(K, Cb, Ca, Pb, Pa, D)
    F0 = float(np.median(Fk))
    if method == "median_near_atm":
        # riuso del codice T1 invariato: oggetti minimi con i campi letti da forward_parity
        g = []
        for k, cb, ca, pb, pa in zip(K, Cb, Ca, Pb, Pa):
            g.append(SimpleNamespace(strike=float(k), option_type="call", bid=float(cb), ask=float(ca), exercise_style="european"))
            g.append(SimpleNamespace(strike=float(k), option_type="put", bid=float(pb), ask=float(pa), exercise_style="european"))
        F, info = t1_forward_parity(g, D, n_nearest=n_nearest)
        out.update(F=F if F is not None else math.nan, used=info.get("used"), mad=info.get("mad"))
    elif method == "wls_spread":
        idx = _nearest(K, F0, n_nearest)
        h = 0.5 * (hi[idx] - lo[idx])
        good = h > 0
        if not good.any():                                   # spread nulli: pesi uguali
            w = np.ones(idx.size)
        else:
            hmin = h[good].min()
            w = 1.0 / np.maximum(h, hmin) ** 2
        out.update(F=float(np.sum(w * Fk[idx]) / np.sum(w)), used=int(idx.size))
    elif method == "ols_regression":
        idx = _nearest(K, F0, n_nearest)
        if idx.size < 2 or np.ptp(K[idx]) == 0:
            out["reason"] = "too_few_pairs"
            return out
        y = 0.5 * (Cb[idx] + Ca[idx]) - 0.5 * (Pb[idx] + Pa[idx])
        b, a = np.polyfit(K[idx], y, 1)
        Dhat = -b
        if not Dhat > 0:
            out["reason"] = "non_positive_discount"
            return out
        out.update(F=float(a / Dhat), D_estimated=float(Dhat), used=int(idx.size))
    elif method == "interval":
        L, H = float(np.max(lo)), float(np.min(hi))
        tol = 1e-12 * max(abs(L), 1.0)                       # arrotondamento con spread nulli (dati esatti)
        out.update(interval=[L, H], feasible=bool(L <= H + tol))
        if L <= H + tol:
            out["F"] = 0.5 * (L + H)
        else:
            out["reason"] = "empty_intersection"
    elif method == "interval_trimmed":
        n = K.size
        tt = max(1, int(trim * n)) if n >= 10 else 0
        L, H = float(np.sort(lo)[-1 - tt]), float(np.sort(hi)[tt])
        tol = 1e-12 * max(abs(L), 1.0)
        out.update(interval=[L, H], trimmed_per_side=tt, feasible=bool(L <= H + tol))
        if L <= H + tol:
            out["F"] = 0.5 * (L + H)
        else:                                                  # anche togliendo gli estremi: ripiego sul consenso
            cons = estimate(K, Cb, Ca, Pb, Pa, D, method="interval_consensus")
            out.update(F=cons["F"], fallback="interval_consensus", consensus_share=cons.get("consensus_share"))
    elif method == "interval_consensus":
        ev = sorted([(float(x), 0) for x in lo] + [(float(x), 1) for x in hi])   # a pari valore: apertura prima
        best, depth, seg = -1, 0, None
        for i, (x, kind) in enumerate(ev):
            depth += 1 if kind == 0 else -1
            if kind == 0 and depth > best:
                best, seg = depth, (x, ev[i + 1][0] if i + 1 < len(ev) else x)
        out.update(interval=list(seg), consensus_pairs=int(best), consensus_share=float(best / K.size))
        out["F"] = 0.5 * (seg[0] + seg[1])
    else:
        raise ValueError(f"metodo sconosciuto: {method}")
    if math.isfinite(out["F"]):
        inside = (lo <= out["F"]) & (out["F"] <= hi)
        out["share_pairs_consistent"] = float(inside.mean())
        out["dispersion_mad"] = float(np.median(np.abs(Fk - out["F"])))
    return out
