"""T2 — pipeline: record T1 (una riga per opzione) -> coordinate, smile per scadenza, griglia, controlli, diagnostica.

Ingresso: i record esportati da `t1.py optionmetrics` (t1_iv_optionmetrics.{parquet,csv}) o record sintetici con gli
stessi campi: obs_date, exdate, settlement_ampm, T, strike, option_type, forward, discount_factor, price_bid,
price_ask, price_mid, e (se presenti) sigma_mid, status_mid, selected, blocking.

Due percorsi per il forward (mai sostituiti in silenzio):
  forward="given"   forward della riga (in T1: Forward Price di OptionMetrics). Le IV sono quelle di T1 (sigma_mid
                    delle gambe OTM selezionate con stato OK); se mancano si calcolano con il motore T1.
  forward="parity"  forward implicito dalla put–call parity (t2_grid.forward, metodo configurabile) per gruppo;
                    le IV vanno RICALCOLATE dagli stessi prezzi con il nuovo forward (la IV dipende da F), e la gamba
                    OTM si sceglie rispetto al nuovo F. Si usa il motore di produzione T1, non modificato.
"""
import math
from collections import defaultdict

import numpy as np

from t1_system.engine.api import ENGINE_VERSION, implied_volatility
from t2_grid import arbitrage, coordinates as C, forward as FW
from t2_grid.grid import GridSpec, build_smiles, grid_values
from t2_grid.smile import normalized_call

T2_VERSION = "t2_grid 1.0.0 (2026-12-02)"


def _f(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return math.nan
    return v


def _is_true(v):
    return v is True or v == 1 or str(v).strip().lower() in ("true", "1")


def group_records(records):
    g = defaultdict(list)
    for r in records:
        g[(str(r.get("obs_date")), str(r.get("exdate")), str(r.get("settlement_ampm", "")))].append(r)
    return g


def resolve_forward(recs, mode="given", method="median_near_atm", n_nearest=6):
    """(F, D, info) per un gruppo. D è sempre quello della riga (curva zero in T1): lo sconto non è stimato qui,
    tranne che come diagnostica nel metodo ols_regression."""
    Ds = {round(_f(r.get("discount_factor")), 15) for r in recs if math.isfinite(_f(r.get("discount_factor")))}
    Fs = {round(_f(r.get("forward")), 10) for r in recs if math.isfinite(_f(r.get("forward")))}
    D = Ds.pop() if len(Ds) == 1 else math.nan
    info = {"mode": mode, "discount_unique": len(Ds) == 0}
    F_given = Fs.pop() if len(Fs) == 1 else math.nan
    info["F_given"] = F_given
    if mode == "given":
        return F_given, D, info
    K, Cb, Ca, Pb, Pa = FW.pairs_from_records(recs)
    est = FW.estimate(K, Cb, Ca, Pb, Pa, D, method=method, n_nearest=n_nearest)
    info["parity"] = est
    return est["F"], D, info


def slice_observations(recs, F, D, mode, solver="production", positive_bid=False):
    """Osservazioni di una scadenza: una per strike, gamba OTM rispetto a F, con IV e coordinate."""
    T = _f(recs[0].get("T"))
    by_k = defaultdict(dict)
    for r in recs:
        by_k[_f(r.get("strike"))][r.get("option_type")] = r
    obs = []
    for K, legs in sorted(by_k.items()):
        if not (math.isfinite(K) and K > 0 and math.isfinite(F) and F > 0):
            continue
        typ = "call" if K >= F else "put"
        r = legs.get(typ)
        if r is None:
            continue
        sigma, src = math.nan, ""
        if positive_bid and not _f(r.get("price_bid")) > 0:
            continue                                            # campione allineato tra i due percorsi (bid > 0)
        if mode == "given" and _is_true(r.get("selected")) and str(r.get("status_mid", "")).startswith("OK") \
                and not _is_true(r.get("blocking")) and math.isfinite(_f(r.get("sigma_mid"))):
            sigma, src = _f(r.get("sigma_mid")), "t1"
        elif "status_mid" in r and mode == "given":
            continue                                            # T1 ha escluso o bloccato la quotazione: si rispetta
        else:
            p = _f(r.get("price_mid"))
            if not (math.isfinite(p) and p > 0 and _f(r.get("price_bid")) > 0):
                continue                                        # bid nullo: prezzo medio non informativo (scelta T2)
            res = implied_volatility(typ, p, F, K, T, D, solver=solver)
            if not res.status.startswith("OK"):
                continue
            sigma, src = res.sigma, "reinverted"
        k = math.log(K / F)
        obs.append(dict(T=T, strike=K, option_type=typ, k=k, sigma=sigma, w=sigma * sigma * T,
                        delta=float(C.call_delta(k, sigma, T)), d1=float(C.d1(k, sigma, T)), iv_source=src,
                        sigma_true=r.get("sigma_true")))
    return obs


def run(records, spec=None, forward_mode="given", parity_method="interval_trimmed", n_nearest=6, check_grid=True,
        positive_bid=False):
    spec = spec or GridSpec()
    groups = group_records(records)
    by_date = defaultdict(list)
    diag = {"t2_version": T2_VERSION, "t1_engine": ENGINE_VERSION, "forward_mode": forward_mode,
            "parity_method": parity_method if forward_mode == "parity" else None, "smile_method": spec.smile_method,
            "positive_bid_only": positive_bid,
            "grid": {"coordinate": spec.coordinate, "tau_days": list(spec.tau_days)}, "groups": 0,
            "groups_without_forward": 0, "slices": []}
    all_obs = []
    for (d, ex, st), recs in sorted(groups.items()):
        diag["groups"] += 1
        F, D, finfo = resolve_forward(recs, forward_mode, parity_method, n_nearest)
        if not (math.isfinite(F) and math.isfinite(D)):
            diag["groups_without_forward"] += 1
            continue
        obs = slice_observations(recs, F, D, forward_mode, positive_bid=positive_bid)
        if len(obs) < 2:
            continue
        T = obs[0]["T"]
        mono = C.monotonicity_report([o["k"] for o in obs], [o["sigma"] for o in obs], T)
        for o in obs:
            o.update(obs_date=d, exdate=ex, settlement=st, forward=F, discount=D)
        all_obs.extend(obs)
        by_date[d].append(dict(T=T, k=[o["k"] for o in obs], sigma=[o["sigma"] for o in obs]))
        par = finfo.get("parity", {})
        diag["slices"].append(dict(obs_date=d, exdate=ex, T=T, n=len(obs), F=F, F_given=finfo.get("F_given"),
                                   parity_pairs=par.get("pairs"), parity_share_consistent=par.get("share_pairs_consistent"),
                                   d1_decreasing=mono["d1_decreasing"], d2_decreasing=mono["d2_decreasing"],
                                   d1_violating_pairs=mono["d1_violations"], d2_violating_pairs=mono["d2_violations"],
                                   k_min=min(o["k"] for o in obs), k_max=max(o["k"] for o in obs)))
    grid_rows, checks = [], []
    for d, slices in sorted(by_date.items()):
        smiles = build_smiles(slices, spec.smile_method)
        rows = grid_values(smiles, spec)
        for r in rows:
            r["obs_date"] = d
        grid_rows.extend(rows)
        if check_grid:
            ok = [r for r in rows if math.isfinite(r["sigma"])]
            if ok:
                res = arbitrage.check([r["tau"] for r in ok], [math.exp(r["k"]) for r in ok],
                                      [normalized_call(r["k"], r["sigma"], r["tau"]) for r in ok])
                res["obs_date"] = d
                checks.append(res)
    diag["grid_checks"] = checks
    diag["n_observations"] = len(all_obs)
    diag["n_grid_nodes"] = len(grid_rows)
    diag["n_grid_nodes_filled"] = sum(math.isfinite(r["sigma"]) for r in grid_rows)
    return all_obs, grid_rows, diag


def leave_one_out(observations, methods, every=4):
    """Errore di previsione fuori campione sui dati stessi (nessuna verità necessaria): per ogni scadenza si toglie un
    punto interno su `every`, lo si prevede con la smile costruita sugli altri e si confronta con la IV osservata.
    Restituisce {metodo: lista di |sigma_prevista - sigma_osservata|} e il numero di previsioni non riuscite."""
    from t2_grid.smile import Smile
    by = defaultdict(list)
    for o in observations:
        by[(o["obs_date"], o["exdate"], o["settlement"])].append(o)
    out = {m: [] for m in methods}
    fails = {m: 0 for m in methods}
    for obs in by.values():
        obs = sorted(obs, key=lambda o: o["k"])
        if len(obs) < 5:
            continue
        k = np.array([o["k"] for o in obs]); s = np.array([o["sigma"] for o in obs]); T = obs[0]["T"]
        for i in range(1, len(obs) - 1, every):
            kk, ss = np.delete(k, i), np.delete(s, i)
            for m in methods:
                p = Smile(kk, ss, T, m)(k[i])
                if math.isfinite(p):
                    out[m].append(abs(p - s[i]))
                else:
                    fails[m] += 1
    return out, fails
