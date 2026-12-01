"""Validazione di scipy.special.erfcx e scipy.special.ndtri per ThiopheneIV (passo 1).

Riferimento indipendente: mpmath a 80 cifre decimali. Nessuna parte del solver viene eseguita.
Criteri fissati in README.md PRIMA dell'esecuzione.

Riferimenti alla scheda (method_specs/):
  - erfcx: P2 S16 (eq. (5)-(6)), S18 (eq. (7)-(8)), S23, C09; P4 S80, C26
  - ndtri: P3 S32-S37 (eq. (14), (A2)-(A4)), S33, C13, C15, I22; readiness DV3
"""
import csv
import json
import math
import platform
import random
import sys
from pathlib import Path

import mpmath as mp
import numpy as np
import scipy
from scipy.special import erfcx, ndtri

OUT = Path(__file__).parent
EPS = 2.0 ** -52
SQRT2 = math.sqrt(2.0)
mp.mp.dps = 80
MP_2_SQRT_PI = 2 / mp.sqrt(mp.pi)
MP_2_SQRT_2PI = 2 / mp.sqrt(2 * mp.pi)


# ---------------------------------------------------------------- riferimenti mpmath
def mp_erfcx(z):
    z = mp.mpf(z)
    return mp.erfc(z) * mp.exp(z * z)


def mp_ndtri(p):
    """Phi^{-1}(p) per p in (0,1) come mpf; Newton su ln Phi, residuo controllato."""
    p = mp.mpf(p)
    if p == mp.mpf("0.5"):
        return mp.mpf(0)
    if p > mp.mpf("0.5"):
        return -mp_ndtri(1 - p)  # 1-p esatto: p è un double, mpmath lavora a 80 cifre
    lp = mp.log(p)
    z = -mp.sqrt(-2 * lp) if p < mp.mpf("1e-3") else mp.sqrt(2) * mp.erfinv(2 * p - 1)
    for _ in range(200):
        F = mp.ncdf(z)
        r = mp.log(F) - lp
        if abs(r) < mp.mpf(10) ** -70:
            return z
        z = z - r * F / mp.npdf(z)
    raise RuntimeError(f"mp_ndtri non converge per p={p}")


# ---------------------------------------------------------------- metriche
def metrics(fs, ref):
    """err_abs, err_rel, err_ulp di un valore double fs rispetto a ref (mpf)."""
    ref_d = float(ref)
    if not math.isfinite(fs):
        return math.inf, math.inf, math.inf
    ea = abs(mp.mpf(fs) - ref)
    er = float(ea / abs(ref)) if ref != 0 else (0.0 if fs == 0 else math.inf)
    eu = float(ea / mp.mpf(math.ulp(ref_d))) if (ref_d != 0 and math.isfinite(ref_d)) else (0.0 if fs == 0 else math.inf)
    return float(ea), er, eu


def classify(err_ulp, err_rel, kappa):
    if err_ulp <= 4:
        return "arrotondamento"
    if err_rel <= kappa * EPS:
        return "condizionamento"
    return "eccesso"


def kappa_erfcx(z, fz):
    z = mp.mpf(z)
    d = 2 * z * fz - MP_2_SQRT_PI  # d/dz erfcx(z)
    return float(abs(z * d / fz))


def kappa_ndtri(p, zref):
    if zref == 0:
        return math.inf
    return float(abs(mp.mpf(p) / (mp.npdf(zref) * zref)))


def summarize(rows, key):
    out = {}
    for r in rows:
        out.setdefault(r[key], []).append(r)
    s = {}
    for k, rs in sorted(out.items()):
        fin = [r for r in rs if math.isfinite(r["err_ulp"])]
        cls = {}
        for r in rs:
            cls[r["classe"]] = cls.get(r["classe"], 0) + 1
        s[k] = {
            "n": len(rs),
            "max_err_ulp": max((r["err_ulp"] for r in fin), default=None),
            "mediana_err_ulp": float(np.median([r["err_ulp"] for r in fin])) if fin else None,
            "max_err_rel_in_eps": max((r["err_rel"] / EPS for r in fin), default=None),
            "max_kappa": max((r["kappa"] for r in rs if math.isfinite(r["kappa"])), default=None),
            "classi": cls,
        }
    return s


def write_csv(path, rows, fields):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------- 1. erfcx sull'intera retta
def erfcx_region(z):
    if z < -26.55:
        return "a) z<-26.55 (overflow atteso)"
    if z < -5:
        return "b) [-26.55,-5)"
    if z < -0.5:
        return "c) [-5,-0.5)"
    if z <= 0.5:
        return "d) [-0.5,0.5]"
    if z <= 5:
        return "e) (0.5,5]"
    if z <= 1e3:
        return "f) (5,1e3]"
    return "g) (1e3,1e8]"


def erfcx_sweep():
    zs = set()
    for u in np.linspace(-12, math.log10(26.5), 400):
        zs.add(-float(10 ** u))
    for z in np.linspace(-26.5, -0.01, 400):
        zs.add(float(z))
    for u in np.linspace(-12, 8, 800):
        zs.add(float(10 ** u))
    zs.update([0.0, -26.0, -26.5, -26.6, 0.46875, -0.46875, 0.5, -0.5, 1.0, -1.0])
    rows = []
    for z in sorted(zs):
        ref = mp_erfcx(z)
        fs = float(erfcx(z))
        if ref > mp.mpf(np.finfo(float).max):
            rows.append(dict(z_hex=z.hex(), z=z, scipy=fs, ref=mp.nstr(ref, 20), err_abs=math.nan, err_rel=math.nan,
                             err_ulp=math.nan, kappa=math.nan, classe="fuori dal rappresentabile", regione=erfcx_region(z)))
            continue
        ea, er, eu = metrics(fs, ref)
        k = kappa_erfcx(z, ref)
        rows.append(dict(z_hex=z.hex(), z=z, scipy=fs, ref=mp.nstr(ref, 25), err_abs=ea, err_rel=er, err_ulp=eu,
                         kappa=k, classe=classify(eu, er, k), regione=erfcx_region(z)))
    return rows


# ---------------------------------------------------------------- 2. dominio di ThiopheneIV
def domain_label(x, v, lnc):
    if abs(x) <= 1e-4 and v <= 1e-3:
        return "near-ATM, v piccolo"
    if lnc < -50:
        return "deep OTM (ln c < -50)"
    if abs(x) <= 0.7 and 0.005 <= v <= 2.0:
        return "tipico di mercato"
    return "altro estremo"


def domain_points():
    xs = [0.0] + [-float(10 ** u) for u in np.linspace(-12, math.log10(700), 45)]
    vs = [float(10 ** w) for w in np.linspace(-8, 2, 45)]
    pts = []
    for x in xs:
        for v in vs:
            X, V = mp.mpf(x), mp.mpf(v)
            H, T = X / V, V / 2
            Np, Nm = mp_erfcx(-(H + T) / mp.sqrt(2)), mp_erfcx(-(H - T) / mp.sqrt(2))
            lnc = -(H * H + T * T) / 2 - mp.log(2) - X / 2 + mp.log(Np - Nm)
            c_mp = mp.exp(lnc)
            c = float(c_mp)
            if not (0.0 < c < 1.0) or lnc < -744:
                continue
            pts.append(dict(x=x, v=v, c=c, lnc=lnc, Np=Np, Nm=Nm, H=H, T=T))
    return pts


def erfcx_in_domain(pts):
    call_rows, prop_rows = [], []
    for P in pts:
        x, v, c = P["x"], P["v"], P["c"]
        lab = domain_label(x, v, float(P["lnc"]))
        h, t = x / v, 0.5 * v  # come nel solver, in double
        lower = c <= 0.5
        if lower:
            args = {"N+": -(h + t) / SQRT2, "N-": -(h - t) / SQRT2}
        else:
            args = {"M+": (h + t) / SQRT2, "M-": -(h - t) / SQRT2}
        ex_args = ({"N+": -(P["H"] + P["T"]) / mp.sqrt(2), "N-": -(P["H"] - P["T"]) / mp.sqrt(2)} if lower else
                   {"M+": (P["H"] + P["T"]) / mp.sqrt(2), "M-": -(P["H"] - P["T"]) / mp.sqrt(2)})
        s_val, e_val, e_val_exact = {}, {}, {}
        for name, a in args.items():
            fs = float(erfcx(a))
            ref = mp_erfcx(a)
            ea, er, eu = metrics(fs, ref)
            k = kappa_erfcx(a, ref)
            call_rows.append(dict(x_hex=x.hex(), v_hex=v.hex(), termine=name, arg_hex=a.hex(), arg=a, scipy=fs,
                                  ref=mp.nstr(ref, 25), err_abs=ea, err_rel=er, err_ulp=eu, kappa=k,
                                  classe=classify(eu, er, k), regione=lab))
            s_val[name], e_val[name], e_val_exact[name] = mp.mpf(fs), ref, mp_erfcx(ex_args[name])
        # propagazione: errore su ln c (o ln(1-c)) e su v dovuto SOLO a SciPy, contro quello dovuto SOLO
        # all'arrotondamento degli argomenti in double (erfcx esatta).
        if lower:
            d_s = s_val["N+"] - s_val["N-"]
            d_e = e_val["N+"] - e_val["N-"]
            d_x = e_val_exact["N+"] - e_val_exact["N-"]
            gprime = MP_2_SQRT_2PI / (P["Np"] - P["Nm"])
            amp = float((P["Np"] + P["Nm"]) / (P["Np"] - P["Nm"]))
        else:
            d_s = s_val["M+"] + s_val["M-"]
            d_e = e_val["M+"] + e_val["M-"]
            d_x = e_val_exact["M+"] + e_val_exact["M-"]
            Mp_, Mm_ = mp_erfcx((P["H"] + P["T"]) / mp.sqrt(2)), mp_erfcx(-(P["H"] - P["T"]) / mp.sqrt(2))
            gprime = MP_2_SQRT_2PI / (Mp_ + Mm_)
            amp = 1.0
        # erfcx "ideale" in double: valore esatto agli argomenti double, arrotondato correttamente a double.
        # È il meglio che una qualunque libreria in doppia precisione possa fare.
        cr = {kk: mp.mpf(float(vv)) for kk, vv in e_val.items()}
        d_cr = (cr["N+"] - cr["N-"]) if lower else (cr["M+"] + cr["M-"])
        fail = d_s <= 0
        dlog_lib = math.inf if fail else float(abs(mp.log(d_s) - mp.log(d_e)))
        dlog_arg = float(abs(mp.log(d_e) - mp.log(d_x))) if d_e > 0 else math.inf
        dlog_cr = float(abs(mp.log(d_cr) - mp.log(d_e))) if d_cr > 0 else math.inf
        dv_lib = dlog_lib / float(gprime) / v if math.isfinite(dlog_lib) else math.inf
        dv_arg = dlog_arg / float(gprime) / v if math.isfinite(dlog_arg) else math.inf
        dv_cr = dlog_cr / float(gprime) / v if math.isfinite(dlog_cr) else math.inf
        prop_rows.append(dict(x_hex=x.hex(), v_hex=v.hex(), x=x, v=v, c=c, ramo="ln c" if lower else "ln(1-c)",
                              regione=lab, amplificazione_cancellazione=amp, dlog_scipy=dlog_lib, dlog_arrotondamento=dlog_arg,
                              dv_rel_scipy_in_eps=dv_lib / EPS, dv_rel_arrotondamento_in_eps=dv_arg / EPS,
                              dv_rel_erfcx_ideale_in_eps=dv_cr / EPS,
                              differenza_non_positiva=fail))
    return call_rows, prop_rows


# ---------------------------------------------------------------- 3. ndtri
def ndtri_region(p):
    if p < 2.2250738585072014e-308:
        return "a) subnormale"
    if p < 1e-100:
        return "b) [1e-308,1e-100)"
    if p < 1e-10:
        return "c) [1e-100,1e-10)"
    if p < 0.01:
        return "d) [1e-10,0.01)"
    if p <= 0.99:
        return "e) [0.01,0.99]"
    if p <= 1 - 1e-10:
        return "f) (0.99,1-1e-10]"
    return "g) (1-1e-10,1)"


def ndtri_sweep():
    ps = set()
    for e in range(1, 308):
        ps.add(float(f"1e-{e}"))
    ps.update([1e-310, 1e-315, 1e-320, 5e-324])
    for k in range(1, 17):
        ps.add(0.5 + 10.0 ** -k)
        ps.add(0.5 - 10.0 ** -k)
        ps.add(1.0 - 10.0 ** -k)
    ps.update([0.5, np.nextafter(1.0, 0.0), 0.5 + 2 ** -53])
    rng = random.Random(20261113)
    for _ in range(400):
        ps.add(rng.random())
    ps = sorted(p for p in ps if 0.0 < p < 1.0)
    rows = []
    for p in ps:
        ref = mp_ndtri(p)
        fs = float(ndtri(p))
        ea, er, eu = metrics(fs, ref)
        k = kappa_ndtri(p, ref)
        rows.append(dict(p_hex=p.hex(), p=p, scipy=fs, ref=mp.nstr(ref, 25), err_abs=ea, err_rel=er, err_ulp=eu,
                         kappa=k, classe=classify(eu, er, k) if ref != 0 else ("arrotondamento" if fs == 0 else "eccesso"),
                         regione=ndtri_region(p)))
    return rows


def ndtri_in_domain(pts):
    """p3 del seed L3 per k>0: errore su z3 e sul seed dovuto a ndtri, contro quello dovuto all'arrotondamento
    di p3 in double; per p3>1/2 anche il calcolo tramite complemento (readiness DV3, P3 C15)."""
    rows = []
    for P in pts:
        x, c = P["x"], P["c"]
        if x == 0.0:
            continue
        k = mp.mpf(-x)
        E = mp.exp(k)
        C = mp.mpf(c)
        p3_exact = C * (C + E) / (2 * C + E - 1)
        q3_exact = (1 - C) * (E - 1 + C) / (2 * C + E - 1)
        p3_d = float(p3_exact)
        if not (0.0 < p3_d < 1.0):
            rows.append(dict(x_hex=x.hex(), c_hex=c.hex(), p3=p3_d, nota="p3 arrotondato a 0 o 1 in double"))
            continue
        d1inv = lambda z: (z + mp.sqrt(z * z + 2 * k)) if z >= 0 else 2 * k / (mp.sqrt(z * z + 2 * k) - z)
        z_true = mp_ndtri(p3_exact)
        v_true = d1inv(z_true)
        z_ref_d = mp_ndtri(p3_d)               # Phi^{-1} esatta su p3 arrotondato
        z_s = mp.mpf(float(ndtri(p3_d)))       # SciPy su p3 arrotondato
        ea, er, eu = metrics(float(z_s), z_ref_d)
        kz = kappa_ndtri(p3_d, z_ref_d)
        row = dict(x_hex=x.hex(), c_hex=c.hex(), x=x, c=c, p3=p3_d, z3_ref=mp.nstr(z_ref_d, 20), err_ulp_z3=eu,
                   err_rel_z3=er, kappa=kz, classe=classify(eu, er, kz) if z_ref_d != 0 else "n.a.",
                   dv_rel_ndtri_in_eps=float(abs(d1inv(z_s) - d1inv(z_ref_d)) / v_true) / EPS,
                   dv_rel_arrotondamento_p3_in_eps=float(abs(d1inv(z_ref_d) - v_true) / v_true) / EPS)
        if p3_d > 0.5:
            q_d = float(q3_exact)
            if q_d > 0:
                z_c = -mp.mpf(float(ndtri(q_d)))
                row["dv_rel_complemento_in_eps"] = float(abs(d1inv(z_c) - v_true) / v_true) / EPS
        rows.append(row)
    return rows


# ---------------------------------------------------------------- main
def main():
    env = {
        "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
        "mpmath": mp.__version__, "mpmath_dps": mp.mp.dps, "platform": platform.platform(),
        "machine": platform.machine(), "float_eps": EPS,
    }
    print("ambiente:", env, flush=True)

    sweep = erfcx_sweep()
    write_csv(OUT / "results_erfcx_sweep.csv", sweep, list(sweep[0].keys()))
    print("erfcx sweep:", len(sweep), flush=True)

    pts = domain_points()
    write_csv(OUT / "inputs_domain_points.csv",
              [dict(x_hex=p["x"].hex(), v_hex=p["v"].hex(), x=p["x"], v=p["v"], c=p["c"], ln_c=mp.nstr(p["lnc"], 20)) for p in pts],
              ["x_hex", "v_hex", "x", "v", "c", "ln_c"])
    calls, prop = erfcx_in_domain(pts)
    write_csv(OUT / "results_erfcx_domain_calls.csv", calls, list(calls[0].keys()))
    write_csv(OUT / "results_erfcx_domain_propagation.csv", prop, list(prop[0].keys()))
    print("dominio:", len(pts), "punti;", len(calls), "chiamate erfcx", flush=True)

    nd = ndtri_sweep()
    write_csv(OUT / "results_ndtri_sweep.csv", nd, list(nd[0].keys()))
    ndd = ndtri_in_domain(pts)
    fields = ["x_hex", "c_hex", "x", "c", "p3", "z3_ref", "err_ulp_z3", "err_rel_z3", "kappa", "classe",
              "dv_rel_ndtri_in_eps", "dv_rel_arrotondamento_p3_in_eps", "dv_rel_complemento_in_eps", "nota"]
    write_csv(OUT / "results_ndtri_domain_seed.csv", ndd, fields)
    print("ndtri:", len(nd), "sweep;", len(ndd), "seed", flush=True)

    def pstats(rows, key, by):
        g = {}
        for r in rows:
            g.setdefault(r[by], []).append(r[key])
        return {k: {"n": len(v), "max": max(v), "p99": float(np.percentile(v, 99)), "mediana": float(np.median(v))}
                for k, v in sorted(g.items()) if all(math.isfinite(x) for x in v)}

    seed_ok = [r for r in ndd if "dv_rel_ndtri_in_eps" in r]
    summary = {
        "ambiente": env,
        "erfcx_retta": summarize(sweep, "regione"),
        "erfcx_dominio_chiamate": summarize(calls, "regione"),
        "erfcx_dominio_propagazione_scipy_eps": pstats([r for r in prop if not r["differenza_non_positiva"]], "dv_rel_scipy_in_eps", "regione"),
        "erfcx_dominio_propagazione_arrotondamento_eps": pstats([r for r in prop if math.isfinite(r["dv_rel_arrotondamento_in_eps"])], "dv_rel_arrotondamento_in_eps", "regione"),
        "erfcx_dominio_propagazione_erfcx_ideale_eps": pstats([r for r in prop if math.isfinite(r["dv_rel_erfcx_ideale_in_eps"])], "dv_rel_erfcx_ideale_in_eps", "regione"),
        "erfcx_dominio_differenza_non_positiva": sum(1 for r in prop if r["differenza_non_positiva"]),
        "erfcx_dominio_rapporto_scipy_su_arrotondamento_max": max(
            (r["dv_rel_scipy_in_eps"] / max(r["dv_rel_arrotondamento_in_eps"], 1e-300) for r in prop
             if math.isfinite(r["dv_rel_scipy_in_eps"]) and r["dv_rel_scipy_in_eps"] > 1), default=None),
        "ndtri_retta": summarize(nd, "regione"),
        "ndtri_seed": {
            "n": len(seed_ok),
            "p3_arrotondato_a_0_o_1": sum(1 for r in ndd if "nota" in r),
            "classi_z3": {c: sum(1 for r in seed_ok if r["classe"] == c) for c in {r["classe"] for r in seed_ok}},
            "max_err_ulp_z3": max(r["err_ulp_z3"] for r in seed_ok),
            "max_dv_rel_ndtri_in_eps": max(r["dv_rel_ndtri_in_eps"] for r in seed_ok),
            "max_dv_rel_arrotondamento_p3_in_eps": max(r["dv_rel_arrotondamento_p3_in_eps"] for r in seed_ok),
            "p3_sopra_meta": {
                "n": sum(1 for r in seed_ok if r["p3"] > 0.5),
                "max_dv_diretto_in_eps": max((r["dv_rel_ndtri_in_eps"] + r["dv_rel_arrotondamento_p3_in_eps"]
                                              for r in seed_ok if r["p3"] > 0.5), default=None),
                "max_dv_complemento_in_eps": max((r["dv_rel_complemento_in_eps"] for r in seed_ok
                                                  if r.get("dv_rel_complemento_in_eps") is not None), default=None),
            },
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
