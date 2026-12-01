"""Valutazione empirica finale di T1 sui risultati OptionMetrics: SOLO statistiche aggregate.

    python t1.py om-report --results DIR_RISULTATI --out DIR_REPORT

Legge (in sola lettura) i risultati di `t1.py optionmetrics` (t1_iv_optionmetrics.parquet o .csv e il manifest) e
scrive in un'ALTRA cartella om_report.md e om_report.json con:
  A. provenienza (versione del motore, impronte dei file, esito dei controlli);
  B. conteggi del campione e dei flag;
  C. accordo con impl_volatility di OptionMetrics (distribuzione di sigma_mid - IV OM, quota di IV OM dentro
     l'intervallo [sigma_bid, sigma_ask]) e diagnostica della convenzione di tempo (T in giorni di calendario);
  D. accordo per moneyness, scadenza, tipo, liquidità (volume, spread relativo, bid nullo) e tabella moneyness x DTE;
  E. diagnostica numerica (stati, percorsi del solver, condizionamento, solver di controllo dal manifest);
  F. accuratezza contro l'inversione esatta (mpmath, 40 cifre) su un campione casuale, per ogni solver;
  G. tempi per chiamata di ogni solver (Python, sulla stessa macchina).

Regole di riservatezza (i dati sono in licenza):
  - nessuna riga, identificativo, simbolo, data, strike o prezzo di singole opzioni nell'output;
  - celle con meno di `min_cell` osservazioni soppresse (si riporta solo "< min_cell");
  - la cartella dei risultati non viene mai modificata (l'output in una cartella dentro di essa è rifiutato).
Le statistiche sono derivate (differenze di volatilità, quote, quantili): la decisione su cosa condividere resta
della studentessa, secondo la licenza WRDS/OptionMetrics.
"""
import json
import math
import random
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

STEM = "t1_iv_optionmetrics"
SOLVERS = ["production", "thiophene_core", "thiophene_plus", "lbr", "newton_log", "brent"]
K_BINS = [-math.inf, -0.20, -0.10, -0.05, -0.02, 0.02, 0.05, 0.10, math.inf]
DTE_BINS = [(7, 14), (15, 30), (31, 60), (61, 90)]
SPREAD_BINS = [0.0, 0.02, 0.05, 0.10, 0.25, math.inf]
DIFF_THRESHOLDS = [1e-4, 1e-3, 5e-3, 1e-2]


class ReportInputError(ValueError):
    pass


# ------------------------------------------------------------------ input
def load_results(results_dir):
    import pandas as pd
    d = Path(results_dir).expanduser()
    if not d.is_dir():
        raise ReportInputError(f"cartella dei risultati non trovata: {d}")
    pq, cs, mf = d / f"{STEM}.parquet", d / f"{STEM}.csv", d / f"{STEM}_manifest.json"
    if pq.is_file():
        df = pd.read_parquet(pq)
    elif cs.is_file():
        df = pd.read_csv(cs)
    else:
        raise ReportInputError(f"in {d} non c'è {STEM}.parquet né {STEM}.csv (output di 't1.py optionmetrics')")
    if not mf.is_file():
        raise ReportInputError(f"manca il manifest {mf.name} in {d}")
    need = {"sigma_mid", "sigma_bid", "sigma_ask", "om_impl_volatility", "strike", "forward", "T", "dte", "option_type",
            "selected", "blocking", "status_mid", "price_bid", "price_ask", "price_mid", "discount_factor", "x", "c"}
    miss = sorted(need - set(df.columns))
    if miss:
        raise ReportInputError(f"colonne mancanti nei risultati: {miss}")
    return df, json.loads(mf.read_text(encoding="utf-8"))


def _safe_out(results_dir, out_dir):
    r, o = Path(results_dir).expanduser().resolve(), Path(out_dir).expanduser().resolve()
    if o == r or r in o.parents:
        raise ReportInputError("la cartella del report non può essere la cartella dei risultati né stare dentro di essa "
                               "(i risultati non vanno modificati)")
    return o


# ------------------------------------------------------------------ statistiche
def _q(a, qs):
    return {f"p{q:g}": float(np.quantile(a, q / 100)) for q in qs} if len(a) else {}


def _dist(diff):
    a = np.asarray(diff, float)
    if not len(a):
        return {"n": 0}
    ab = np.abs(a)
    return dict(n=int(len(a)), mean=float(a.mean()), sd=float(a.std(ddof=1)) if len(a) > 1 else 0.0,
                median=float(np.median(a)), mad=float(np.median(np.abs(a - np.median(a)))),
                quantiles=_q(a, [1, 5, 25, 50, 75, 95, 99]),
                abs_quantiles=_q(ab, [50, 90, 99, 99.9]), abs_max=float(ab.max()),
                share_abs_le={f"{t:g}": float((ab <= t).mean()) for t in DIFF_THRESHOLDS})


def _cell(sub, min_cell):
    n = len(sub)
    if n < min_cell:
        return {"n": f"<{min_cell}", "suppressed": True}
    d = sub["diff"].to_numpy()
    inside = sub["om_inside"].dropna()
    return dict(n=int(n), median_diff=float(np.median(d)), median_abs_diff=float(np.median(np.abs(d))),
                p90_abs_diff=float(np.quantile(np.abs(d), 0.9)),
                share_om_inside_bid_ask=float(inside.mean()) if len(inside) else None,
                median_sigma_mid=float(sub["sigma_mid"].median()),
                median_iv_interval_width=float(sub["width"].median()) if sub["width"].notna().any() else None)


def _bucket(series, edges):
    lab = []
    for v in series:
        for lo, hi in zip(edges[:-1], edges[1:]):
            if lo < v <= hi:
                lab.append(f"({lo:g}, {hi:g}]")
                break
        else:
            lab.append("fuori")
    return lab


def _dte_label(d):
    for lo, hi in DTE_BINS:
        if lo <= d <= hi:
            return f"{lo}-{hi}"
    return "fuori"


def _invert(rows, solver, T_col="T", D_col="discount_factor"):
    from t1_system.engine.api import implied_volatility
    return [implied_volatility(r.option_type, r.price_mid, r.forward, r.strike, getattr(r, T_col), getattr(r, D_col),
                               solver=solver) for r in rows]


# ------------------------------------------------------------------ report
def build_report(df, manifest, min_cell=10, timing_sample=20000, reference_sample=2000, seed=20260817,
                 solvers=None):
    import pandas as pd
    solvers = solvers or SOLVERS
    rng = random.Random(seed)
    rep = {"generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "privacy": f"solo aggregati; celle con n < {min_cell} soppresse; nessun dato di singole opzioni",
           "parameters": dict(min_cell=min_cell, timing_sample=timing_sample, reference_sample=reference_sample,
                              seed=seed, solvers=solvers)}
    om = manifest.get("optionmetrics", {})
    rep["A_provenance"] = dict(
        engine_version=manifest.get("engine_version"), config_sha256=manifest.get("config_sha256"),
        input_files={k: {"sha256": v.get("sha256"), "rows": v.get("rows")} for k, v in om.get("files", {}).items()},
        rate_unit_used=om.get("zero_curve", {}).get("rate_unit_used"),
        checks={c["id"]: c["status"] for c in om.get("checks_pre", []) + om.get("checks_post", [])},
        sample_definition=om.get("sample"))
    ok = df[(df["selected"]) & (df["status_mid"] == "OK") & df["sigma_mid"].notna()].copy()
    rep["B_counts"] = dict(n_records=int(len(df)), n_selected=int(df["selected"].sum()),
                           n_blocking=int(df["blocking"].sum()), n_ok_mid=int(len(ok)),
                           sample_exclusions=om.get("sample_exclusions"), flag_counts=manifest.get("flag_counts"),
                           status_counts=manifest.get("status_counts"))
    # ---- C: accordo con OptionMetrics
    cmp_ = ok[ok["om_impl_volatility"].notna()].copy()
    cmp_["diff"] = cmp_["sigma_mid"] - cmp_["om_impl_volatility"]
    sb = cmp_["sigma_bid"].where(cmp_["sigma_bid"].notna(), np.nan)
    sa = cmp_["sigma_ask"]
    valid = sb.notna() & sa.notna()
    cmp_["om_inside"] = np.where(valid, (cmp_["om_impl_volatility"] >= sb) & (cmp_["om_impl_volatility"] <= sa), np.nan)
    cmp_["width"] = sa - sb
    rel = cmp_["diff"] / cmp_["om_impl_volatility"]
    rep["C_om_agreement"] = dict(
        n_ok_mid=int(len(ok)), n_with_om_iv=int(len(cmp_)), n_without_om_iv=int(len(ok) - len(cmp_)),
        diff_sigma_mid_minus_om=_dist(cmp_["diff"]), rel_diff=_dist(rel),
        share_om_inside_bid_ask_interval=float(cmp_["om_inside"].dropna().mean()) if valid.any() else None,
        n_bid_ask_interval=int(valid.sum()),
        note="OM inverte il mid con le proprie convenzioni (T in giorni, S e q, rilevazione 15:59): differenze piccole "
             "e sistematiche sono attese; non sono errori del solver.")
    # diagnostica della convenzione di tempo: T = dte/365 (giorni di calendario, come OM per le PM, manuale p. 20)
    cal = cmp_.copy()
    cal["T_cal"] = cal["dte"] / 365.0
    cal["D_cal"] = np.exp(-cal["zero_rate"].astype(float) * cal["T_cal"]) if "zero_rate" in cal else cal["discount_factor"]
    res = _invert(list(cal.itertuples(index=False)), "production", "T_cal", "D_cal")
    s_cal = np.array([r.sigma for r in res], float)
    good = np.isfinite(s_cal)
    rep["C_om_agreement"]["time_convention_diagnostic"] = dict(
        description="stessa inversione con T = dte/365 (giorni di calendario) invece dell'istante 15:59 -> scadenza",
        n=int(good.sum()), diff_calendar_T_minus_om=_dist((s_cal - cal["om_impl_volatility"].to_numpy())[good]),
        median_abs_diff_instant_T=float(np.median(np.abs(cal["diff"]))) if len(cal) else None)
    # ---- D: per gruppi
    cmp_["k"] = np.log(cmp_["strike"] / cmp_["forward"])
    cmp_["k_bin"] = _bucket(cmp_["k"], K_BINS)
    cmp_["dte_bin"] = [_dte_label(d) for d in cmp_["dte"]]
    mid = (cmp_["price_bid"] + cmp_["price_ask"]) / 2
    cmp_["rel_spread"] = (cmp_["price_ask"] - cmp_["price_bid"]) / mid
    cmp_["spread_bin"] = _bucket(cmp_["rel_spread"], SPREAD_BINS)
    vol = cmp_["volume"] if "volume" in cmp_ else pd.Series(np.nan, index=cmp_.index)
    cmp_["volume_bin"] = np.where(vol.isna(), "sconosciuto", np.where(vol > 0, "volume>0", "volume=0"))
    cmp_["zero_bid"] = np.where(cmp_["price_bid"] == 0, "bid=0", "bid>0")

    def by(col, order=None):
        keys = order or sorted(cmp_[col].unique())
        return {str(k): _cell(cmp_[cmp_[col] == k], min_cell) for k in keys if (cmp_[col] == k).any()}
    k_order = [f"({lo:g}, {hi:g}]" for lo, hi in zip(K_BINS[:-1], K_BINS[1:])]
    rep["D_by_group"] = dict(
        moneyness_k_ln_K_over_F=by("k_bin", k_order), dte_days=by("dte_bin", [f"{a}-{b}" for a, b in DTE_BINS]),
        option_type=by("option_type"), volume=by("volume_bin"),
        relative_spread=by("spread_bin", [f"({lo:g}, {hi:g}]" for lo, hi in zip(SPREAD_BINS[:-1], SPREAD_BINS[1:])]),
        bid=by("zero_bid"),
        moneyness_x_dte_median_abs_diff={kb: {db: (_cell(cmp_[(cmp_["k_bin"] == kb) & (cmp_["dte_bin"] == db)], min_cell)
                                                   .get("median_abs_diff", f"<{min_cell}"))
                                              for db in [f"{a}-{b}" for a, b in DTE_BINS]} for kb in k_order})
    # ---- E: numerica
    num = dict(status_mid=dict(Counter(df["status_mid"].astype(str))),
               solver_path_mid=dict(Counter(ok["solver_path"].astype(str))) if "solver_path" in ok else None,
               controls_from_manifest=om.get("controls"))
    for col in ("kappa", "est_rel_iv_error", "residual"):
        if col in ok and ok[col].notna().any():
            num[col] = _q(ok[col].dropna().abs().to_numpy(), [50, 90, 99, 99.9]) | {"max": float(ok[col].abs().max())}
    rep["E_numerical"] = num
    # ---- F: accuratezza contro mpmath su un campione
    from t1_system.engine import accuracy as A
    idx = list(range(len(ok)))
    rng.shuffle(idx)
    samp = ok.iloc[idx[:reference_sample]] if reference_sample else ok
    acc = {}
    rows = list(samp.itertuples(index=False))
    vstars = [A.vstar_from_ref(r.x, r.c, r.sigma_mid * math.sqrt(r.T)) for r in rows]
    for sv in solvers:
        res = _invert(rows, sv)
        E, ulp, c1, c2, nf = [], [], 0, 0, 0
        for r, vs, rr in zip(rows, vstars, res):
            m = A.metrics(r.x, r.c, rr.v if math.isfinite(rr.v) else None, vs)
            if not math.isfinite(m["E_iv"]):
                nf += 1
                continue
            E.append(m["E_iv"])
            ulp.append(m["E_ulp"])
            c1 += m["C1"]
            c2 += m["C2"]
        n = len(rows)
        acc[sv] = dict(n=n, n_not_finite=nf, share_C1=c1 / n if n else None, share_C2=c2 / n if n else None,
                       E_iv=_q(np.array(E), [50, 99]) | ({"max": max(E)} if E else {}),
                       E_ulp=_q(np.array(ulp), [50, 99]) | ({"max": max(ulp)} if ulp else {}))
    rep["F_accuracy_vs_mpmath"] = dict(
        description="v* esatta (mpmath 40 cifre) del prezzo medio normalizzato; criteri C1/C2 di ENG-6",
        sample_size=len(rows), by_solver=acc)
    # ---- G: tempi
    idx2 = list(range(len(ok)))
    rng.shuffle(idx2)
    tsamp = list((ok.iloc[idx2[:timing_sample]] if timing_sample else ok).itertuples(index=False))
    from t1_system.engine.api import implied_volatility
    tim = {}
    for sv in solvers:
        best = math.inf
        for _ in range(3):
            t0 = time.perf_counter()
            for r in tsamp:
                implied_volatility(r.option_type, r.price_mid, r.forward, r.strike, r.T, r.discount_factor, solver=sv)
            best = min(best, time.perf_counter() - t0)
        tim[sv] = dict(n=len(tsamp), us_per_call_best_of_3=1e6 * best / max(1, len(tsamp)))
    import platform
    rep["G_timing"] = dict(note="Python, chiamata completa (normalizzazione inclusa), migliore di 3 ripetizioni; dipende "
                                "dalla macchina; NON confrontabile con le latenze in C/C++ del paper",
                           machine=f"{platform.python_version()} {platform.platform()}", by_solver=tim)
    return rep


# ------------------------------------------------------------------ scrittura
def _fmt(v):
    if isinstance(v, float):
        return f"{v:.3g}"
    return str(v)


def to_markdown(rep):
    L = ["# T1: valutazione empirica su OptionMetrics (solo aggregati)", "",
         f"*Generato {rep['generated_utc']}. {rep['privacy']}.*", ""]
    a = rep["A_provenance"]
    L += ["## A. Provenienza", "", f"- Motore: {a['engine_version']}; unità dei tassi: {a['rate_unit_used']}",
          f"- Controlli: {sum(v == 'pass' for v in a['checks'].values())}/{len(a['checks'])} superati",
          f"- Righe in ingresso: " + ", ".join(f"{k} {v['rows']}" for k, v in a["input_files"].items()), ""]
    b = rep["B_counts"]
    L += ["## B. Campione", "", f"- Record {b['n_records']}, selezionati (OTM) {b['n_selected']}, IV media valida "
          f"{b['n_ok_mid']}, bloccati {b['n_blocking']}", ""]
    c = rep["C_om_agreement"]
    d = c["diff_sigma_mid_minus_om"]
    L += ["## C. Accordo con impl_volatility di OptionMetrics", "",
          f"- Confrontabili: {c['n_with_om_iv']} (senza IV OM: {c['n_without_om_iv']})"]
    if d.get("n"):
        L += [f"- sigma_mid − IV OM: mediana {_fmt(d['median'])}, MAD {_fmt(d['mad'])}, media {_fmt(d['mean'])}",
              f"- |diff|: p50 {_fmt(d['abs_quantiles']['p50'])}, p90 {_fmt(d['abs_quantiles']['p90'])}, "
              f"p99 {_fmt(d['abs_quantiles']['p99'])}, p99.9 {_fmt(d['abs_quantiles']['p99.9'])}",
              "- Quota con |diff| ≤ soglia: " + ", ".join(f"{k}: {_fmt(v)}" for k, v in d["share_abs_le"].items()),
              f"- Quota di IV OM dentro [σ_bid, σ_ask]: {_fmt(c['share_om_inside_bid_ask_interval'])}"]
        t = c["time_convention_diagnostic"]
        if t["diff_calendar_T_minus_om"].get("n"):
            L.append(f"- Con T = dte/365: mediana |diff| {_fmt(t['diff_calendar_T_minus_om']['abs_quantiles']['p50'])} "
                     f"(con T all'istante: {_fmt(t['median_abs_diff_instant_T'])})")
    L += ["", "## D. Per gruppi (mediana |diff|, quota IV OM nell'intervallo, n)", ""]
    for name, grp in rep["D_by_group"].items():
        if name == "moneyness_x_dte_median_abs_diff":
            continue
        L += [f"**{name}**", "", "| gruppo | n | mediana diff | mediana \\|diff\\| | p90 \\|diff\\| | IV OM in [bid, ask] | σ mediana |",
              "|---|---|---|---|---|---|---|"]
        for k, v in grp.items():
            if v.get("suppressed"):
                L.append(f"| {k} | {v['n']} | — | — | — | — | — |")
            else:
                L.append(f"| {k} | {v['n']} | {_fmt(v['median_diff'])} | {_fmt(v['median_abs_diff'])} | "
                         f"{_fmt(v['p90_abs_diff'])} | {_fmt(v['share_om_inside_bid_ask'])} | {_fmt(v['median_sigma_mid'])} |")
        L.append("")
    mx = rep["D_by_group"]["moneyness_x_dte_median_abs_diff"]
    cols = [f"{a}-{b}" for a, b in DTE_BINS]
    L += ["**Mediana |diff| per moneyness × DTE**", "", "| k \\ DTE | " + " | ".join(cols) + " |",
          "|---|" + "---|" * len(cols)]
    for k, row in mx.items():
        L.append(f"| {k} | " + " | ".join(_fmt(row[cc]) for cc in cols) + " |")
    f = rep["F_accuracy_vs_mpmath"]
    L += ["", f"## F. Accuratezza contro l'inversione esatta (mpmath), campione di {f['sample_size']}", "",
          "| solver | C1 | C2 | E_iv mediana | E_iv p99 | E_iv max | ulp p99 |", "|---|---|---|---|---|---|---|"]
    for sv, v in f["by_solver"].items():
        L.append(f"| {sv} | {_fmt(v['share_C1'])} | {_fmt(v['share_C2'])} | {_fmt(v['E_iv'].get('p50'))} | "
                 f"{_fmt(v['E_iv'].get('p99'))} | {_fmt(v['E_iv'].get('max'))} | {_fmt(v['E_ulp'].get('p99'))} |")
    g = rep["G_timing"]
    L += ["", "## G. Tempi (µs per chiamata)", "", f"*{g['note']}. {g['machine']}.*", "", "| solver | µs/chiamata | n |",
          "|---|---|---|"]
    for sv, v in g["by_solver"].items():
        L.append(f"| {sv} | {v['us_per_call_best_of_3']:.1f} | {v['n']} |")
    L += ["", "## E. Diagnostica numerica", "", "```json", json.dumps(rep["E_numerical"], indent=1, default=str), "```", ""]
    return "\n".join(L)


def run_report(results_dir, out_dir, **kw):
    out = _safe_out(results_dir, out_dir)
    df, manifest = load_results(results_dir)
    rep = build_report(df, manifest, **kw)
    out.mkdir(parents=True, exist_ok=True)
    (out / "om_report.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    (out / "om_report.md").write_text(to_markdown(rep), encoding="utf-8")
    return rep, out
