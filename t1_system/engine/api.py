"""Interfaccia pubblica del motore T1: quotazione europea -> volatilità implicita di Black, con stato e diagnostica.

    from t1_system.engine.api import implied_volatility, solve_normalized, SOLVERS
    r = implied_volatility("call", price, forward, strike, maturity, discount=1.0, solver="production")

Solver disponibili (stessa normalizzazione, stesso problema; docs/T1_DECISIONS.md):
  production      ibrido di produzione (ThiopheneIV-core + polish di Jäckel + fallback LBR/Brent) [DEFAULT]
  thiophene_core  ThiopheneIV-core di ricerca (t1_core, LF2026 senza polish, deviazioni DV1-DV8) — riproducibile
  thiophene_plus  ThiopheneIV-core + polish di Jäckel per c <= 1/2 (analogo di ThiopheneIV+), senza fallback
  lbr             Let's Be Rational (Jäckel 2013-2014, port Python)
  newton_log      Newton sul log-prezzo da L3 (CHS2024 Prop. 6)
  brent           Brent con bracket [L3, U1] sull'obiettivo a rami di ThiopheneIV
Nessuna eccezione per input dell'utente: gli errori sono nello stato.
"""
from dataclasses import asdict, dataclass, field
import math

import t1_lbr
from t1_baselines.baselines import brent, newton_log_price
from t1_core.iterations import RefineStatus, solve_normalized as _core
from t1_core.normalization_pricing import Status, normalize
from t1_system.engine import production as P

ENGINE_VERSION = "t1_system 1.2.0 (2026-11-22)"


@dataclass
class NormResult:
    v: float
    status: str           # "OK" se il solver ha prodotto un risultato accettato, altrimenti un codice
    path: list = field(default_factory=list)
    residual: float = math.nan
    kappa: float = math.nan
    est_rel_iv_error: float = math.nan
    notes: list = field(default_factory=list)


def _wrap_core(x, c):
    r = _core(x, c)
    if r.status is RefineStatus.OK_MICRO_ATM_BACHELIER:
        return NormResult(r.v, "OK", ["thiophene_core", f"bachelier_micro_{r.micro_path}"])
    return NormResult(r.v if r.status is RefineStatus.OK else math.nan, r.status.value, ["thiophene_core"])


def _wrap_plus(x, c):
    base = _wrap_core(x, c)
    if base.status != "OK":
        return base
    v, done = P._polish(x, c, base.v)
    return NormResult(v, "OK", base.path + (["polish_jaeckel_newton"] if done else []))


def _wrap_production(x, c):
    r = P.solve(x, c)
    ok = r.status.value.startswith("OK")
    return NormResult(r.v if ok or r.status is P.EngineStatus.ACCURACY_WARNING else math.nan, r.status.value,
                      r.path, r.residual, r.kappa, r.est_rel_iv_error, r.notes)


def _wrap_lbr(x, c):
    """LBR da solo (per il confronto): prova fino al limite dei double (beta > DBL_MIN), senza il margine prudenziale
    BETA_MIN che la produzione usa per i fallback."""
    if c * math.exp(0.5 * x) <= 2.2250738585072014e-308:
        return NormResult(math.nan, "FAILED", ["lbr"], notes=["beta in underflow"])
    try:
        v = t1_lbr.implied_v(x, c)
    except Exception as e:                       # errori della libreria
        return NormResult(math.nan, "FAILED", ["lbr"], notes=[type(e).__name__])
    return NormResult(v, "OK" if (math.isfinite(v) and v > 0) else "FAILED", ["lbr"])


def _wrap_newton(x, c):
    r = newton_log_price(x, c)
    return NormResult(r.v if r.converged else math.nan, "OK" if r.converged else r.status.value, ["newton_log"])


def _wrap_brent(x, c):
    r = brent(x, c)
    return NormResult(r.v if r.converged else math.nan, "OK" if r.converged else r.status.value, ["brent"])


SOLVERS = {"production": _wrap_production, "thiophene_core": _wrap_core, "thiophene_plus": _wrap_plus,
           "lbr": _wrap_lbr, "newton_log": _wrap_newton, "brent": _wrap_brent}


def solve_normalized(x, c, solver="production"):
    return SOLVERS[solver](x, c)


@dataclass
class IVResult:
    sigma: float
    v: float
    status: str                  # vedi STATUS_DOC
    solver: str
    path: list
    x: float = math.nan
    c: float = math.nan
    was_itm: bool = False
    itm_amplification: float = math.nan
    residual: float = math.nan
    kappa: float = math.nan
    est_rel_iv_error: float = math.nan
    flags: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    engine_version: str = ENGINE_VERSION

    def to_dict(self):
        return asdict(self)


STATUS_DOC = {
    "OK": "risultato accettato dal solver scelto",
    "OK_FALLBACK_LBR": "produzione: risultato da Let's Be Rational dopo un fallimento o un residuo alto del percorso primario",
    "OK_FALLBACK_BRENT": "produzione: risultato da Brent",
    "OK_MICRO_ATM_BACHELIER": "produzione: dominio microscopico ATM risolto con il ramo di Bachelier di LF2026 App. B.1",
    "OK_MICRO_ATM_LBR": "produzione: dominio microscopico ATM risolto con LBR (riserva del ramo di Bachelier)",
    "ACCURACY_WARNING": "produzione: migliore stima, residuo di prezzo oltre tolleranza (sigma valorizzata, da usare con cautela)",
    "INVALID_INPUT": "input malformato",
    "BELOW_INTRINSIC": "prezzo <= valore intrinseco (dopo sconto): non invertibile",
    "ABOVE_UPPER_BOUND": "prezzo OTM normalizzato >= 1: non invertibile",
    "FAILED": "nessun risultato",
}


def implied_volatility(option_type, price, forward, strike, maturity, discount=1.0, solver="production"):
    if solver not in SOLVERS:
        return IVResult(math.nan, math.nan, "INVALID_INPUT", solver, [], notes=[f"solver sconosciuto: {solver!r}"])
    if not isinstance(option_type, str) or option_type.strip().lower() not in ("call", "put", "c", "p"):
        return IVResult(math.nan, math.nan, "INVALID_INPUT", solver, [], notes=[f"option_type non valido: {option_type!r}"])
    is_call = option_type.strip().lower() in ("call", "c")
    try:
        q = normalize(price, forward, strike, maturity, is_call, discount)
    except ValueError as e:
        return IVResult(math.nan, math.nan, "INVALID_INPUT", solver, [], notes=[str(e)])
    base = dict(x=q.x, c=q.c, was_itm=q.was_itm, itm_amplification=q.itm_amplification)
    flags = []
    if q.was_itm:
        flags.append("ITM_QUOTE")
        if q.itm_amplification > 1e4:
            flags.append("ITM_TIME_VALUE_SMALL")     # errore relativo amplificato > 1e4: preferire la quotazione OTM
    if q.status in (Status.BELOW_INTRINSIC, Status.ABOVE_UPPER_BOUND):
        return IVResult(math.nan, math.nan, q.status.value, solver, [], flags=flags, **base)
    r = solve_normalized(q.x, q.c, solver)
    sigma = r.v / math.sqrt(q.T) if math.isfinite(r.v) else math.nan
    if r.status == "ACCURACY_WARNING":
        flags.append("ACCURACY_WARNING")
    # est_rel_iv_error riguarda il solver sugli (x, c) normalizzati; l'amplificazione ITM è riportata a parte
    return IVResult(sigma, r.v, r.status, solver, r.path, residual=r.residual, kappa=r.kappa,
                    est_rel_iv_error=r.est_rel_iv_error, flags=flags, notes=r.notes, **base)
