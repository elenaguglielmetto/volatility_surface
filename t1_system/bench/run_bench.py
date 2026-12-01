"""Benchmark di accuratezza, robustezza e tempi dei solver T1 sulle stesse griglie e con gli stessi riferimenti.

Esecuzione (dalla cartella del progetto):
    python -m t1_system.bench.run_bench [--quick] [--out DIR]
Scrive DIR/cases.parquet (per caso e per solver), DIR/summary.json, DIR/BENCH_REPORT.md.

Condizioni identiche per tutti i solver: stessi (x, c) in doppia precisione (c = Black in multiprecisione a v_ref,
arrotondato), stesso riferimento v* (inversa esatta di c, mpmath 40 cifre), stessi criteri (accuracy.py).
Avvertenze di equità:
  - gli OBIETTIVI interni differiscono (ThiopheneIV: erfcx su ln c / ln(1-c); Newton CHS: ln c uniforme; Brent:
    obiettivo a rami di ThiopheneIV; LBR: prezzo di Jäckel); il riferimento è lo stesso per tutti (v* esatta);
  - i TEMPI sono di implementazioni Python (LBR: port Python puro), su questa macchina, non confrontabili con le
    latenze Java/C del paper.
"""
import argparse
import json
import math
import os
import platform
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from t1_system.bench.grids import build
from t1_system.engine import accuracy as A
from t1_system.engine.api import SOLVERS, solve_normalized

SOLVER_ORDER = ["production", "thiophene_core", "thiophene_plus", "lbr", "newton_log", "brent"]


def _ref(case):
    import mpmath as mp
    vs = A.vstar_from_ref(case["x"], case["c"], case["v_ref"])
    return float(vs), mp.nstr(vs, A.DPS)     # NB: str(mpf) fuori da workdps darebbe solo 15 cifre (bug corretto)


def _eval(args):
    case, vs_str = args
    import mpmath as mp
    rows = []
    with mp.workdps(A.DPS):
        vs = mp.mpf(vs_str)
    for s in SOLVER_ORDER:
        r = solve_normalized(case["x"], case["c"], s)
        m = A.metrics(case["x"], case["c"], r.v if math.isfinite(r.v) else None, vs, case["v_ref"])
        rows.append(dict(solver=s, status=r.status, v=r.v, path="+".join(r.path), **m))
    return rows


def timing(cases, solver, repeats=3):
    xs = [(c["x"], c["c"]) for c in cases]
    f = SOLVERS[solver]
    best = math.inf
    for _ in range(repeats):
        t = time.perf_counter()
        for x, c in xs:
            f(x, c)
        best = min(best, time.perf_counter() - t)
    return best / max(1, len(xs)) * 1e6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="sottocampione deterministico (1 caso su 10) per prove veloci")
    ap.add_argument("--out", default=f"t1_system/bench/results/{time.strftime('%Y-%m-%d')}",
                    help="cartella dei risultati (default: data odierna; non sovrascrivere i risultati archiviati)")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    allc = build()
    kept = [c for c in allc if c["kept"]]
    if a.quick:
        kept = kept[::10]
    with ProcessPoolExecutor(a.workers) as ex:
        refs = list(ex.map(_ref, kept, chunksize=200))
        res = list(ex.map(_eval, [(c, r[1]) for c, r in zip(kept, refs)], chunksize=100))
    rows = []
    for c, (vs, _), rr in zip(kept, refs, res):
        for r in rr:
            rows.append(dict(dataset=c["dataset"], source=c["source"], K=c["K"], T=c["T"], sigma=c["sigma"], x=c["x"],
                             c=c["c"], v_ref=c["v_ref"], v_star=vs, **r))
    df = pd.DataFrame(rows)
    df.to_parquet(out / "cases.parquet", index=False)
    # tempi (stesso processo, stessi casi, migliore di 3 ripetizioni)
    times = {}
    for ds in sorted(df.dataset.unique()):
        cs = [c for c in kept if c["dataset"] == ds]
        times[ds] = {s: timing(cs, s) for s in SOLVER_ORDER}
    summ = {"generated": time.strftime("%Y-%m-%d %H:%M"), "quick": a.quick, "n_cases": len(kept),
            "n_raw": len(allc), "elapsed_s": round(time.time() - t0, 1),
            "env": dict(python=platform.python_version(), platform=platform.platform(), numpy=np.__version__),
            "criteria": dict(C1=f"E_iv <= {A.C1_FACTOR} eps max(1, kappa_c)", C2=f"E_iv <= {A.C2_TOL}"), "datasets": {}}
    for ds, g in df.groupby("dataset"):
        d = {"n": int(len(g) / len(SOLVER_ORDER)), "source": g.source.iloc[0], "solvers": {}}
        for s, h in g.groupby("solver"):
            fin = h[np.isfinite(h.E_iv)]
            d["solvers"][s] = dict(
                ok_or_value=int(np.isfinite(h.E_iv).sum()), non_ok_status=h[~h.status.str.startswith("OK")].status.value_counts().to_dict(),
                C1_pass=float(h.C1.mean()), C2_pass=float(h.C2.mean()),
                max_E_ulp=float(fin.E_ulp.max()) if len(fin) else None, p99_E_ulp=float(fin.E_ulp.quantile(0.99)) if len(fin) else None,
                median_E_ulp=float(fin.E_ulp.median()) if len(fin) else None, max_E_iv=float(fin.E_iv.max()) if len(fin) else None,
                max_E_ref_ulp=float(fin.E_ref_ulp.max()) if len(fin) else None, max_R_back=float(fin.R_back.max()) if len(fin) else None,
                us_per_call=round(times[ds][s], 2))
        summ["datasets"][ds] = d
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=str), encoding="utf-8")
    write_report(summ, out)
    print(f"casi {len(kept)} (grezzi {len(allc)}), tempo {summ['elapsed_s']} s -> {out}")


def write_report(summ, out):
    L = ["# Benchmark T1: accuratezza, robustezza e tempi", "",
         f"*Generato da `t1_system/bench/run_bench.py` il {summ['generated']}{' (QUICK: 1 caso su 10)' if summ['quick'] else ''}. "
         f"{summ['n_cases']} casi (su {summ['n_raw']} grezzi, filtri di LF2026 App. A.1). Ambiente: Python {summ['env']['python']}, "
         f"{summ['env']['platform']}.*", "",
         f"Criteri: **C1** {summ['criteria']['C1']}; **C2** {summ['criteria']['C2']}. Errori contro v* (inversa esatta del prezzo "
         "double); 'E_ref' = ulp contro la volatilità generatrice (metrica di LF2026 Table 4, include l'arrotondamento "
         "dell'input). Tempi: Python, µs per chiamata, migliore di 3 ripetizioni; NON confrontabili con le latenze del paper.", ""]
    for ds, d in summ["datasets"].items():
        L += [f"## {ds} ({d['n']} casi; fonte: {d['source']})", "",
              "| Solver | C1 | C2 | max ulp (v*) | p99 ulp | mediana ulp | max E_ref ulp | max R_back | stati non OK | µs/chiamata |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for s in SOLVER_ORDER:
            m = d["solvers"][s]
            f = lambda v, fmt="{:.3g}": "—" if v is None else fmt.format(v)
            L.append(f"| {s} | {m['C1_pass']:.2%} | {m['C2_pass']:.2%} | {f(m['max_E_ulp'])} | {f(m['p99_E_ulp'])} | "
                     f"{f(m['median_E_ulp'])} | {f(m['max_E_ref_ulp'])} | {f(m['max_R_back'])} | "
                     f"{m['non_ok_status'] or '—'} | {m['us_per_call']} |")
        L.append("")
    (out / "BENCH_REPORT.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
