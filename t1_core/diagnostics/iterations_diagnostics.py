"""Diagnostica del passo 5: 3 passi di ThiopheneIV-core in mp (teoremi) e in double (errori misurati).

Esecuzione (dalla cartella del progetto):
    python -m t1_core.diagnostics.iterations_diagnostics
Scrive t1_core/diagnostics/iterations_diagnostics.json. Nessun benchmark di velocità.

Per ogni punto (x, c) in doppia precisione (interpretati come esatti):
  - MP: seed L3 esatto + 3 passi esatti (15)/(16). Si controllano monotonia e v_n <= v_* (Theorem A1/A2,
    solo su punti: non è una prova) e l'errore di METODO dopo 3 passi.
  - DOUBLE: solve_normalized. Errore relativo e in ulp contro v_*, residuo di prezzo, iterate non monotone,
    iterate sopra v_*, protezioni DV6 attivate. Nessun giudizio di accettazione (Q4 non deciso).
"""
import json
import math
import platform
from pathlib import Path

import mpmath as mp
import numpy as np
import scipy

from t1_core.iterations import Branch, RefineStatus, solve_normalized
from t1_core.diagnostics.seed_diagnostics import grid_points
from t1_core.tests import mp_ref

EPS = 2.0 ** -52
OUT = Path(__file__).with_name("iterations_diagnostics.json")

EXTRA = [
    (-0.1, 1 - 1e-9, "extra"), (-1e-4, 1 - 1e-14, "extra"), (-9.999500033332494e-5, 0.9999978984589737, "RC02"),
    (-0.004987541511039051, 4.196019744216237e-4, "RC01"), (-200.0, 1e-100, "extra"), (-5.0, 1e-250, "extra"),
    (math.log(2.03e-313), math.nextafter(0.0, 1.0), "RC06"), (-1e-6, 0.9999, "RC03"),
]


def category(x, c, v):
    if x <= -300.0 or c < 1e-300:
        return "estremo"
    if c > 1 - 1e-6:
        return "quasi saturo"
    if math.log(c) < -50:
        return "deep OTM"
    if x == 0.0:
        return "ATM"
    if abs(x) <= 1e-3:
        return "near-ATM"
    return "tipico"


def scope(x, c, v):
    """CORE; CORE_LIMITE_FORMULAZIONE = near-ATM con v <= 1e-3 (DV8, t1_validation REPORT §4)."""
    if abs(x) <= 1e-3 and v <= 1e-3 and c <= 0.5:
        return "CORE_LIMITE_FORMULAZIONE"
    return "CORE"


def amplification(x, c, v):
    """(N+ + N-)/(N+ - N-) sul ramo ln c (cancellazione di eq. (6), P2 A10); 1 sul ramo ln(1-c) (somma)."""
    if c > 0.5:
        return 1.0
    with mp.workdps(mp_ref.DPS):
        x, v = mp.mpf(x), mp.mpf(v)
        h, t = x / v, v / 2
        ex = lambda z: mp.erfc(z) * mp.exp(z * z)
        Np, Nm = ex(-(h + t) / mp.sqrt(2)), ex(-(h - t) / mp.sqrt(2))
        return float((Np + Nm) / (Np - Nm))


def _ulps(diff, ref):
    with mp.workdps(mp_ref.DPS):
        return float(abs(diff) / mp.mpf(math.ulp(ref)))


def v_ref_of(tag):
    return float(tag.split("v=")[1]) if "v=" in tag else None


def analyse(x, c, tag):
    vs = mp_ref.vstar(x, c)
    v_l3 = mp_ref.l3_exact(x, c)[0]
    br = "ec" if c <= 0.5 else "halley"
    it_mp = mp_ref.iterate_mp(x, c, v_l3, br)
    with mp.workdps(mp_ref.DPS):
        tol = mp.mpf(10) ** -(mp_ref.DPS - 25) * vs
        mono_mp = all(it_mp[i + 1] >= it_mp[i] - tol for i in range(3))
        below_mp = all(v <= vs + tol for v in it_mp)
        method_err = float((vs - it_mp[-1]) / vs)
        res = solve_normalized(x, c)
        vd = res.v
        it_d = res.refine.iterates
        above = [i for i, v in enumerate(it_d) if mp.mpf(v) > vs]
        err_rel = float(abs(mp.mpf(vd) - vs) / vs)
        signed = float((mp.mpf(vd) - vs) / vs)
        cv = mp_ref.black_c(x, vd)
        if c <= 0.5:
            resid = float((cv - c) / c)
        else:
            resid = float(((1 - cv) - (1 - mp.mpf(c))) / (1 - mp.mpf(c)))
    kap = mp_ref.kappa_iv(x, c, vs)
    v_float = float(vs)
    amp = amplification(x, c, vs)
    with mp.workdps(mp_ref.DPS):
        dev = float(abs(mp.mpf(vd) - it_mp[-1]) / it_mp[-1])
    vref = v_ref_of(tag)
    extra = dict(amplificazione=amp, dev_float_rel=dev, dev_float_ulp=mp_ref.ulp_distance(vd, it_mp[-1]),
                 dev_float_su_eps_1pAk=dev / (EPS * (1 + amp * kap)),
                 v_ref=vref, err_ulp_vs_vref=(abs(vd - vref) / math.ulp(vref)) if vref else None,
                 errore_metodo_3passi_ulp=_ulps(vs - it_mp[-1], v_float))
    return dict(
        x=x, c=c, tag=tag, v_star=v_float, categoria=category(x, c, v_float), perimetro=scope(x, c, v_float),
        ramo=res.refine.branch.value, stato=res.status.value, seed=res.seed.source.value,
        mp_monotono=mono_mp, mp_sotto_vstar=below_mp, errore_metodo_3passi_rel=method_err,
        v=vd, err_rel=err_rel, err_rel_segnato=signed, err_ulp=mp_ref.ulp_distance(vd, vs),
        kappa_iv=kap, err_su_eps_1pk=err_rel / (EPS * (1 + kap)), residuo_prezzo_rel=resid,
        residuo_prezzo_eps=abs(resid) / EPS, iterate_double_sopra_vstar=above,
        passi_non_monotoni_double=list(res.refine.non_monotone_steps),
        **extra,
    )


def summarize(rows):
    def mx(key, rs):
        return max((r[key] for r in rs), default=None)
    out = {}
    for cat in sorted({r["categoria"] for r in rows}):
        rs = [r for r in rows if r["categoria"] == cat]
        out[cat] = dict(n=len(rs), max_err_ulp=mx("err_ulp", rs), max_err_rel=mx("err_rel", rs),
                        mediana_err_ulp=float(np.median([r["err_ulp"] for r in rs])),
                        max_err_su_eps_1pk=mx("err_su_eps_1pk", rs), max_residuo_eps=mx("residuo_prezzo_eps", rs),
                        max_errore_metodo=mx("errore_metodo_3passi_rel", rs),
                        max_errore_metodo_ulp=mx("errore_metodo_3passi_ulp", rs),
                        max_dev_float_ulp=mx("dev_float_ulp", rs),
                        max_dev_float_su_eps_1pAk=mx("dev_float_su_eps_1pAk", rs),
                        max_err_ulp_vs_vref=mx("err_ulp_vs_vref", [r for r in rs if r["v_ref"]]))
    return out


def main():
    pts = [(x, c, tag) for x, c, tag in grid_points()] + EXTRA
    rows = [analyse(*p) for p in pts]
    for r in rows:
        if r["perimetro"] != "CORE":
            r["categoria"] = r["categoria"] + " (limite formulazione)"
    sint = dict(
        n_punti=len(rows),
        stati={s: sum(r["stato"] == s for r in rows) for s in {r["stato"] for r in rows}},
        rami={b: sum(r["ramo"] == b for r in rows) for b in {r["ramo"] for r in rows}},
        mp_violazioni_monotonia=sum(not r["mp_monotono"] for r in rows),
        mp_violazioni_lower_bound=sum(not r["mp_sotto_vstar"] for r in rows),
        max_errore_metodo_3passi=max(r["errore_metodo_3passi_rel"] for r in rows),
        n_punti_con_passi_non_monotoni_double=sum(bool(r["passi_non_monotoni_double"]) for r in rows),
        n_punti_con_iterate_double_sopra_vstar=sum(bool(r["iterate_double_sopra_vstar"]) for r in rows),
        n_risultati_finali_sopra_vstar=sum(r["err_rel_segnato"] > 0 for r in rows),
        per_categoria=summarize(rows),
    )
    out = dict(ambiente=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                             mpmath=mp.__version__, mp_dps=mp_ref.DPS, platform=platform.platform()),
               sintesi=sint, punti=rows)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(sint, indent=1))
    print("--- peggiori deviazioni floating (normalizzate)")
    for r in sorted(rows, key=lambda r: -r["dev_float_su_eps_1pAk"])[:6]:
        print({k: r[k] for k in ("x", "c", "categoria", "dev_float_ulp", "amplificazione", "kappa_iv", "dev_float_su_eps_1pAk")})
    print("--- errore di metodo > 1 ulp")
    for r in rows:
        if r["errore_metodo_3passi_ulp"] > 1:
            print({k: r[k] for k in ("x", "c", "v_star", "categoria", "errore_metodo_3passi_rel", "errore_metodo_3passi_ulp", "err_ulp")})
    for r in rows:
        if r["tag"] in ("RC01", "RC02", "RC03", "RC06"):
            print(r["tag"], {k: r[k] for k in ("v", "v_star", "err_ulp", "residuo_prezzo_eps", "stato", "seed")})


if __name__ == "__main__":
    main()
