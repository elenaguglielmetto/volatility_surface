"""ThiopheneIV-core — interfaccia pubblica: quotazione -> volatilità implicita (passo 6).

    implied_volatility(option_type, price, forward, strike, maturity, discount=1.0) -> IVResult

Catena (nessun altro metodo, nessuna sostituzione silenziosa):
    normalize (P1 S01–S06, C01, C08)      -> x, c, stato economico
    dominio microscopico ATM               -> ramo di Bachelier (LF2026 App. B.1; LF2016 LFK-4; DV9)
    seed L3 + riparazione B.2 (P3 S32–S40; DV2–DV5, DV8)
    ESATTAMENTE 3 passi (15)/(16) (P4 S53–S57) + protezioni DV6 (G1–G3)
    sigma = v / sqrt(T) (P1 S06)
Senza polish (DV7). Problemi aperti noti e NON corretti: A41 (errore di metodo dopo 3 passi, fino a ~1e-14
relativo; t1_core/A41_INVESTIGATION.md) e il limite near-ATM con v <= 1e-3 (DV8). Q4 (criteri di accuratezza)
non è deciso: lo stato OK significa "calcolato secondo il metodo documentato", NON "accurato quanto richiesto".

Categorie di esito (mutuamente esclusive):
    OK              sigma calcolata con 3 passi accettati
    INVALID_INPUT   input malformato (non finito, F/K/T/D <= 0, prezzo < 0, tipo non riconosciuto)
    NOT_INVERTIBLE  prezzo fuori dai limiti di non arbitraggio: c <= 0 (BELOW_INTRINSIC) o c >= 1 (ABOVE_UPPER_BOUND)
    OUT_OF_SCOPE    non più usato dal 2026-11-21 (il dominio microscopico ATM è risolto dal ramo di Bachelier)
    SAFEGUARD       una protezione DV6 ha fermato i passi: sigma = nan; l'ultima iterata accettata è nella diagnostica
Le funzioni non sollevano eccezioni per input dell'utente: gli errori sono nello stato (con un messaggio).
"""
from dataclasses import dataclass
from enum import Enum
import math

from t1_core.iterations import Branch, RefineStatus, solve_normalized
from t1_core.normalization_pricing import Status, normalize

DEVIATIONS = ("DV2", "DV3", "DV4", "DV5", "DV6", "DV7", "DV8", "DV9")   # T1_IMPLEMENTATION_READINESS.md §5; DV1 chiusa il 2026-11-21
OPEN_ISSUES = ("A41", "Q4")


class Outcome(str, Enum):
    OK = "OK"
    INVALID_INPUT = "INVALID_INPUT"
    NOT_INVERTIBLE = "NOT_INVERTIBLE"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"
    SAFEGUARD = "SAFEGUARD"


@dataclass(frozen=True)
class IVDiagnostics:
    x: float = math.nan                    # ln(F*/K*) <= 0
    c: float = math.nan                    # C_OTM / F*
    was_itm: bool = False
    itm_amplification: float = math.nan   # P1 I07: amplificazione dell'errore relativo per quotazioni ITM
    branch: str = ""                       # LOG_C_EULER_CHEBYSHEV o LOG_1MC_HALLEY
    seed_source: str = ""                  # L3, L3_ATM, L3_ATM_SERIES, REPAIR_*
    seed_repaired: bool = False
    seed_v: float = math.nan
    n_accepted_steps: int = 0
    iterates: tuple = ()                   # v0, v1, v2, v3 (iterate accettate)
    non_monotone_steps: tuple = ()         # solo diagnostica (P4 I24)
    guard: str = ""                        # G1/G2/G3 se una protezione è scattata
    guard_step: int = -1
    v_last_accepted: float = math.nan      # utile solo se SAFEGUARD


@dataclass(frozen=True)
class IVResult:
    sigma: float                           # volatilità implicita annualizzata; nan se outcome != OK
    v: float                               # volatilità totale sigma * sqrt(T); nan se outcome != OK
    outcome: Outcome
    status: str                            # codice dettagliato (Status / RefineStatus / INVALID_INPUT)
    message: str
    diagnostics: IVDiagnostics
    trace: tuple                           # voci delle schede e deviazioni effettivamente attraversate
    deviations: tuple = DEVIATIONS
    open_issues: tuple = OPEN_ISSUES


_GUARD_ID = {
    RefineStatus.GUARD_PRICE_UNAVAILABLE: "G1",
    RefineStatus.GUARD_NONFINITE_STEP: "G2",
    RefineStatus.GUARD_NONPOSITIVE_STEP: "G3",
}

_OPTION_TYPES = {"call": True, "c": True, "put": False, "p": False}


def _fail(outcome, status, message, diag=IVDiagnostics(), trace=()):
    return IVResult(math.nan, math.nan, outcome, status, message, diag, tuple(trace))


def implied_volatility(option_type, price, forward, strike, maturity, discount=1.0):
    """Volatilità implicita di Black di una quotazione europea, con ThiopheneIV-core (LF2026, senza polish).

    option_type: "call" o "put" (anche "c"/"p", senza distinzione maiuscole/minuscole)
    price:       prezzo di mercato SCONTATO; forward: F; strike: K; maturity: T in anni; discount: D in (0, inf).
    """
    if not isinstance(option_type, str) or option_type.strip().lower() not in _OPTION_TYPES:
        return _fail(Outcome.INVALID_INPUT, "INVALID_INPUT", f"option_type non riconosciuto: {option_type!r}")
    is_call = _OPTION_TYPES[option_type.strip().lower()]
    trace = ["P1 S01–S06 normalizzazione OTM", "P1 C01 sconto"]
    try:
        q = normalize(price, forward, strike, maturity, is_call, discount)
    except ValueError as e:
        return _fail(Outcome.INVALID_INPUT, "INVALID_INPUT", str(e), trace=trace)

    diag = dict(x=q.x, c=q.c, was_itm=q.was_itm, itm_amplification=q.itm_amplification)
    if q.status in (Status.BELOW_INTRINSIC, Status.ABOVE_UPPER_BOUND):
        trace.append("P1 I04, C04 limiti di non arbitraggio")
        return _fail(Outcome.NOT_INVERTIBLE, q.status.value,
                     "prezzo non invertibile: c <= 0" if q.status is Status.BELOW_INTRINSIC
                     else "prezzo non invertibile: c >= 1", IVDiagnostics(**diag), trace)
    core = solve_normalized(q.x, q.c)
    if core.status is RefineStatus.OK_MICRO_ATM_BACHELIER:
        trace.append(f"LF2026 App. B.1 ramo microscopico di Bachelier ({core.micro_path}); seed LF2016 LFK-4; DV9")
        diag.update(branch=f"BACHELIER_MICRO_{core.micro_path.upper()}")
        return IVResult(core.v / math.sqrt(q.T), core.v, Outcome.OK, core.status.value,
                        "dominio microscopico ATM: ramo di Bachelier di LF2026 App. B.1 (Q4 aperta)",
                        IVDiagnostics(**diag), tuple(trace))
    s, r = core.seed, core.refine
    trace.append("P3 S32–S38 seed L3 (DV2–DV5, DV8)" if not s.repaired else "P3 S40 riparazione del seed (App. B.2)")
    trace.append("P4 S54 eq. (15) Euler–Chebyshev su ln c" if r.branch is Branch.LOG_C
                 else "P4 S56 eq. (16) Halley su ln(1-c)")
    trace.append("P4 S55 tre passi fissi; DV6 protezioni G1–G3; DV7 senza polish")
    diag.update(branch=r.branch.value, seed_source=s.source.value, seed_repaired=s.repaired, seed_v=s.v0,
                n_accepted_steps=r.n_accepted, iterates=r.iterates, non_monotone_steps=r.non_monotone_steps,
                guard_step=r.guard_step, v_last_accepted=r.v)

    if core.status is not RefineStatus.OK:
        diag["guard"] = _GUARD_ID[core.status]
        return _fail(Outcome.SAFEGUARD, core.status.value,
                     f"protezione {_GUARD_ID[core.status]} al passo {r.guard_step}: risultato non calcolato "
                     f"(ultima iterata accettata in diagnostics.v_last_accepted)", IVDiagnostics(**diag), trace)

    v = core.v
    msg = "calcolato con il metodo documentato (Q4 e A41 aperti: nessun giudizio di accuratezza)"
    if q.was_itm:   # solo informazione (P1 I07, C07): nessuna correzione, nessuna soglia
        msg += (f"; quotazione ITM: l'errore relativo di c è amplificato di circa {q.itm_amplification:.3g} "
                f"rispetto alla quotazione OTM equivalente")
    return IVResult(v / math.sqrt(q.T), v, Outcome.OK, core.status.value, msg, IVDiagnostics(**diag), tuple(trace))
