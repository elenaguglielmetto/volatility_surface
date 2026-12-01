"""Diagnostica end-to-end del passo 6: quotazioni -> implied_volatility contro riferimenti mp indipendenti.

Esecuzione (dalla cartella del progetto):
    python -m t1_core.diagnostics.api_diagnostics
Scrive t1_core/diagnostics/api_diagnostics.json. Nessun benchmark di velocità.

Per ogni quotazione (prezzo = Black in mp, arrotondato a double):
  - errore di normalizzazione: (x, c) calcolati contro (x, c) esatti degli stessi double;
  - errore totale contro v_* della quotazione (mp, senza arrotondamenti intermedi) e contro v_ref = sigma sqrt(T);
  - scomposizione: |v - v_*(quote)| <= |v*(x,c) - v*(quote)| + troncamento A41 + deviazione floating.
"""
import json
import math
import platform
from pathlib import Path

import mpmath as mp
import numpy as np
import scipy

from t1_core.api import Outcome, implied_volatility
from t1_core.diagnostics.iterations_diagnostics import amplification
from t1_core.tests import mp_ref

EPS = 2.0 ** -52
OUT = Path(__file__).with_name("api_diagnostics.json")

QUOTE_K = (50.0, 80.0, 95.0, 99.5, 100.5, 105.0, 120.0, 200.0, 1000.0)
QUOTE_T = (0.01, 0.25, 2.0)
QUOTE_SIGMA = (0.05, 0.2, 0.8, 3.0)


def quotes():
    out = []
    i = 0
    for K in QUOTE_K:
        for T in QUOTE_T:
            for sig in QUOTE_SIGMA:
                for opt in ("call", "put"):
                    D = 1.0 if i % 2 == 0 else 0.97
                    i += 1
                    price = float(mp_ref.black_quote(opt == "call", 100.0, K, sig, T, D))
                    out.append((opt, price, 100.0, K, T, D, sig))
    out.append(("call", float(mp_ref.black_quote(True, 1.37, 1.37, 0.3, 0.5)), 1.37, 1.37, 0.5, 1.0, 0.3))  # ATM
    return out


def analyse(opt, price, F, K, T, D, sig):
    is_call = opt == "call"
    res = implied_volatility(opt, price, F, K, T, D)
    row = dict(opt=opt, price=price, F=F, K=K, T=T, D=D, sigma_ref=sig, outcome=res.outcome.value, status=res.status)
    if res.outcome is not Outcome.OK:
        x_ex, c_ex = mp_ref.normalize_exact(is_call, price, F, K, D)
        row.update(c_exact=float(c_ex), was_itm=res.diagnostics.was_itm)
        return row
    d = res.diagnostics
    x_ex, c_ex = mp_ref.normalize_exact(is_call, price, F, K, D)
    vq = mp_ref.vstar_quote(is_call, price, F, K, T, D)
    vs = mp_ref.vstar(d.x, d.c)
    v0 = mp_ref.l3_exact(d.x, d.c)[0]
    it = mp_ref.iterate_mp(d.x, d.c, v0, "ec" if d.c <= 0.5 else "halley")
    v_ref = sig * math.sqrt(T)
    with mp.workdps(mp_ref.DPS):
        ulp = mp.mpf(math.ulp(float(vq)))
        row.update(
            x=d.x, c=d.c, branch=d.branch, was_itm=d.was_itm, itm_amplification=d.itm_amplification,
            err_c_rel_eps=float(abs(mp.mpf(d.c) - c_ex) / c_ex) / EPS,
            err_x_abs_eps=float(abs(mp.mpf(d.x) - x_ex)) / EPS,
            v=res.v, sigma=res.sigma, v_star_quote=float(vq),
            err_ulp_vs_vstar_quote=float(abs(mp.mpf(res.v) - vq) / ulp),
            err_rel_vs_vstar_quote=float(abs(mp.mpf(res.v) - vq) / vq),
            err_ulp_vs_vref=abs(res.v - v_ref) / math.ulp(v_ref),
            parte_normalizzazione_ulp=float(abs(vs - vq) / ulp),
            parte_troncamento_ulp=float(abs(vs - it[-1]) / ulp),
            parte_floating_ulp=float(abs(mp.mpf(res.v) - it[-1]) / ulp),
            float_tol_rel=8 * EPS * (1 + amplification(d.x, d.c, vs) * mp_ref.kappa_iv(d.x, d.c, vs)),
        )
    return row


def main():
    rows = [analyse(*q) for q in quotes()]
    ok = [r for r in rows if r["outcome"] == "OK"]
    sint = dict(
        n_quotazioni=len(rows),
        esiti={o: sum(r["outcome"] == o for r in rows) for o in {r["outcome"] for r in rows}},
        stati={s: sum(r["status"] == s for r in rows) for s in {r["status"] for r in rows}},
        max_err_ulp_vs_vstar_quote=max(r["err_ulp_vs_vstar_quote"] for r in ok),
        mediana_err_ulp_vs_vstar_quote=float(np.median([r["err_ulp_vs_vstar_quote"] for r in ok])),
        max_err_rel_vs_vstar_quote=max(r["err_rel_vs_vstar_quote"] for r in ok),
        max_err_ulp_vs_vref=max(r["err_ulp_vs_vref"] for r in ok),
        max_parte_normalizzazione_ulp=max(r["parte_normalizzazione_ulp"] for r in ok),
        max_parte_troncamento_ulp=max(r["parte_troncamento_ulp"] for r in ok),
        max_parte_floating_ulp=max(r["parte_floating_ulp"] for r in ok),
        max_err_c_rel_eps=max(r["err_c_rel_eps"] for r in ok),
        max_itm_amplification=max(r["itm_amplification"] for r in ok),
    )
    out = dict(ambiente=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                             mpmath=mp.__version__, mp_dps=mp_ref.DPS, platform=platform.platform()),
               sintesi=sint, righe=rows)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(sint, indent=1))
    for r in sorted(ok, key=lambda r: -r["err_ulp_vs_vstar_quote"])[:6]:
        print({k: r[k] for k in ("opt", "K", "T", "sigma_ref", "D", "branch", "itm_amplification", "err_ulp_vs_vstar_quote",
                                 "parte_normalizzazione_ulp", "parte_troncamento_ulp", "parte_floating_ulp", "err_ulp_vs_vref")})
    for r in rows:
        if r["outcome"] != "OK":
            print("NON OK:", {k: r[k] for k in ("opt", "K", "T", "sigma_ref", "price", "outcome", "status", "c_exact", "was_itm")})


if __name__ == "__main__":
    main()
