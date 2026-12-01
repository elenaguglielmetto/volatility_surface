"""Diagnostica del seed L3 (passo 4): errore contro L3 esatto, conteggio seed > v_*, caso RC06.

Esecuzione (dalla cartella del progetto):
    python -m t1_core.diagnostics.seed_diagnostics
Scrive t1_core/diagnostics/seed_diagnostics.json. Non esegue solver né benchmark di velocità.
"""
import json
import math
import platform
from pathlib import Path

import mpmath as mp
import numpy as np
import scipy

from t1_core.normalization_pricing import MICRO_ABS_X_MAX, MICRO_C_MAX, MICRO_C_TOL
from t1_core.seed import SeedSource, initial_seed, l3_seed, repair_seed
from t1_core.tests import mp_ref

EPS = 2.0 ** -52
OUT = Path(__file__).with_name("seed_diagnostics.json")


def in_dv1(x, c):
    return c <= MICRO_C_MAX * (1 + MICRO_C_TOL) and abs(x) <= MICRO_ABS_X_MAX


def grid_points():
    pts = []
    for x in mp_ref.GRID_X:
        for v in mp_ref.GRID_V:
            c = float(mp_ref.black_c(x, v))
            pts.append((x, c, f"griglia v={v:g}"))
    pts += [(x, c, "extra") for x, c in mp_ref.EXTRA_XC]
    return [(x, c, tag) for x, c, tag in pts if 0.0 < c < 1.0 and not in_dv1(x, c)]


def analyse(x, c, tag):
    s = initial_seed(x, c)
    l3 = s.l3
    v_l3, p_used, z, k = mp_ref.l3_exact(x, c)
    vs = mp_ref.vstar(x, c)
    with mp.workdps(mp_ref.DPS):
        err_l3 = float(abs(mp.mpf(s.v0) - v_l3) / v_l3)
        excess = float((mp.mpf(s.v0) - vs) / vs)
        l3_minus_vstar = float((v_l3 - vs) / vs)
    kap = mp_ref.kappa_seed(p_used, z, k)
    return dict(x=x, c=c, tag=tag, source=s.source.value, clamped=l3.clamped, complement=l3.used_complement,
                v0=s.v0, v_l3_mp=float(v_l3), v_star=float(vs), err_vs_l3_rel=err_l3,
                err_vs_l3_eps=err_l3 / EPS, kappa=kap, err_over_kappa_eps=err_l3 / EPS / (1 + kap),
                seed_minus_vstar_rel=excess, l3mp_minus_vstar_rel=l3_minus_vstar)


def rc06():
    x = math.log(2.03e-313)
    c = math.nextafter(0.0, 1.0)
    with np.errstate(over="ignore", invalid="ignore"):
        E = np.exp(np.float64(-x))
        p3_literal = float(np.float64(c) * (np.float64(c) + E) / (2.0 * np.float64(c) + E - 1.0))
    s = initial_seed(x, c)
    v_rep, src_rep = repair_seed(x, c)
    vs = mp_ref.vstar(x, c)
    v_l3, *_ = mp_ref.l3_exact(x, c)
    return dict(x=x, c=c, literal_A2_E=float(E), literal_A2_p3=p3_literal,
                literal_A2_nonfinite=not math.isfinite(p3_literal),
                dv2_seed=s.v0, dv2_source=s.source.value, dv2_repaired=s.repaired, dv2_clamped=s.l3.clamped,
                dv2_p3=s.l3.p3, dv2_z3=s.l3.z3, l3_mp=float(v_l3),
                repair_seed=v_rep, repair_source=src_rep.value, v_star=float(vs),
                dv2_seed_over_vstar=s.v0 / float(vs), repair_over_vstar=v_rep / float(vs),
                dv2_err_vs_l3_eps=float(abs(mp.mpf(s.v0) - v_l3) / v_l3) / EPS)


def main():
    rows = [analyse(*p) for p in grid_points()]
    by_src = {}
    for r in rows:
        by_src.setdefault(r["source"], []).append(r)
    summary = {
        "n_punti": len(rows),
        "per_sorgente": {k: len(v) for k, v in by_src.items()},
        "max_err_vs_l3_eps": max(r["err_vs_l3_eps"] for r in rows),
        "max_err_over_1pluskappa_eps": max(r["err_over_kappa_eps"] for r in rows),
        "mediana_err_vs_l3_eps": float(np.median([r["err_vs_l3_eps"] for r in rows])),
        "n_seed_double_sopra_vstar": sum(r["seed_minus_vstar_rel"] > 0 for r in rows),
        "max_seed_sopra_vstar_rel": max([r["seed_minus_vstar_rel"] for r in rows if r["seed_minus_vstar_rel"] > 0],
                                        default=0.0),
        "n_l3_mp_sopra_vstar": sum(r["l3mp_minus_vstar_rel"] > 1e-80 for r in rows),
        "n_clamp": sum(r["clamped"] for r in rows),
        "n_riparazioni": sum(r["source"].startswith("REPAIR") for r in rows),
    }
    worst = sorted(rows, key=lambda r: -r["err_vs_l3_eps"])[:8]
    above = [r for r in rows if r["seed_minus_vstar_rel"] > 0]
    out = dict(
        ambiente=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                      mpmath=mp.__version__, mp_dps=mp_ref.DPS, platform=platform.platform()),
        sintesi=summary, peggiori_err_vs_l3=worst, seed_sopra_vstar=above, rc06=rc06(), punti=rows)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dict(sintesi=summary, rc06=out["rc06"]), indent=1))
    for r in worst:
        print({k: r[k] for k in ("x", "c", "source", "complement", "err_vs_l3_eps", "kappa")})
    for r in above:
        print("SOPRA v*:", {k: r[k] for k in ("x", "c", "source", "seed_minus_vstar_rel", "err_vs_l3_eps")})


if __name__ == "__main__":
    main()
