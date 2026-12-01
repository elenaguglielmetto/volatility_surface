"""Solver di PRODUZIONE per T1 (ibrido documentato). La versione di ricerca (t1_core, ThiopheneIV-core) resta
intatta e riproducibile a parte; qui si aggiungono modifiche ingegneristiche dichiarate.

Algoritmo (decisioni ENG-1 ... ENG-6, docs/T1_DECISIONS.md):
  0. Input normalizzato (x <= 0, 0 < c < 1), come t1_core.
  1. Dominio microscopico ATM (c <= 1e-6, |x| <= 1e-8): dal 2026-11-21 prima il ramo di Bachelier di t1_core
     (LF2026 App. B.1, seed LF2016), poi verifica del residuo; se non rispetta la tolleranza, Let's Be Rational
     (Jäckel) come riserva, scegliendo il residuo minore. [ENG-1, aggiornata dalla ENG-21]
  2. ThiopheneIV-core: seed L3 + esattamente 3 passi (15)/(16) + protezioni DV6 (t1_core, invariato).
  3. Polish (Q20, A41 a livello ingegneristico) [ENG-2]: per c <= 1/2, UN passo di Newton sul prezzo di Jäckel
     (valutatore espanso, come ThiopheneIV+ in LF2026 §3.4/App. C), accettato solo se riduce il residuo di prezzo.
     Rimuove sia il rumore della formula erfcx near-ATM (DV8) sia il troncamento dopo 3 passi (A41).
     Per c > 1/2 nessun polish (come LF2026: il ramo alto resta sull'obiettivo complementare).
     Dal 2026-11-22 [ENG-22] il prezzo di Jäckel viene dal codice C++ originale, revisione 1520 (2024, regioni con
     eta = -13, come LF2026 App. C), non più dal port Python 2013–2014.
  4. Verifica all'indietro [ENG-3]: residuo relativo di prezzo rho (Jäckel per c <= 1/2 se beta non va in underflow;
     altrimenti ln c via erfcx; ln(1-c) via erfcx per c > 1/2) contro la tolleranza res_tol(c) = 64 eps max(1, |ln c|).
  5. Se un passo fallisce (protezione DV6, residuo oltre tolleranza): fallback in ordine LBR -> Brent (bracket
     certificato) [ENG-4]; si sceglie il candidato con residuo minore; se nessuno rispetta la tolleranza, stato
     ACCURACY_WARNING con la migliore stima.
  6. Stima dell'errore in avanti: est_rel_iv_error = kappa * rho, kappa = |d ln v / d ln c| (o ln(1-c)) [ENG-5].
"""
from dataclasses import dataclass, field
from enum import Enum
import math

import t1_lbr
from t1_baselines.baselines import brent as _brent
from t1_core.bachelier_micro import solve_micro
from t1_core.iterations import RefineStatus, solve_normalized as _thiophene
from t1_core.normalization_pricing import (
    MICRO_ABS_X_MAX, MICRO_C_MAX, MICRO_C_TOL, log_c, log_c_derivatives, log_one_minus_c,
    log_one_minus_c_derivatives,
)

EPS = 2.0 ** -52
RES_TOL = 64 * EPS          # base della tolleranza sul residuo relativo di prezzo (backward) [ENG-3]


def res_tol(c):
    """Tolleranza sul residuo relativo calcolato in double: 64 eps max(1, |ln c|).

    Qualsiasi valutatore che ottiene c = exp(ln c) passando per esponenziali di argomento ~|ln c| ha errore relativo
    proprio ~eps |ln c| (deep OTM: |ln c| fino a ~745): la tolleranza deve crescere con |ln c| per non segnalare come
    inaccurati risultati corretti (misurato il 2026-11-16: residuo calcolato 7.8e-14 con residuo vero 1e-17 a ln c = -460).
    """
    return RES_TOL * max(1.0, abs(math.log(c)))
BETA_MIN = 1e-280           # sotto questa soglia beta = c e^{x/2} è troppo vicino all'underflow per Jäckel


class EngineStatus(str, Enum):
    OK = "OK"                                   # ThiopheneIV-core (+ polish per c <= 1/2) entro tolleranza
    OK_FALLBACK_LBR = "OK_FALLBACK_LBR"         # risultato da Let's Be Rational
    OK_FALLBACK_BRENT = "OK_FALLBACK_BRENT"     # risultato da Brent
    OK_MICRO_ATM_BACHELIER = "OK_MICRO_ATM_BACHELIER"   # dominio microscopico risolto con il ramo di Bachelier
    OK_MICRO_ATM_LBR = "OK_MICRO_ATM_LBR"       # dominio microscopico risolto con LBR (riserva)
    ACCURACY_WARNING = "ACCURACY_WARNING"       # migliore stima, residuo oltre tolleranza
    FAILED = "FAILED"                           # nessun candidato finito


@dataclass
class EngineResult:
    v: float
    status: EngineStatus
    path: list = field(default_factory=list)     # passi eseguiti, in ordine
    residual: float = math.nan                   # residuo relativo di prezzo (backward)
    residual_basis: str = ""
    kappa: float = math.nan                      # condizionamento |d ln v / d ln c|
    est_rel_iv_error: float = math.nan           # kappa * residual (stima al primo ordine)
    core_status: str = ""
    notes: list = field(default_factory=list)


def in_micro_atm(x, c):
    return c <= MICRO_C_MAX * (1.0 + MICRO_C_TOL) and abs(x) <= MICRO_ABS_X_MAX


def residual(x, c, v):
    """(rho, base, kappa): residuo relativo di prezzo e condizionamento in v. nan se non calcolabile."""
    if not (math.isfinite(v) and v > 0):
        return math.nan, "invalid", math.nan
    if c <= 0.5:
        beta = c * math.exp(0.5 * x)
        d = log_c_derivatives(x, v)
        kappa = 1.0 / (v * d.g1) if d.ok else math.nan
        if beta > BETA_MIN:
            cj = t1_lbr.c_from_v(x, v)
            return abs(cj - c) / c, "jaeckel_price", kappa
        lc = log_c(x, v)
        return (abs(math.expm1(lc.value - math.log(c))) if lc.ok else math.nan), "erfcx_log_c", kappa
    lq = log_one_minus_c(x, v)
    d = log_one_minus_c_derivatives(x, v)
    if not (lq.ok and d.ok):
        return math.nan, "erfcx_log_1mc", math.nan
    rho_q = abs(math.expm1(lq.value - math.log(1.0 - c)))            # relativo su 1 - c
    kappa = c / (v * (-d.l1) * (1.0 - c))                             # |d ln v / d ln c|
    return rho_q * (1.0 - c) / c, "erfcx_log_1mc", kappa             # riportato relativo a c


def _polish(x, c, v):
    """Un passo di Newton sul prezzo di Jäckel (ThiopheneIV+), accettato solo se riduce il residuo."""
    beta = c * math.exp(0.5 * x)
    if not (c <= 0.5 and beta > BETA_MIN):
        return v, False
    b0 = t1_lbr.normalised_black_call(x, v)
    vega = t1_lbr.normalised_vega(x, v)
    if not (vega > 0 and math.isfinite(vega)):
        return v, False
    v1 = v + (beta - b0) / vega
    if not (math.isfinite(v1) and v1 > 0):
        return v, False
    b1 = t1_lbr.normalised_black_call(x, v1)
    return (v1, True) if abs(b1 - beta) <= abs(b0 - beta) else (v, False)


def _lbr(x, c):
    if c * math.exp(0.5 * x) <= BETA_MIN:
        return math.nan
    try:
        v = t1_lbr.implied_v(x, c)
    except Exception:          # errori della libreria -> nessun candidato (i segnali sotto intrinseco / sopra massimo sono già nan)
        return math.nan
    return v if (math.isfinite(v) and v > 0) else math.nan


def solve(x, c, polish=True):
    """Solver di produzione su input normalizzati. Restituisce EngineResult (non solleva per input numerici validi)."""
    res = EngineResult(math.nan, EngineStatus.FAILED)
    if in_micro_atm(x, c):
        tol = res_tol(c)
        vb, mpath = solve_micro(x, c)
        res.path.append(f"bachelier_micro_{mpath}")
        best = None
        if math.isfinite(vb) and vb > 0:
            rho, basis, kappa = residual(x, c, vb)
            best = (rho if math.isfinite(rho) else math.inf, vb, basis, kappa, EngineStatus.OK_MICRO_ATM_BACHELIER)
        if best is None or not best[0] <= tol:
            v = _lbr(x, c)
            res.path.append("lbr_micro_atm")
            if math.isfinite(v):
                rho, basis, kappa = residual(x, c, v)
                cand = (rho if math.isfinite(rho) else math.inf, v, basis, kappa, EngineStatus.OK_MICRO_ATM_LBR)
                if best is None or cand[0] < best[0]:
                    best = cand
        if best is None:
            return res
        rho, v, basis, kappa, st = best
        res.v, res.residual, res.residual_basis, res.kappa = v, rho, basis, kappa
        res.status = st if rho <= tol else EngineStatus.ACCURACY_WARNING
        res.est_rel_iv_error = kappa * rho if math.isfinite(rho) else math.nan
        return res

    core = _thiophene(x, c)
    res.core_status = core.status.value
    res.path.append("thiophene_core")
    candidates = []
    if core.status is RefineStatus.OK:
        v = core.v
        if polish:
            v, done = _polish(x, c, v)
            if done:
                res.path.append("polish_jaeckel_newton")
        rho, basis, kappa = residual(x, c, v)
        candidates.append(("primary", v, rho, basis, kappa))
        if math.isfinite(rho) and rho <= res_tol(c):
            res.v, res.residual, res.residual_basis, res.kappa = v, rho, basis, kappa
            res.status = EngineStatus.OK
            res.est_rel_iv_error = kappa * rho
            return res
        res.notes.append(f"residuo primario {rho:.3g} oltre la tolleranza {res_tol(c):.3g}")
    else:
        res.notes.append(f"ThiopheneIV-core: {core.status.value}")

    v_l = _lbr(x, c)
    res.path.append("fallback_lbr")
    if math.isfinite(v_l):
        rho, basis, kappa = residual(x, c, v_l)
        candidates.append(("lbr", v_l, rho, basis, kappa))
    b = _brent(x, c)
    res.path.append("fallback_brent")
    if b.converged:
        rho, basis, kappa = residual(x, c, b.v)
        candidates.append(("brent", b.v, rho, basis, kappa))
    candidates = [cd for cd in candidates if math.isfinite(cd[1]) and math.isfinite(cd[2])]
    if not candidates:
        return res
    name, v, rho, basis, kappa = min(candidates, key=lambda cd: cd[2])
    res.v, res.residual, res.residual_basis, res.kappa = v, rho, basis, kappa
    res.est_rel_iv_error = kappa * rho
    if rho <= res_tol(c):
        res.status = {"primary": EngineStatus.OK, "lbr": EngineStatus.OK_FALLBACK_LBR,
                      "brent": EngineStatus.OK_FALLBACK_BRENT}[name]
    else:
        res.status = EngineStatus.ACCURACY_WARNING
        res.notes.append(f"migliore candidato '{name}' con residuo {rho:.3g}")
    return res
