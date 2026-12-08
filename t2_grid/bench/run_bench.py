"""Benchmark sintetico di T2 (verità nota: superficie SSVI di GJ2014 + mercato sintetico tipo SPXW).

    python -m t2_grid.bench.run_bench [--out DIR] [--quick]

Esperimenti (descritti in docs/T2_REPORT.md §6):
  E1 forward dalla put–call parity: errore dei 4 metodi di aggregazione, con spread, tick, coppie mancanti e anomale
  E2 interpolazione in k: errore tra i nodi e leave-one-out, al variare del passo degli strike e del metodo
  E3 interpolazione in tempo: w lineare a k fisso (scelta) contro sigma lineare a k fisso e w lineare a k/sqrt(T) fisso
  E4 copertura della griglia: delta di riferimento (MM2023) contro k fisso, al variare della scadenza
  E5 catena rumorosa -> IV con il motore T1 -> griglia: errore e controllo di arbitraggio, per metodo di smile
  E6 conseguenze del forward: cambiare solo la coordinata contro ricalcolare le IV con il nuovo forward
"""
import argparse
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from t1_system.engine.api import ENGINE_VERSION, implied_volatility
from t2_grid import arbitrage, forward as FW
from t2_grid.coordinates import call_delta, reference_delta_grid, reference_k_grid
from t2_grid.grid import GridSpec, build_smiles, grid_values
from t2_grid.pipeline import T2_VERSION, run
from t2_grid.smile import METHODS as SMILE_METHODS, Smile, normalized_call
from t2_grid.synthetic import SSVI, Market, black_call_put, chain

SURFACES = {"ssvi_power": SSVI(), "ssvi_heston": SSVI(phi_kind="heston", lam=8.0, rho=-0.6)}


def q(a, p):
    a = np.asarray([x for x in a if np.isfinite(x)])
    return float(np.quantile(a, p)) if a.size else math.nan


def stats(a):
    a = np.asarray([x for x in a if np.isfinite(x)])
    if not a.size:
        return {"n": 0}
    return {"n": int(a.size), "median": float(np.median(a)), "p95": float(np.quantile(a, 0.95)), "max": float(a.max())}


# ------------------------------------------------------------------ E1
def e1_forward(seeds):
    out = {}
    scen = {"base (semi-spread 0.5%, tick 0.05)": dict(),
            "spread larghi (2%)": dict(rel_half_spread=0.02),
            "20% quotazioni mancanti": dict(drop_share=0.2),
            "medie non centrate (vero uniforme nello spread)": dict(mid_noise=1.0),
            "medie non centrate + spread 2%": dict(mid_noise=1.0, rel_half_spread=0.02),
            "coppia anomala vicino ATM": dict(outlier=True)}
    for sname, kw in scen.items():
        outlier = kw.pop("outlier", False)
        res = {f"{m}|n={n}": [] for m in FW.METHODS for n in (6, 12, None) if not (m.startswith("interval") and n != 6)}
        for seed in seeds:
            mk = Market(seed=seed, **kw)
            recs = chain(SURFACES["ssvi_power"], mk, noisy=True)
            by = {}
            for r in recs:
                by.setdefault(r["exdate"], []).append(r)
            for ex, rs in by.items():
                F, D = rs[0]["F_true"], rs[0]["discount_factor"]
                K, Cb, Ca, Pb, Pa = FW.pairs_from_records(rs)
                if outlier and K.size:
                    j = int(np.argmin(np.abs(K - F)))
                    Cb[j] += 2.0; Ca[j] += 2.0                    # call ATM sopravvalutata di 2 punti indice
                for key in res:
                    m, n = key.split("|n=")
                    est = FW.estimate(K, Cb, Ca, Pb, Pa, D, method=m, n_nearest=None if n == "None" else int(n))
                    res[key].append(abs(est["F"] / F - 1) * 1e4 if math.isfinite(est["F"]) else math.nan)
        out[sname] = {k: dict(stats(v), failures=int(sum(not math.isfinite(x) for x in v))) for k, v in res.items()}
    return out


def e1_iv_impact():
    """Effetto di un errore relativo sul forward sulla IV ATM e alle ali (ricalcolo con il motore T1)."""
    s, rows = SURFACES["ssvi_power"], []
    for d in (7, 30, 90):
        T = d / 365
        F, D = 6400.0, math.exp(-0.043 * T)
        for k in (-0.10, 0.0, 0.03):
            K = F * math.exp(k)
            sig = float(s.sigma(k, T))
            c, p = black_call_put(F, K, T, sig, D)
            typ, price = ("call", c) if K >= F else ("put", p)
            for bp in (0.5, 1.0, 5.0):
                F2 = F * (1 + bp * 1e-4)
                r = implied_volatility(typ, price, F2, K, T, D)
                rows.append(dict(days=d, k=k, forward_error_bp=bp, iv_change=r.sigma - sig))
    return rows


# ------------------------------------------------------------------ E2
def e2_smile(quick):
    out = {}
    steps = (5, 25, 50, 100)
    for sname, s in SURFACES.items():
        for d in (7, 30, 90):
            T = d / 365
            F = 6400.0
            kk = np.linspace(-0.6, 0.25, 20001)
            dl = call_delta(kk, s.sigma(kk, T), T)
            ok = (dl >= 0.01) & (dl <= 0.99)
            klo, khi = kk[ok].min(), kk[ok].max()
            for step in steps:
                Ks = np.arange(math.ceil(F * math.exp(klo) / step) * step, F * math.exp(khi), step)
                k = np.log(Ks / F)
                if k.size < 4:
                    continue
                sig = s.sigma(k, T)
                mid = 0.5 * (k[1:] + k[:-1])
                if quick:
                    mid = mid[:: max(1, mid.size // 40)]
                for m in SMILE_METHODS:
                    if m == "pchip_price" and step == 5 and quick:
                        continue
                    sm = Smile(k, sig, T, m)
                    err = np.abs(sm(mid) - s.sigma(mid, T))
                    dense = np.linspace(k[0], k[-1], 300)
                    sd = sm(dense)
                    chk = arbitrage.check(np.full(dense.size, T), np.exp(dense),
                                          [normalized_call(a, b, T) for a, b in zip(dense, sd)], tol=1e-12)
                    out[f"{sname}|{d}d|step={step}|{m}"] = dict(n_strikes=int(k.size), max_err=float(err.max()),
                                                                median_err=float(np.median(err)),
                                                                butterfly_violations=chk["butterfly_violations"],
                                                                spread_violations=chk["spread_violations"])
    return out


def e2_loo(seeds):
    """Leave-one-out su IV ricavate con il motore T1 da prezzi rumorosi (tick, spread): errore di previsione del
    punto tolto contro la verità. Misura insieme rumore e interpolazione."""
    out = {m: [] for m in SMILE_METHODS if m != "pchip_price"}
    s = SURFACES["ssvi_power"]
    for seed in seeds:
        mk = Market(seed=seed, days=(7, 30, 90), strike_step=25.0, mid_noise=1.0)
        recs = chain(s, mk, noisy=True)
        obs, _, _ = run(recs, GridSpec(tau_days=(7,)), check_grid=False)
        by = {}
        for o in obs:
            by.setdefault(round(o["T"], 10), []).append(o)
        for T, os_ in by.items():
            os_.sort(key=lambda o: o["k"])
            k = np.array([o["k"] for o in os_]); sg = np.array([o["sigma"] for o in os_])
            for i in range(1, k.size - 1):
                kk, ss = np.delete(k, i), np.delete(sg, i)
                for m in out:
                    out[m].append(abs(Smile(kk, ss, T, m)(k[i]) - float(s.sigma(k[i], T))))
    return {m: stats(v) for m, v in out.items()}


# ------------------------------------------------------------------ E3
def e3_time():
    out = {}
    for sname, s in SURFACES.items():
        for gap in (1, 7, 14, 30):
            Ts = np.arange(7, 91, gap) / 365.0
            errs = {"w_fixed_k (scelta)": [], "sigma_fixed_k": [], "w_fixed_k_over_sqrtT": []}
            cal = {key: 0 for key in errs}
            for Ta, Tb in zip(Ts[:-1], Ts[1:]):
                for lam in (0.25, 0.5, 0.75):
                    tau = Ta + lam * (Tb - Ta)
                    for k in reference_k_grid(tau, reference_delta_grid()):      # nodi realistici: delta 0.015-0.985
                        true = float(s.sigma(k, tau))
                        wa, wb = float(s.w(k, Ta)), float(s.w(k, Tb))
                        w1 = wa + lam * (wb - wa)
                        errs["w_fixed_k (scelta)"].append(abs(math.sqrt(w1 / tau) - true))
                        sa, sb = math.sqrt(wa / Ta), math.sqrt(wb / Tb)
                        errs["sigma_fixed_k"].append(abs(sa + lam * (sb - sa) - true))
                        z = k / math.sqrt(tau)
                        za, zb = float(s.w(z * math.sqrt(Ta), Ta)), float(s.w(z * math.sqrt(Tb), Tb))
                        errs["w_fixed_k_over_sqrtT"].append(abs(math.sqrt((za + lam * (zb - za)) / tau) - true))
            # monotonia di w a k fisso su tau fitti (Lemma 2.1 GJ2014) per i due schemi a k fisso
            for k in reference_k_grid(Ts[0], reference_delta_grid()):         # k quotati a tutte le scadenze
                taus = np.linspace(Ts[0], Ts[-1], 400)
                j = np.clip(np.searchsorted(Ts, taus) - 1, 0, Ts.size - 2)
                lam = (taus - Ts[j]) / (Ts[j + 1] - Ts[j])
                wa, wb = s.w(k, Ts[j]), s.w(k, Ts[j + 1])
                w_lin = wa + lam * (wb - wa)
                sa, sb = np.sqrt(wa / Ts[j]), np.sqrt(wb / Ts[j + 1])
                w_sig = (sa + lam * (sb - sa)) ** 2 * taus
                cal["w_fixed_k (scelta)"] += int(np.sum(np.diff(w_lin) < -1e-15))
                cal["sigma_fixed_k"] += int(np.sum(np.diff(w_sig) < -1e-15))
            out[f"{sname}|gap={gap}d"] = {key: dict(stats(v), calendar_decreases_dense=cal.get(key)) for key, v in errs.items()}
    return out


# ------------------------------------------------------------------ E4
def e4_coverage():
    s = SURFACES["ssvi_power"]
    mk = Market(days=(7, 14, 30, 45, 60, 90))
    recs = chain(s, mk, noisy=False)
    obs, _, _ = run(recs, GridSpec(), check_grid=False)
    slices = {}
    for o in obs:
        slices.setdefault(o["T"], dict(T=o["T"], k=[], sigma=[]))
        slices[o["T"]]["k"].append(o["k"]); slices[o["T"]]["sigma"].append(o["sigma"])
    smiles = build_smiles(list(slices.values()), "linear_iv")
    out = {}
    specs = {"delta_ref sigma_ref=0.1 (MM2023)": GridSpec(),
             "delta_ref sigma_ref=0.2": GridSpec(sigma_ref=0.2),
             "delta di mercato (17 punti)": GridSpec(coordinate="delta_market"),
             "k fisso [-0.3, 0.1]": GridSpec(coordinate="k"),
             "k fisso [-0.15, 0.05]": GridSpec(coordinate="k", k_nodes=tuple(np.linspace(-0.15, 0.05, 17)))}
    for name, sp in specs.items():
        rows = grid_values(smiles, sp)
        fill = {}
        for r in rows:
            fill.setdefault(int(round(r["tau_days"])), []).append(math.isfinite(r["sigma"]))
        out[name] = {d: float(np.mean(v)) for d, v in sorted(fill.items())}
    return out


# ------------------------------------------------------------------ E5
def e5_end_to_end(seeds):
    out = {}
    for sname, s in SURFACES.items():
        for m in ("linear_iv", "linear_w", "cubic_iv", "pchip_price", "linear_iv_delta", "linear_w_delta"):
            for fmode, pm in (("given", None), ("parity", "median_near_atm"), ("parity", "interval_trimmed")):
                errs, arb_free, nodes, worst_b, worst_s, nviol = [], 0, 0, [], [], []
                for seed in seeds:
                    mk = Market(seed=seed, drop_share=0.1, mid_noise=1.0)
                    recs = chain(s, mk, noisy=True)
                    _, grid, diag = run(recs, GridSpec(smile_method=m), forward_mode=fmode,
                                        parity_method=pm or "median_near_atm")
                    for r in grid:
                        if math.isfinite(r["sigma"]):
                            errs.append(abs(r["sigma"] - float(s.sigma(r["k"], r["tau"]))))
                            nodes += 1
                    arb_free += sum(g["arbitrage_free"] for g in diag["grid_checks"])
                    for g in diag["grid_checks"]:
                        worst_b.append(g["butterfly_worst"]); worst_s.append(g["spread_worst"])
                        nviol.append(g["butterfly_violations"] + g["spread_violations"] + g["vertical_spread_gt1_violations"])
                out[f"{sname}|{m}|{fmode}{'/' + pm if pm else ''}"] = dict(stats(errs), grids_arbitrage_free=f"{arb_free}/{len(seeds)}",
                                                                         violations_per_grid=nviol,
                                                                         worst_butterfly=max(worst_b), worst_spread=max(worst_s))
    return out


# ------------------------------------------------------------------ E8
def e8_grid_coordinate(seeds):
    """Nodi della griglia: delta di riferimento (MM2023), delta di mercato, k fisso. Catene rumorose come E5;
    quota di nodi pieni, errore rispetto alla verità, griglie senza arbitraggio. Inoltre: quanto si spostano i nodi in k
    se il livello della volatilità cambia del 20% (i nodi in delta di mercato dipendono dalla smile, gli altri no)."""
    out = {}
    s = SURFACES["ssvi_power"]
    for name, sp in {"delta_ref": GridSpec(), "delta_market": GridSpec(coordinate="delta_market"),
                     "k": GridSpec(coordinate="k")}.items():
        errs, filled, total, free = [], 0, 0, 0
        for seed in seeds:
            _, grid, diag = run(chain(s, Market(seed=seed, drop_share=0.1, mid_noise=1.0)), sp)
            total += len(grid)
            for r in grid:
                if math.isfinite(r["sigma"]):
                    filled += 1
                    errs.append(abs(r["sigma"] - float(s.sigma(r["k"], r["tau"]))))
            free += sum(g["arbitrage_free"] for g in diag["grid_checks"])
        out[name] = dict(stats(errs), fill=filled / total, grids_arbitrage_free=f"{free}/{len(seeds)}")
    hi = SSVI(atm_vol=tuple(1.2 * x for x in SURFACES["ssvi_power"].atm_vol))
    shifts = {}
    for name, sp in {"delta_ref": GridSpec(), "delta_market": GridSpec(coordinate="delta_market")}.items():
        ks = []
        for surf in (s, hi):
            _, grid, _ = run(chain(surf, Market(days=(7, 14, 30, 45, 60, 90)), noisy=False), sp, check_grid=False)
            ks.append({(r["tau_days"], r["node"]): r["k"] for r in grid})
        d = [abs(ks[1][key] - ks[0][key]) for key in ks[0] if key in ks[1] and math.isfinite(ks[0][key]) and math.isfinite(ks[1][key])]
        shifts[name] = stats(d)
    out["node_k_shift_if_vol_+20%"] = shifts
    return out


# ------------------------------------------------------------------ E6
def e6_forward_choice():
    """Forward 'dato' sbagliato di +2 bp rispetto al vero. Due modi di correggere: (a) solo coordinata (k ricalcolato,
    IV invariate), (b) IV ricalcolate dagli stessi prezzi con il forward corretto. Errore rispetto alla verità."""
    s = SURFACES["ssvi_power"]
    mk = Market(days=(7, 30, 90))
    recs = chain(s, mk, noisy=False)
    for r in recs:
        r["forward"] = r["F_true"] * (1 + 2e-4)
    obs_wrong, _, _ = run(recs, GridSpec(), check_grid=False)
    res = {"IV con forward sbagliato": [], "(a) solo coordinata": [], "(b) IV ricalcolate": []}
    for o in obs_wrong:
        F_true = o["forward"] / (1 + 2e-4)
        k_true = math.log(o["strike"] / F_true)
        truth = float(s.sigma(k_true, o["T"]))
        res["IV con forward sbagliato"].append(abs(o["sigma"] - truth))
        res["(a) solo coordinata"].append(abs(o["sigma"] - truth))          # stessa IV, attribuita al k corretto
    for r in recs:
        r["forward"] = r["F_true"]
    obs_ok, _, _ = run(recs, GridSpec(), check_grid=False)
    for o in obs_ok:
        res["(b) IV ricalcolate"].append(abs(o["sigma"] - float(s.sigma(o["k"], o["T"]))))
    return {k: stats(v) for k, v in res.items()}


def render(res):
    """BENCH_REPORT.md dai risultati (stesso contenuto di summary.json, in tabelle)."""
    f = lambda x: "—" if x is None or (isinstance(x, float) and not math.isfinite(x)) else (f"{x:.2e}" if isinstance(x, float) else str(x))
    L = [f"# Benchmark sintetico T2", "",
         f"*Generato da `t2_grid/bench/run_bench.py` il {res['created_utc']}; {res['t2_version']}; motore T1 {res['t1_engine']}; "
         f"semi {res['seeds']}; {res['runtime_s']} s. Solo dati sintetici: superfici SSVI di GJ2014 con condizioni di non arbitraggio "
         f"verificate sull'intervallo usato (`surface_conditions`).*", "",
         "## E1 — Forward dalla put–call parity: errore |F/F_vero - 1| in punti base (mediana / p95 / max)", ""]
    for sc, v in res["E1_forward"].items():
        L += [f"**{sc}**", "", "| Metodo | coppie | mediana | p95 | max |", "|---|---|---|---|---|"]
        for k, x in v.items():
            m, n = k.split("|n=")
            L.append(f"| {m} | {'tutte' if n == 'None' else ('tutte (intervalli)' if m.startswith('interval') else n)} | {x['median']:.3f} | {x['p95']:.3f} | {x['max']:.3f} |")
        L.append("")
    L += ["**Effetto di un errore sul forward sulla IV (ricalcolo con il motore T1)**", "", "| giorni | k | errore forward (bp) | variazione IV |", "|---|---|---|---|"]
    L += [f"| {x['days']} | {x['k']} | {x['forward_error_bp']} | {x['iv_change']:.2e} |" for x in res["E1_iv_impact"]]
    L += ["", "## E2 — Interpolazione in k su smile esatte: errore massimo tra i nodi e violazioni butterfly (Cousot) dell'interpolante", "",
          "| superficie | scadenza | passo strike | metodo | strike | errore max | errore mediano | butterfly | spread |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in res["E2_smile_interpolation"].items():
        s, d, step, m = k.split("|")
        L.append(f"| {s} | {d} | {step.split('=')[1]} | {m} | {v['n_strikes']} | {v['max_err']:.1e} | {v['median_err']:.1e} | {v['butterfly_violations']} | {v['spread_violations']} |")
    L += ["", "**Leave-one-out su IV ricavate dal motore T1 da prezzi rumorosi** (errore contro la verità)", "", "| metodo | n | mediana | p95 | max |", "|---|---|---|---|---|"]
    L += [f"| {m} | {v['n']} | {v['median']:.2e} | {v['p95']:.2e} | {v['max']:.2e} |" for m, v in res["E2_leave_one_out"].items()]
    L += ["", "## E3 — Interpolazione in tempo sui nodi della griglia in delta (errore |sigma - vero|: mediana / max; decrescite di w a k fisso su 400 tempi)", "",
          "| superficie | distanza tra scadenze | schema | mediana | max | decrescite di w |", "|---|---|---|---|---|---|"]
    for k, v in res["E3_time_interpolation"].items():
        s, g = k.split("|")
        for sch, x in v.items():
            L.append(f"| {s} | {g.split('=')[1]} | {sch} | {x['median']:.1e} | {x['max']:.1e} | {f(x['calendar_decreases_dense'])} |")
    L += ["", "## E4 — Copertura della griglia (quota di nodi con valore) per scadenza in giorni", ""]
    days = sorted({d for v in res["E4_grid_coverage"].values() for d in v})
    L += ["| griglia | " + " | ".join(str(d) for d in days) + " |", "|---|" + "---|" * len(days)]
    for name, v in res["E4_grid_coverage"].items():
        L.append(f"| {name} | " + " | ".join(f"{v.get(d, v.get(str(d), float('nan'))):.2f}" for d in days) + " |")
    L += ["", "## E5 — Catena rumorosa (spread, tick, 10% mancanti, medie non centrate) -> IV con il motore T1 -> griglia", "",
          "| superficie | smile | forward | errore mediano | p95 | max | griglie senza arbitraggio | violazioni per griglia |", "|---|---|---|---|---|---|---|---|"]
    for k, v in res["E5_end_to_end"].items():
        s, m, fm = k.split("|")
        L.append(f"| {s} | {m} | {fm} | {v['median']:.1e} | {v['p95']:.1e} | {v['max']:.1e} | {v['grids_arbitrage_free']} | {v['violations_per_grid']} |")
    L += ["", "## E6 — Forward dato sbagliato di +2 bp: cambiare solo la coordinata o ricalcolare le IV", "", "| caso | mediana | p95 | max |", "|---|---|---|---|"]
    L += [f"| {k} | {v['median']:.1e} | {v['p95']:.1e} | {v['max']:.1e} |" for k, v in res["E6_forward_choice"].items()]
    if "E8_grid_coordinate" in res:
        L += ["", "## E7/E8 — Coordinata: interpolazione in delta (metodi *_delta in E2, E5) e nodi della griglia", "",
              "| nodi | nodi pieni | errore mediano | p95 | max | griglie senza arbitraggio |", "|---|---|---|---|---|---|"]
        for k, v in res["E8_grid_coordinate"].items():
            if k.startswith("node_k_shift"):
                continue
            L.append(f"| {k} | {v['fill']:.2f} | {v['median']:.1e} | {v['p95']:.1e} | {v['max']:.1e} | {v['grids_arbitrage_free']} |")
        L += ["", "**Spostamento dei nodi in k se il livello della volatilità aumenta del 20%**", "", "| nodi | mediana | max |", "|---|---|---|"]
        L += [f"| {k} | {v['median']:.2e} | {v['max']:.2e} |" for k, v in res["E8_grid_coordinate"]["node_k_shift_if_vol_+20%"].items()]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()
    seeds = list(range(3)) if a.quick else list(range(10))
    res = dict(created_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), t2_version=T2_VERSION,
               t1_engine=ENGINE_VERSION, seeds=seeds,
               surface_conditions={k: v.conditions(np.arange(7, 91) / 365) for k, v in SURFACES.items()})
    res["E1_forward"] = e1_forward(seeds)
    res["E1_iv_impact"] = e1_iv_impact()
    res["E2_smile_interpolation"] = e2_smile(a.quick)
    res["E2_leave_one_out"] = e2_loo(seeds[:3])
    res["E3_time_interpolation"] = e3_time()
    res["E4_grid_coverage"] = e4_coverage()
    res["E5_end_to_end"] = e5_end_to_end(seeds[:3])
    res["E6_forward_choice"] = e6_forward_choice()
    res["E8_grid_coordinate"] = e8_grid_coordinate(seeds[:3])
    res["runtime_s"] = round(time.time() - t0, 1)
    out = Path(a.out or Path(__file__).parent / "results" / datetime.now().strftime("%Y-%m-%d"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    (out / "BENCH_REPORT.md").write_text(render(json.loads(json.dumps(res, default=str))), encoding="utf-8")
    print(f"T2 benchmark: {res['runtime_s']} s -> {out}")
    return res


if __name__ == "__main__":
    main()
