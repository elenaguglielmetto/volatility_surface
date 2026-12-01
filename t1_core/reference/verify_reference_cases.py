"""Verifica dei casi di riferimento LF2026 (passo 2).

1. Trascrizione: ogni frammento LaTeX dei valori pubblicati deve comparire nel sorgente, dentro le righe dichiarate.
2. Ricalcolo indipendente in multiprecisione (mpmath, 80 o 130 cifre) dei valori pubblicati. È solo un calcolo
   di riferimento della formula di Black (eq. (3)) e della sua inversione per bisezione: NON è il solver ThiopheneIV.

Uso:  python -I verify_reference_cases.py   (dalla cartella t1_core/reference)
Scrive LF2026_reference_cases_mp_check.json.
"""
import json
import math
import re
from pathlib import Path

import mpmath as mp

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CASES = json.loads((HERE / "LF2026_reference_cases.json").read_text(encoding="utf-8"))
TEX = (ROOT / CASES["source"]["tex"]).read_text(encoding="utf-8").splitlines()


def norm(s):
    return re.sub(r"\s+", "", s)


def c_mp(x, v):
    """Prezzo normalizzato, eq. (3), calcolato con la forma erfcx (identità esatta) per evitare cancellazioni."""
    x, v = mp.mpf(x), mp.mpf(v)
    h, t = x / v, v / 2
    ex = lambda z: mp.erfc(z) * mp.exp(z * z)
    return mp.exp(-(h * h + t * t) / 2 - x / 2) / 2 * (ex(-(h + t) / mp.sqrt(2)) - ex(-(h - t) / mp.sqrt(2)))


def q_mp(x, v):
    x, v = mp.mpf(x), mp.mpf(v)
    h, t = x / v, v / 2
    return mp.ncdf(-(h + t)) + mp.exp(-x) * mp.ncdf(h - t)


def root_v(x, target_log, upper=False, lo=mp.mpf("1e-40"), hi=mp.mpf(100)):
    """Radice di ln c(x,v) = target (o ln(1-c) = target se upper) per bisezione in ln v (funzione monotona)."""
    f = (lambda v: mp.log(q_mp(x, v)) - target_log) if upper else (lambda v: mp.log(c_mp(x, v)) - target_log)
    a, b = mp.log(lo), mp.log(hi)
    sa = f(mp.e ** a)
    for _ in range(400):
        m = (a + b) / 2
        sm = f(mp.e ** m)
        if (sm > 0) == (sa > 0):
            a, sa = m, sm
        else:
            b = m
    return mp.e ** ((a + b) / 2)


def ulps(a, b_mp):
    return float(abs(mp.mpf(a) - b_mp) / mp.mpf(math.ulp(float(b_mp))))


def main():
    out = {"transcription": [], "mp_checks": {}}
    # 1. trascrizione
    fails = 0
    for case in CASES["cases"]:
        lo, hi = case["tex_lines"]
        window = norm("\n".join(TEX[lo - 1:hi]))
        for group in ("inputs", "published_outputs"):
            for name, item in case[group].items():
                if not item.get("latex"):
                    continue
                ok = norm(item["latex"]) in window
                fails += not ok
                out["transcription"].append({"case": case["id"], "field": name, "found_in_declared_lines": ok})
    out["transcription_failures"] = fails

    mp.mp.dps = 80
    r = {}
    # RC01
    x_ex = mp.log(mp.mpf(100) / mp.mpf("100.5"))
    xd = float("-0.004987541511039051")
    vd = 0.05 * math.sqrt(0.01)
    c1 = c_mp(xd, vd)
    r["RC01"] = {
        "x_published_minus_ln(100/100.5)_in_ulp": ulps(xd, x_ex),
        "exp_x_published_equals_double(100/100.5)": float("0.9950248756218906") == 100 / 100.5,
        "x_published_equals_math.log(100/100.5)": xd == math.log(100 / 100.5),
        "v_ref_published_equals_0.05*sqrt(0.01)_double": float("0.005000000000000001") == vd,
        "c_mp_at_published_inputs": mp.nstr(c1, 20),
        "c_published_ulp_from_mp": ulps(float("4.196019744216237e-4"), c1),
        "ln_c_published_ulp_from_mp": ulps(float("-7.776203975967922"), mp.log(c1)),
    }
    # RC02
    xd = float("-9.999500033332494e-5")
    vd = float("9.486832980505138")
    c2, q2 = c_mp(xd, vd), q_mp(xd, vd)
    d1 = mp.mpf(xd) / vd + mp.mpf(vd) / 2
    r["RC02"] = {
        "x_published_equals_math.log(100/100.01)": xd == math.log(100 / 100.01),
        "v_ref_published_equals_3*sqrt(10)_double": vd == 3 * math.sqrt(10),
        "c_published_ulp_from_mp": ulps(float("0.9999978984589737"), c2),
        "one_minus_c_published_ulp_from_mp": ulps(float("2.1015410263114376e-6"), q2),
        "ln_c_published_ulp_from_mp": ulps(float("-2.1015432345450336e-6"), mp.log(c2)),
        "one_minus_c_published_vs_1_minus_c_published_double": float("2.1015410263114376e-6") - (1 - float("0.9999978984589737")),
        "normalised_vega_mp": mp.nstr(mp.npdf(d1), 6),
        "one_minus_c_mp": mp.nstr(q2, 17),
        "one_minus_c_published_rel_diff_from_mp": float(abs(mp.mpf(float("2.1015410263114376e-6")) - q2) / q2),
        "ln_c_mp": mp.nstr(mp.log(c2), 17),
        "ln_c_published_rel_diff_from_mp": float(abs(mp.mpf(float("-2.1015432345450336e-6")) - mp.log(c2)) / abs(mp.log(c2))),
        "diagnosi": "1-c pubblicato = 1 - c_pubblicato in double: circa 9 cifre corrette. ln c pubblicato con la stessa precisione. Da non usare come riferimento ad alta precisione (A39).",
    }
    r["RC01"]["c_published_rel_diff_from_mp"] = float(abs(mp.mpf(float("4.196019744216237e-4")) - c1) / c1)
    r["RC01"]["diagnosi"] = "c pubblicato a circa 2e-14 relativo (150 ulp) dal Black esatto agli input pubblicati; ln c pubblicato = math.log(c pubblicato). Valori probabilmente calcolati in doppia precisione (A39)."
    # RC03
    vstar = root_v(-1e-6, mp.log(1 - mp.mpf(0.9999)), upper=True, hi=mp.mpf(60))
    r["RC03"] = {
        "v_star_mp": mp.nstr(vstar, 25),
        "v_star_published_digits_agree": mp.nstr(vstar, 20).startswith("7.781184015461383956"),
        "thiopheneiv_output_ulp_from_mp_v_star": ulps(float("7.781184015461386"), vstar),
        "polish_forced_output_ulp_from_mp_v_star": ulps(float("7.781184015461925"), vstar),
    }
    # RC04 (fuori perimetro, solo verifica dei valori pubblicati)
    mp.mp.dps = 130
    xd = -1e-14
    vref = root_v(xd, mp.mpf(-100), lo=mp.mpf("1e-20"), hi=mp.mpf("1e-10"))
    r["RC04"] = {
        "exp_x_published_equals_double_exp(-1e-14)": float("0.99999999999999") == math.exp(-1e-14),
        "c_published_ulp_from_exp(-100)": ulps(float("3.720075976020836e-44"), mp.exp(-100)),
        "C_OTM_published_ulp_from_Fstar*c": ulps(float("3.7200759760207988e-44"), mp.mpf(float("0.99999999999999")) * mp.mpf(float("3.720075976020836e-44"))),
        "ln_m_minus_ln_c_mp": mp.nstr(mp.log(mp.mpf(1e-14)) - mp.log(mp.mpf(float("3.720075976020836e-44"))), 17),
        "v_ref_mp": mp.nstr(vref, 20),
        "v_ref_published_ulp_from_mp": ulps(float("9.155604419747139e-16"), vref),
        "v_hat_rel_diff_from_mp": float(abs(mp.mpf(float("9.155604419747184e-16")) - vref) / vref),
        "control_ln_c_mp_at_v_1.25e-15": mp.nstr(mp.log(c_mp(xd, 1.25e-15)), 16),
    }
    # RC05
    xd, cd, vd = -1e-8, 1e-16, float("1.9952018436169516e-9")
    beta = mp.mpf(cd) * mp.exp(mp.mpf(xd) / 2)
    r["RC05"] = {
        "beta_mp": mp.nstr(beta, 17),
        "ln_m_over_beta_mp": mp.nstr(mp.log(mp.mpf(1e-8) / beta), 17),
        "price_at_published_v_mp": mp.nstr(c_mp(xd, vd), 17),
        "m_over_v_mp": mp.nstr(mp.mpf(1e-8) / vd, 17),
    }
    mp.mp.dps = 80
    # RC06 (input scelto da noi)
    x6 = math.log(2.03e-313)
    r["RC06"] = {"x_used_our_choice": repr(x6), "exp_x_used": repr(math.exp(x6)), "c": repr(math.nextafter(0.0, 1.0)),
                 "note": "Nessun output pubblicato; il test verificherà solo che il seed riparato sia finito e > 0."}
    # RC07-09: Table 1 (3 cifre)
    for cid, ratio, v, cref in [("RC07", 0.925, 2.99e-2, 4.42e-5), ("RC08", 0.955, 5.00e-2, 4.94e-3),
                                ("RC09", 0.995, 6.30e-3, 7.65e-4)]:
        cm = c_mp(math.log(ratio), v)
        r[cid] = {"c_mp_at_rounded_inputs": mp.nstr(cm, 10), "c_ref_published": cref,
                  "agrees_to_3_significant_digits": float(mp.nstr(cm, 3)) == cref}
    # Ipotesi AI per RC07: "two-week, 15% vol" con T = 10/252 (dieci giorni di borsa) -> v = 0.15*sqrt(10/252) = 0.02988
    v7 = 0.15 * math.sqrt(10 / 252)
    cm7 = c_mp(math.log(0.925), v7)
    r["RC07"]["ipotesi_AI_T_10_su_252"] = {"v": v7, "c_mp": mp.nstr(cm7, 10),
                                         "agrees_to_3_significant_digits": float(mp.nstr(cm7, 3)) == 4.42e-5}
    out["mp_checks"] = r
    (HERE / "LF2026_reference_cases_mp_check.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"transcription_failures": fails, **r}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
