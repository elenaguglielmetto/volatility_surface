"""Criteri di accuratezza del motore T1 (risoluzione INGEGNERISTICA di Q4; la decisione accademica resta aperta).

Quantità (input = prezzo OTM normalizzato c in doppia precisione, interpretato come esatto):
  v*        volatilità totale esatta che inverte c (mpmath)
  E_iv      errore relativo in avanti sulla volatilità: |v_hat - v*| / v*
  E_ulp     lo stesso in ulp di v*
  R_back    residuo relativo all'indietro: |c(v_hat) - c| / c, con c(.) esatto (mpmath)
  kappa_c   condizionamento dell'input: |d ln v / d ln c| = c / (v phi(d1))
            -> l'arrotondamento dell'input (eps/2 relativo) produce da solo un errore ~ eps kappa_c / 2
  E_ref     errore contro la volatilità GENERATRICE v_ref (metrica del paper, Table 4): include l'effetto
            dell'arrotondamento del prezzo di input, non solo del solver

Criteri [ENG-6] (soglie scelte prima del benchmark, motivate dal condizionamento):
  C1 "numerico"   E_iv <= 16 eps max(1, kappa_c)    -> errore non peggiore di quello prodotto da una perturbazione
                  di 16 ulp relativi del prezzo di input (o 16 ulp di v se il problema è ben condizionato)
  C2 "mercato"    E_iv <= 1e-10                      -> irrilevante rispetto a qualunque spread denaro/lettera
  Il residuo all'indietro R_back è riportato (non è un criterio di accettazione: un residuo piccolo con kappa grande
  può nascondere un errore grande in v, e viceversa).
"""
import math

import mpmath as mp

EPS = 2.0 ** -52
C1_FACTOR = 16
C2_TOL = 1e-10
DPS = 40


def black_c(x, v):
    with mp.workdps(DPS):
        x, v = mp.mpf(x), mp.mpf(v)
        return mp.ncdf(x / v + v / 2) - mp.exp(-x) * mp.ncdf(x / v - v / 2)


def vstar_from_ref(x, c, v_ref, steps=3):
    """v* esatto per l'input c (double) partendo da v_ref (che genera c a meno dell'arrotondamento): Newton in mp."""
    with mp.workdps(DPS):
        xm, cm, v = mp.mpf(x), mp.mpf(c), mp.mpf(v_ref)
        for _ in range(steps):
            d1 = xm / v + v / 2
            v = v - (black_c(xm, v) - cm) / mp.npdf(d1)
        return v


def metrics(x, c, v_hat, v_star, v_ref=None):
    with mp.workdps(DPS):
        vs = mp.mpf(v_star)
        d1 = mp.mpf(x) / vs + vs / 2
        kappa = float(mp.mpf(c) / (vs * mp.npdf(d1)))
        out = dict(kappa_c=kappa)
        if v_hat is None or not math.isfinite(v_hat) or v_hat <= 0:
            out.update(E_iv=math.inf, E_ulp=math.inf, R_back=math.inf, C1=False, C2=False)
        else:
            e = float(abs(mp.mpf(v_hat) - vs) / vs)
            out.update(E_iv=e, E_ulp=float(abs(mp.mpf(v_hat) - vs) / mp.mpf(math.ulp(float(vs)))),
                       R_back=float(abs(black_c(x, v_hat) - mp.mpf(c)) / mp.mpf(c)),
                       C1=e <= C1_FACTOR * EPS * max(1.0, kappa), C2=e <= C2_TOL)
        if v_ref is not None and v_hat is not None and math.isfinite(v_hat):
            out["E_ref_ulp"] = abs(v_hat - v_ref) / math.ulp(v_ref)
        return out
