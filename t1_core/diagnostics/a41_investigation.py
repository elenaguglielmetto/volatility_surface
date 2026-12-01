"""Indagine diagnostica su A41: errore di METODO dopo esattamente 3 passi dal seed L3 (solo diagnostica).

Esecuzione (dalla cartella del progetto):
    python -m t1_core.diagnostics.a41_investigation
Scrive t1_core/diagnostics/a41_investigation.json.

Che cosa fa (richiesta del 2026-11-15):
  1. Scansione (h = x/v, v) per localizzare la regione con errore di metodo grande (mp a 50 cifre).
  2. Casi peggiori: input binari esatti (float.hex), seed L3 (double e mp), 3 iterate (double e mp),
     radice v_* con DUE metodi indipendenti (Newton sul log-prezzo da L3; bisezione/Anderson a 150 cifre).
  3. Separazione: troncamento = v_* - v_3^mp (seed esatto, passi esatti); floating = v_3^double - v_3^mp.
  4. Appartenenza alle regioni del paper: box A38 (c <= 5e-4, |x| < 0.01), box riparazione B.2
     (c < 1e-4, |x| < 0.01), box microscopico B.1 (c <= 1e-6, |x| <= 1e-8); griglia Corners near-ATM
     dell'App. A (LaTeX righe 1066–1073), ricostruita con S = 100, r = 0 (F = S).
  5. Quarto passo SOLO come diagnostica (mp e double): NON entra nell'algoritmo di produzione.
"""
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np

from t1_core.iterations import euler_chebyshev_step, halley_step, solve_normalized, targets, Branch
from t1_core.seed import l3_seed
from t1_core.tests import mp_ref
from t1_core.diagnostics.iterations_diagnostics import amplification

EPS = 2.0 ** -52
OUT = Path(__file__).with_name("a41_investigation.json")


def boxes(x, c):
    return dict(A38_box=(c <= 5e-4 and abs(x) < 0.01), B2_repair_box=(c < 1e-4 and abs(x) < 0.01),
                B1_micro_box=(c <= 1e-6 * (1 + 1e-12) and abs(x) <= 1e-8))


def method_error(x, c, dps):
    old = mp_ref.DPS
    mp_ref.DPS = dps
    try:
        vs = mp_ref.vstar(x, c)
        v0 = mp_ref.l3_exact(x, c)[0]
        it = mp_ref.iterate_mp(x, c, v0, "ec" if c <= 0.5 else "halley", n=4)
        with mp.workdps(dps):
            return vs, it, float((vs - it[0]) / vs), float((vs - it[3]) / vs), float((vs - it[4]) / vs)
    finally:
        mp_ref.DPS = old


def scan():
    rows = []
    for v in np.logspace(-4, 0, 17):
        for h in -np.logspace(-2, np.log10(5), 25):
            x = float(h * v)
            c = float(mp_ref.black_c(x, float(v)))
            if not (0 < c < 1) or any(boxes(x, c).values()) and boxes(x, c)["B1_micro_box"]:
                continue
            vs, _, seed_err, e3, _ = method_error(x, c, 50)
            floor = EPS * (1 + amplification(x, c, vs) * mp_ref.kappa_iv(x, c, vs))   # rumore del double (DV8)
            rows.append(dict(h=float(h), v=float(v), x=x, c=c, seed_rel_below=seed_err, method_err_rel=e3,
                             pavimento_double_rel=floor, troncamento_su_pavimento=e3 / floor,
                             method_err_ulp=e3 * float(vs) / math.ulp(float(vs)), **boxes(x, c)))
    return rows


def corners_near_atm():
    """Griglia Corners near-ATM small-price (LF2026 App. A, righe 1070–1073). S = 100, r = 0 (ipotesi: F = S)."""
    rows = []
    for K in (100.5, 101, 102, 105, 110):
        for T in (0.001, 0.005, 0.01):
            for sig in (0.005, 0.01, 0.02, 0.05):
                x = math.log(100.0 / K)
                v = sig * math.sqrt(T)
                c = float(mp_ref.black_c(x, v))
                if not 0.0 < c < 1.0:                  # prezzo non rappresentabile in double: escluso e contato
                    rows.append(dict(K=K, T=T, sigma=sig, x=x, v_ref=v, c=c, escluso="c non rappresentabile"))
                    continue
                vs, _, seed_err, e3, _ = method_error(x, c, 50)
                res = solve_normalized(x, c)
                rows.append(dict(K=K, T=T, sigma=sig, x=x, v_ref=v, h=x / v, c=c, seed_rel_below=seed_err,
                                 method_err_ulp=e3 * float(vs) / math.ulp(float(vs)),
                                 double_err_ulp_vs_vref=abs(res.v - v) / math.ulp(v), **boxes(x, c)))
    return rows


def vstar_bisection(x, c, dps=150):
    """Secondo riferimento indipendente: radice di c(x, v) - c con findroot (Anderson) su un bracket."""
    with mp.workdps(dps):
        xm, cm = mp.mpf(x), mp.mpf(c)
        f = lambda v: mp.log(mp.ncdf(xm / v + v / 2) - mp.exp(-xm) * mp.ncdf(xm / v - v / 2)) - mp.log(cm)
        lo = mp.mpf(1e-6)
        hi = mp.mpf(1)
        while f(hi) < 0:
            hi *= 2
        return mp.findroot(f, (lo, hi), solver="anderson", tol=mp.mpf(10) ** -(dps - 10))


def detail(x, c):
    vs, it_mp, seed_err, e3, e4 = method_error(x, c, 100)
    vs2 = vstar_bisection(x, c)
    res = solve_normalized(x, c)
    it_d = list(res.refine.iterates)
    branch, target = targets(c)
    st = (euler_chebyshev_step if branch is Branch.LOG_C else halley_step)(x, res.v, target)  # 4° passo: diagnostica
    with mp.workdps(100):
        def ulps(a, b):
            return float(abs(mp.mpf(a) - b) / mp.mpf(math.ulp(float(vs))))
        out = dict(
            x=x, c=c, x_hex=float.hex(x), c_hex=float.hex(c), h=x / float(vs), **boxes(x, c),
            v_star=mp.nstr(vs, 30), v_star_bisezione_150cifre=mp.nstr(vs2, 30),
            accordo_due_radici_rel=float(abs(vs - vs2) / vs),
            seed_L3_double=l3_seed(x, c).v, seed_L3_mp=mp.nstr(it_mp[0], 25), seed_sotto_vstar_rel=seed_err,
            iterate_mp=[mp.nstr(v, 25) for v in it_mp[:4]],
            iterate_double=it_d,
            err_rel_iterate_mp=[float((vs - v) / vs) for v in it_mp],
            troncamento_3passi_rel=e3, troncamento_3passi_ulp=ulps(it_mp[3], vs),
            troncamento_4passi_rel=e4,
            floating_v3d_meno_v3mp_ulp=float((mp.mpf(it_d[3]) - it_mp[3]) / mp.mpf(math.ulp(float(vs)))),
            errore_totale_double_ulp=ulps(it_d[3], vs),
            quarto_passo_double=st.v_next, quarto_passo_double_err_ulp=ulps(st.v_next, vs),
        )
    floor = EPS * (1 + amplification(x, c, vs) * mp_ref.kappa_iv(x, c, vs))
    out.update(amplificazione=amplification(x, c, vs), pavimento_double_rel=floor,
               pavimento_double_ulp=floor * float(vs) / math.ulp(float(vs)), troncamento_su_pavimento=e3 / floor)
    return out


def main():
    sc = scan()
    worst = sorted(sc, key=lambda r: -r["method_err_ulp"])[:8]
    big = [r for r in sc if r["method_err_ulp"] > 1]
    region = dict(
        n_scansione=len(sc), n_errore_metodo_sopra_1ulp=len(big),
        h_range_sopra_1ulp=[min(r["h"] for r in big), max(r["h"] for r in big)] if big else None,
        v_range_sopra_1ulp=[min(r["v"] for r in big), max(r["v"] for r in big)] if big else None,
        frazione_sopra_1ulp_dentro_box_A38=(sum(r["A38_box"] for r in big) / len(big)) if big else None,
        max_errore_metodo_ulp=max(r["method_err_ulp"] for r in sc),
        max_errore_metodo_rel=max(r["method_err_rel"] for r in sc),
        max_troncamento_su_pavimento_double=max(r["troncamento_su_pavimento"] for r in sc),
        n_troncamento_sopra_pavimento=sum(r["troncamento_su_pavimento"] > 1 for r in sc),
    )
    cn_all = corners_near_atm()
    cn = [r for r in cn_all if "escluso" not in r]
    corners = dict(n_griglia=len(cn_all), n_esclusi_c_non_rappresentabile=len(cn_all) - len(cn), n=len(cn), n_box_A38=sum(r["A38_box"] for r in cn),
                   max_errore_metodo_ulp=max(r["method_err_ulp"] for r in cn),
                   n_sopra_1ulp=sum(r["method_err_ulp"] > 1 for r in cn),
                   max_errore_double_vs_vref_ulp=max(r["double_err_ulp_vs_vref"] for r in cn))
    visible = sorted(sc, key=lambda r: -r["troncamento_su_pavimento"])[:3]   # troncamento sopra il rumore
    cases = ([(-0.004987541511039051, 4.196019744216237e-4)] + [(r["x"], r["c"]) for r in worst[:5]]
             + [(r["x"], r["c"]) for r in visible])
    det = [detail(x, c) for x, c in cases]
    out = dict(regione=region, corners_near_atm=corners, casi_dettaglio=det, peggiori_scansione=worst,
               scansione=sc, corners_righe=cn_all)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dict(regione=region, corners=corners), indent=1))
    for r in worst:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    for d in det:
        print(json.dumps({k: d[k] for k in ("x_hex", "c_hex", "h", "A38_box", "accordo_due_radici_rel",
                                            "seed_sotto_vstar_rel", "err_rel_iterate_mp", "troncamento_3passi_ulp",
                                            "floating_v3d_meno_v3mp_ulp", "errore_totale_double_ulp",
                                            "troncamento_4passi_rel", "quarto_passo_double_err_ulp",
                                            "pavimento_double_ulp", "troncamento_su_pavimento")}))


if __name__ == "__main__":
    main()
