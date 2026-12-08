"""T2 da riga di comando. Sui dati reali stampa SOLO aggregati; i file per scadenza restano nella cartella --out locale.

    python -m t2_grid synthetic --out DIR
    python -m t2_grid grid --results DIR_T1 --out DIR [--forward given|parity] [--parity-method M] [--smile M]
                           [--coordinate delta_ref|k]
    python -m t2_grid forward-compare --results DIR_T1 --out DIR

DIR_T1 è la cartella prodotta da `t1.py optionmetrics` (t1_iv_optionmetrics.parquet o .csv): letta in sola lettura.
"""
import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from t1_system.engine.api import implied_volatility
from t2_grid import forward as FW
from t2_grid.grid import GridSpec
from t2_grid.pipeline import T2_VERSION, group_records, resolve_forward, run
from t2_grid.smile import METHODS as SMILE_METHODS


def _load(results):
    import pandas as pd
    d = Path(results).expanduser()
    for name in ("t1_iv_optionmetrics.parquet", "t1_iv_optionmetrics.csv", "t1_iv.parquet", "t1_iv.csv"):
        p = d / name
        if p.exists():
            df = pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)
            return df.to_dict("records"), p.name
    raise SystemExit(f"nessun file di risultati T1 in {d}")


def _out_dir(out, results=None):
    o = Path(out).expanduser().resolve()
    if results is not None and (o == Path(results).expanduser().resolve() or Path(results).expanduser().resolve() in o.parents):
        raise SystemExit("--out non può essere dentro la cartella dei risultati T1 (sola lettura)")
    o.mkdir(parents=True, exist_ok=True)
    return o


def _q(a):
    a = np.asarray([x for x in a if x is not None and np.isfinite(x)], float)
    if not a.size:
        return {"n": 0}
    return {"n": int(a.size), "median": float(np.median(a)), "p05": float(np.quantile(a, 0.05)),
            "p95": float(np.quantile(a, 0.95)), "max_abs": float(np.max(np.abs(a)))}


def _write(o, obs, grid, diag, stem):
    import pandas as pd
    pd.DataFrame(obs).to_csv(o / f"{stem}_observations.csv", index=False)
    pd.DataFrame(grid).to_csv(o / f"{stem}_grid.csv", index=False)
    pd.DataFrame(grid).to_parquet(o / f"{stem}_grid.parquet", index=False)
    (o / f"{stem}_diagnostics.json").write_text(json.dumps(diag, indent=1, default=str), encoding="utf-8")


def _aggregate(diag, grid):
    sl = diag["slices"]
    st = defaultdict(int)
    for r in grid:
        st[r["status"]] += 1
    chk = diag["grid_checks"]
    return {"t2_version": T2_VERSION, "forward_mode": diag["forward_mode"], "parity_method": diag["parity_method"],
            "smile_method": diag["smile_method"], "groups": diag["groups"],
            "groups_without_forward": diag["groups_without_forward"], "slices": len(sl),
            "observations": diag["n_observations"],
            "slices_d1_decreasing_share": float(np.mean([s["d1_decreasing"] for s in sl])) if sl else None,
            "slices_d2_decreasing_share": float(np.mean([s["d2_decreasing"] for s in sl])) if sl else None,
            "d1_violating_pair_share": float(sum(s["d1_violating_pairs"] for s in sl) / max(1, sum(s["n"] - 1 for s in sl))) if sl else None,
            "d2_violating_pair_share": float(sum(s["d2_violating_pairs"] for s in sl) / max(1, sum(s["n"] - 1 for s in sl))) if sl else None,
            "grid_nodes": diag["n_grid_nodes"], "grid_nodes_filled": diag["n_grid_nodes_filled"],
            "positive_bid_only": diag.get("positive_bid_only"),
            "grid_status_counts": dict(st), "grid_dates": len(chk),
            "grid_dates_arbitrage_free": int(sum(c["arbitrage_free"] for c in chk)),
            "grid_butterfly_violations_total": int(sum(c["butterfly_violations"] for c in chk)),
            "grid_spread_violations_total": int(sum(c["spread_violations"] for c in chk)),
            "privacy": "solo aggregati; nessuna quotazione, strike, data o forward individuale"}


def cmd_synthetic(a):
    from t2_grid.synthetic import SSVI, Market, chain
    o = _out_dir(a.out)
    obs, grid, diag = run(chain(SSVI(), Market(mid_noise=1.0, drop_share=0.1)), GridSpec(smile_method=a.smile))
    _write(o, obs, grid, diag, "t2_synthetic")
    print(json.dumps(_aggregate(diag, grid), indent=1))


def cmd_grid(a):
    recs, src = _load(a.results)
    o = _out_dir(a.out, a.results)
    spec = GridSpec(smile_method=a.smile, coordinate=a.coordinate)
    obs, grid, diag = run(recs, spec, forward_mode=a.forward, parity_method=a.parity_method, positive_bid=a.positive_bid)
    diag["input_file"] = src
    _write(o, obs, grid, diag, f"t2_{a.forward}")
    print(json.dumps(_aggregate(diag, grid), indent=1))


def cmd_forward_compare(a):
    """Forward OptionMetrics contro forward dalla parità (tutti i metodi), effetto sulle IV e sulla griglia."""
    recs, src = _load(a.results)
    o = _out_dir(a.out, a.results)
    import pandas as pd
    rows = []
    for (d, ex, st), g in sorted(group_records(recs).items()):
        F_om, D, info = resolve_forward(g, "given")
        if not (math.isfinite(F_om) and math.isfinite(D)):
            continue
        K, Cb, Ca, Pb, Pa = FW.pairs_from_records(g)
        T = float(g[0].get("T"))
        row = dict(obs_date=d, exdate=ex, settlement=st, T=T, dte=round(T * 365), pairs=int(K.size), F_om=F_om)
        for m in FW.METHODS:
            e = FW.estimate(K, Cb, Ca, Pb, Pa, D, method=m)
            row[f"F_{m}"] = e["F"]
            row[f"diff_bp_{m}"] = (e["F"] / F_om - 1) * 1e4 if math.isfinite(e["F"]) else math.nan
            if m == "interval":
                row["interval_feasible"] = e.get("feasible")
            if m == "interval_consensus":
                row["consensus_share"] = e.get("consensus_share")
        if K.size:
            _, lo, hi = FW.strike_estimates(K, Cb, Ca, Pb, Pa, D)
            row["share_pairs_consistent_with_F_om"] = float(np.mean((lo <= F_om) & (F_om <= hi)))
            # stessa strike, call e put: con un forward coerente con la parità le due IV coincidono (prezzi medi)
            F_par = row[f"F_{a.parity_method}"]
            near = np.abs(np.log(K / F_om)) <= 0.02
            for tag, F in (("om", F_om), ("parity", F_par)):
                gaps = []
                if math.isfinite(F):
                    for k_, cb, ca, pb, pa in zip(K[near], Cb[near], Ca[near], Pb[near], Pa[near]):
                        rc = implied_volatility("call", 0.5 * (cb + ca), F, float(k_), T, D)
                        rp = implied_volatility("put", 0.5 * (pb + pa), F, float(k_), T, D)
                        if rc.status.startswith("OK") and rp.status.startswith("OK"):
                            gaps.append(rc.sigma - rp.sigma)
                row[f"callput_iv_gap_{tag}"] = gaps
        rows.append(row)
    gap_om = [g for r in rows for g in r.pop("callput_iv_gap_om", [])]
    gap_par = [g for r in rows for g in r.pop("callput_iv_gap_parity", [])]
    df = pd.DataFrame(rows)
    df.to_csv(o / "t2_forward_compare_by_slice.csv", index=False)
    # effetto sulle IV e sulla griglia: percorso dato contro parità (metodo di default)
    obs_g, grid_g, dg = run(recs, GridSpec(), forward_mode="given", check_grid=False)
    obs_p, grid_p, dp = run(recs, GridSpec(), forward_mode="parity", parity_method=a.parity_method, check_grid=False)
    key = lambda x: (x["obs_date"], x["exdate"], x["strike"])
    pm = {key(x): x for x in obs_p}
    div = [x["sigma"] - pm[key(x)]["sigma"] for x in obs_g if key(x) in pm and x["option_type"] == pm[key(x)]["option_type"]]
    gk = lambda r: (r["obs_date"], r["tau_days"], r["node"])
    gp = {gk(r): r for r in grid_p}
    dgrid = [r["sigma"] - gp[gk(r)]["sigma"] for r in grid_g if gk(r) in gp]
    # campione allineato: in entrambi i percorsi solo quotazioni con bid > 0 (nel percorso a parità è già così),
    # per separare l'effetto del forward da quello del filtro sul campione
    matched = {}
    for mode in ("given", "parity"):
        ob, gr, dg = run(recs, GridSpec(), forward_mode=mode, parity_method=a.parity_method, positive_bid=True)
        ag = _aggregate(dg, gr)
        matched[mode] = {k: ag[k] for k in ("observations", "slices_d1_decreasing_share", "slices_d2_decreasing_share",
                                             "d1_violating_pair_share", "d2_violating_pair_share", "grid_nodes_filled",
                                             "grid_dates", "grid_dates_arbitrage_free", "grid_butterfly_violations_total",
                                             "grid_spread_violations_total", "grid_status_counts")}
    # differenza di forward per data di osservazione e come differenziale di carry annualizzato (diff / T)
    m0 = a.parity_method
    by_date = {d: _q(g[f"diff_bp_{m0}"]) for d, g in df.groupby("obs_date")} if len(df) else {}
    carry = (df[f"diff_bp_{m0}"] * 1e-4 / df["T"] * 100) if len(df) else []
    by_date_carry = {d: _q(g[f"diff_bp_{m0}"] * 1e-4 / g["T"] * 100) for d, g in df.groupby("obs_date")} if len(df) else {}
    agg = {"t2_version": T2_VERSION, "input_file": src, "slices": int(len(df)),
           "matched_sample_positive_bid": matched,
           "callput_iv_gap_near_atm": {"note": "sigma(call) - sigma(put) allo stesso strike, |ln(K/F_om)| <= 0.02, prezzi medi",
                                       "with_F_om": _q(gap_om), "with_F_parity": _q(gap_par),
                                       "abs_with_F_om": _q(np.abs(gap_om)), "abs_with_F_parity": _q(np.abs(gap_par))},
           "forward_diff_bp_by_obs_date": by_date,
           "carry_diff_pct_per_year": _q(carry),
           "carry_diff_pct_per_year_by_obs_date": by_date_carry,
           "pairs_per_slice": _q(df["pairs"]) if len(df) else None,
           "forward_diff_bp_vs_om": {m: _q(df[f"diff_bp_{m}"]) for m in FW.METHODS} if len(df) else None,
           "forward_diff_bp_by_dte": {b: {m: _q(df.loc[df.dte.between(lo, hi), f"diff_bp_{m}"]) for m in FW.METHODS}
                                      for b, (lo, hi) in {"7-14": (7, 14), "15-30": (15, 30), "31-60": (31, 60),
                                                          "61-90": (61, 90)}.items()} if len(df) else None,
           "share_slices_om_forward_consistent_with_all_pairs": float(np.mean(df["share_pairs_consistent_with_F_om"] == 1.0)) if len(df) else None,
           "share_pairs_consistent_with_F_om": _q(df["share_pairs_consistent_with_F_om"]) if len(df) else None,
           "interval_feasible_share": float(np.mean(df["interval_feasible"].astype(bool))) if len(df) else None,
           "consensus_share": _q(df["consensus_share"]) if len(df) else None,
           "iv_diff_given_minus_parity": _q(div), "grid_sigma_diff_given_minus_parity": _q(dgrid),
           "parity_method_for_iv_and_grid": a.parity_method,
           "privacy": "solo aggregati; il dettaglio per scadenza è in --out, in locale"}
    (o / "t2_forward_compare_summary.json").write_text(json.dumps(agg, indent=1, default=str), encoding="utf-8")
    print(json.dumps(agg, indent=1, default=str))


def cmd_compare_coordinates(a):
    """Confronto empirico sulle quotazioni reali (forward dalla parità): interpolazione in k o in delta, nodi in delta di
    riferimento o di mercato. Solo aggregati."""
    from t2_grid.pipeline import leave_one_out
    recs, src = _load(a.results)
    o = _out_dir(a.out, a.results)
    res = {"t2_version": T2_VERSION, "input_file": src, "forward": "parity/" + a.parity_method}
    obs, _, _ = run(recs, GridSpec(), forward_mode="parity", parity_method=a.parity_method, check_grid=False)
    methods = ("linear_w", "linear_iv", "linear_iv_delta", "linear_w_delta")
    loo, fails = leave_one_out(obs, methods)
    res["leave_one_out_abs_error"] = {m: dict(_q(v), failed=fails[m]) for m, v in loo.items()}
    grids = {}
    for coord in ("delta_ref", "delta_market"):
        for m in ("linear_w", "linear_w_delta"):
            _, gr, dg = run(recs, GridSpec(coordinate=coord, smile_method=m), forward_mode="parity", parity_method=a.parity_method)
            ag = _aggregate(dg, gr)
            grids[f"{coord}|{m}"] = {k: ag[k] for k in ("grid_nodes", "grid_nodes_filled", "grid_dates", "grid_dates_arbitrage_free",
                                                        "grid_butterfly_violations_total", "grid_spread_violations_total",
                                                        "grid_status_counts")}
    res["grids"] = grids
    res["privacy"] = "solo aggregati"
    (o / "t2_compare_coordinates_summary.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, default=str))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m t2_grid")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("synthetic")
    s.add_argument("--out", required=True)
    s.add_argument("--smile", default="linear_w", choices=SMILE_METHODS)
    s = sub.add_parser("grid")
    s.add_argument("--results", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--forward", default="parity", choices=["given", "parity"],
                   help="parity (default dal 2026-12-03, docs/T2_DECISIONS.md T2-D3) | given = forward OptionMetrics")
    s.add_argument("--parity-method", default="interval_trimmed", choices=FW.METHODS)
    s.add_argument("--smile", default="linear_w", choices=SMILE_METHODS)
    s.add_argument("--coordinate", default="delta_ref", choices=["delta_ref", "k", "delta_market"])
    s.add_argument("--positive-bid", action="store_true", help="solo quotazioni con bid > 0 (campione allineato)")
    s = sub.add_parser("forward-compare")
    s.add_argument("--results", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--parity-method", default="interval_trimmed", choices=FW.METHODS)
    s = sub.add_parser("compare-coordinates")
    s.add_argument("--results", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--parity-method", default="interval_trimmed", choices=FW.METHODS)
    a = ap.parse_args(argv)
    {"synthetic": cmd_synthetic, "grid": cmd_grid, "forward-compare": cmd_forward_compare,
     "compare-coordinates": cmd_compare_coordinates}[a.cmd](a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
