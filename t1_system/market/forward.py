"""Forward F e fattore di sconto D per ogni (sottostante, scadenza).

Modi (configurazione `forward_mode`):
  given   F e D presi dalla quotazione (D anche da r se assente)
  carry   F = S exp((r - q) T), D = exp(-r T)                  (richiede spot e rate; q = 0 se assente)
  parity  F stimato dalla put-call parity sulle coppie call/put dello stesso strike con bid/ask validi:
          F_K = K + (C_mid - P_mid) / D, aggregato con la MEDIANA sulle coppie più vicine all'ATM (D richiesto);
          è una stima statistica: si riportano il numero di coppie e la dispersione (scarto assoluto mediano).
  auto    given se disponibile, altrimenti carry, altrimenti parity.
"""
import math
from statistics import median


def _finite(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def discount_of(q):
    if _finite(q.discount_factor):
        return q.discount_factor, "given"
    if _finite(q.rate):
        return math.exp(-q.rate * q.T), "rate"
    return None, None


def forward_given(q):
    return (q.forward, "given") if _finite(q.forward) else (None, None)


def forward_carry(q):
    if _finite(q.spot) and _finite(q.rate):
        qd = q.dividend_yield if _finite(q.dividend_yield) else 0.0
        return q.spot * math.exp((q.rate - qd) * q.T), "carry"
    return None, None


def forward_parity(group, D, n_nearest=6):
    """group: quotazioni della stessa scadenza; restituisce (F, info) o (None, info)."""
    by_k = {}
    for q in group:
        if _finite(q.bid) and _finite(q.ask) and q.ask >= q.bid >= 0 and (q.exercise_style or "").lower() == "european":
            by_k.setdefault(q.strike, {})[q.option_type] = 0.5 * (q.bid + q.ask)
    pairs = [(k, v["call"], v["put"]) for k, v in by_k.items() if "call" in v and "put" in v]
    if not pairs or not (D and D > 0):
        return None, {"pairs": len(pairs)}
    est = [k + (c - p) / D for k, c, p in pairs]
    f0 = median(est)
    nearest = sorted(pairs, key=lambda t: abs(t[0] - f0))[:n_nearest]
    est = [k + (c - p) / D for k, c, p in nearest]
    F = median(est)
    mad = median([abs(e - F) for e in est])
    return F, {"pairs": len(pairs), "used": len(nearest), "mad": mad}


def _consistent(group, fn):
    """Valore di fn sulle quotazioni del gruppo: il primo disponibile, purché tutte le quotazioni che lo forniscono
    concordino (tolleranza relativa 1e-12). Valori discordanti -> (None, None, True): mai una scelta silenziosa."""
    vals = [(v, s) for v, s in (fn(q) for q in group) if v is not None]
    if not vals:
        return None, None, False
    v0, s0 = vals[0]
    if any(abs(v - v0) > 1e-12 * max(1.0, abs(v0)) for v, _ in vals):
        return None, None, True
    return v0, s0, False


def resolve(group, mode):
    """(F, D, info) per un gruppo di quotazioni con stessa scadenza e sottostante."""
    D, d_src, d_conf = _consistent(group, discount_of)
    info = {"discount_source": d_src}
    if d_conf:
        info["discount_conflict"] = True
    order = {"given": [forward_given], "carry": [forward_carry], "parity": [], "auto": [forward_given, forward_carry]}[mode]
    for fn in order:
        F, src, conf = _consistent(group, fn)
        if conf:
            info["forward_conflict"] = True
            info["forward_source"] = None
            return None, D, info
        if F is not None:
            info["forward_source"] = src
            return F, D, info
    if mode in ("parity", "auto"):
        F, pinfo = forward_parity(group, D)
        info.update({"forward_source": "parity" if F is not None else None, "parity": pinfo})
        return F, D, info
    info["forward_source"] = None
    return None, D, info
