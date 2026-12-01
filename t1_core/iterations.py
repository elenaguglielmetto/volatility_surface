"""ThiopheneIV-core — tre passi di raffinamento e protezioni DV6 (passo 5).

Fonte: F. Le Floc'h, "Faster Monotone Implied Volatility Solver", arXiv:2605.22427 v3 (LF2026).
  - §3.3, eq. (15) (p. 6): Euler–Chebyshev su g = ln c(v) - ln c_target, se c <= 1/2      (P4 S53, S54)
  - §3.3, eq. (16) (p. 7): Halley su l_q = ln(1-c(v)) - ln(1-c_target), se c > 1/2        (P4 S56)
  - §3.3 (p. 7): tre passi fissi a precisione piena                                         (P4 S55, C19)
  - §3.5, Figura 3 (p. 7): mappa dei rami                                                   (P4 S57)
  - App. F, Theorem A1; App. G, Theorem A2: monotonia senza overshoot in aritmetica REALE   (P4 S58, S63)
Formule di prezzo e derivate: t1_core.normalization_pricing (eq. (5)–(13), P2 S16–S29). Seed: t1_core.seed.

STRUTTURA (richiesta: formule del paper separate dalle protezioni)
  1. euler_chebyshev_step / halley_step: SOLO le formule (15) e (16), senza alcuna decisione. Restituiscono il
     candidato v_{n+1} e i valori intermedi (eta, lambda), anche se non finiti.
  2. refine: esegue esattamente 3 passi (DV assente: è il paper) e applica le protezioni DV6, che NON cambiano
     le formule: decidono soltanto se accettare il candidato.

PROTEZIONI DV6 (P4 C20, A32: il paper le cita in §6 senza descriverle; regola nostra, DRAFT)
  Prima di accettare il passo n -> n+1 si controlla, nell'ordine:
    G1  PRICE_UNAVAILABLE: il log-prezzo o le derivate in v_n non sono calcolabili in double
        (normalization_pricing restituisce ok=False: N+ - N- <= 0 o non finito sul ramo ln c;
         M+ + M- <= 0 o non finito sul ramo ln(1-c)).
    G2  NONFINITE_STEP: eta, lambda o il candidato v_{n+1} non sono finiti.
    G3  NONPOSITIVE_STEP: il candidato v_{n+1} <= 0.
  Se una protezione scatta: ci si ferma, si restituisce l'ultima iterata accettata v_n, lo stato dice quale
  protezione e a quale passo. Nessun passo alternativo, nessuno smorzamento, nessuna riparazione.
  NON sono protezioni (sono solo diagnostica, registrata e non corretta):
    - un passo che fa scendere v (non monotonia in floating point, P4 I24 punto 2);
    - un'iterata sopra v_* (non si conosce v_* durante il calcolo);
    - un passo nullo.
Nessun polish (DV7). Dominio microscopico ATM: ramo di Bachelier di LF2026 App. B.1 (bachelier_micro.py), dal 2026-11-21.
"""
from dataclasses import dataclass, field
from enum import Enum
import math

from t1_core.normalization_pricing import (
    log_c, log_c_derivatives, log_one_minus_c,
    log_one_minus_c_derivatives,
)
from t1_core.bachelier_micro import in_micro_box, solve_micro
from t1_core.seed import Seed, initial_seed

N_STEPS = 3          # LF2026 §3.3: "three full-precision refinement steps" (P4 S55)
UPPER_BRANCH_C = 0.5  # Figura 3: ln c se c <= 1/2, ln(1-c) se c > 1/2 (P4 S57)


class Branch(str, Enum):
    LOG_C = "LOG_C_EULER_CHEBYSHEV"          # eq. (15)
    LOG_ONE_MINUS_C = "LOG_1MC_HALLEY"        # eq. (16)


class RefineStatus(str, Enum):
    OK = "OK"                                  # 3 passi accettati
    GUARD_PRICE_UNAVAILABLE = "GUARD_PRICE_UNAVAILABLE"   # G1
    GUARD_NONFINITE_STEP = "GUARD_NONFINITE_STEP"         # G2
    GUARD_NONPOSITIVE_STEP = "GUARD_NONPOSITIVE_STEP"     # G3
    OK_MICRO_ATM_BACHELIER = "OK_MICRO_ATM_BACHELIER"     # ramo di Bachelier, LF2026 App. B.1 (solo solve_normalized)


@dataclass(frozen=True)
class Step:
    """Un passo delle formule del paper, senza decisioni."""
    ok_price: bool     # log-prezzo e derivate calcolabili in v_n
    objective: float   # g(v_n) oppure l_q(v_n) (con il bersaglio sottratto)
    eta: float         # spostamento di Newton, P4 S53
    lam: float         # lambda = obiettivo * derivata seconda / derivata prima^2, P4 S53
    v_next: float      # candidato v_{n+1} dalla formula (15) o (16)


def euler_chebyshev_step(x, v, ln_c_target):
    """Eq. (15): v_{n+1} = v_n + eta (1 + lambda/2), eta = -g/g', lambda = g g''/g'^2 = -q eta.

    g = ln c(x, v) - ln c_target (App. F eq. (A7)); g' da eq. (9), q = g''/g' da eq. (10).
    """
    lc = log_c(x, v)
    d = log_c_derivatives(x, v)
    if not (lc.ok and d.ok):
        nan = math.nan
        return Step(False, nan, nan, nan, nan)
    g = lc.value - ln_c_target
    eta = -g / d.g1
    lam = -d.q * eta
    return Step(True, g, eta, lam, v + eta * (1.0 + 0.5 * lam))


def halley_step(x, v, ln_q_target):
    """Eq. (16): v_{n+1} = v_n + eta / (1 - lambda/2), eta = -l/l', lambda = l l''/l'^2 = -r eta.

    l = ln(1 - c(x, v)) - ln(1 - c_target); l' da eq. (12), r = l''/l' da eq. (13).
    Stesso passo di T_H in App. G (A28) per l'invarianza al segno dell'obiettivo (P4 I23).
    """
    lq = log_one_minus_c(x, v)
    d = log_one_minus_c_derivatives(x, v)
    if not (lq.ok and d.ok):
        nan = math.nan
        return Step(False, nan, nan, nan, nan)
    ell = lq.value - ln_q_target
    eta = -ell / d.l1
    lam = -d.r * eta
    return Step(True, ell, eta, lam, v + eta / (1.0 - 0.5 * lam))


@dataclass(frozen=True)
class RefineResult:
    v: float                      # ultima iterata accettata
    status: RefineStatus
    branch: Branch
    n_accepted: int               # passi accettati (3 se OK)
    iterates: tuple               # (v0, v1, ..., v_n accettate)
    steps: tuple                  # Step di ogni passo tentato
    guard_step: int = -1          # indice (1-based) del passo rifiutato, -1 se nessuno
    non_monotone_steps: tuple = field(default_factory=tuple)  # indici dei passi accettati con v_{n+1} < v_n


def targets(c):
    """Bersagli: ln c (ramo basso) o ln(1-c) (ramo alto). Per c >= 1/2, 1-c è esatto (Sterbenz)."""
    if c <= UPPER_BRANCH_C:
        return Branch.LOG_C, math.log(c)
    return Branch.LOG_ONE_MINUS_C, math.log(1.0 - c)


def refine(x, c, v0, n_steps=N_STEPS):
    """Tre passi fissi (P4 S55) dal seed v0, con le protezioni DV6 descritte nel docstring del modulo."""
    if not (math.isfinite(v0) and v0 > 0.0):
        raise ValueError(f"seed non valido: {v0!r}")
    branch, target = targets(c)
    step_fn = euler_chebyshev_step if branch is Branch.LOG_C else halley_step
    v = v0
    iterates, steps, non_mono = [v0], [], []
    for n in range(1, n_steps + 1):
        st = step_fn(x, v, target)
        steps.append(st)
        status = None
        if not st.ok_price:                                                     # G1
            status = RefineStatus.GUARD_PRICE_UNAVAILABLE
        elif not all(math.isfinite(z) for z in (st.eta, st.lam, st.v_next)):   # G2
            status = RefineStatus.GUARD_NONFINITE_STEP
        elif st.v_next <= 0.0:                                                  # G3
            status = RefineStatus.GUARD_NONPOSITIVE_STEP
        if status is not None:
            return RefineResult(v, status, branch, n - 1, tuple(iterates), tuple(steps), n, tuple(non_mono))
        if st.v_next < v:
            non_mono.append(n)                                                  # solo diagnostica
        v = st.v_next
        iterates.append(v)
    return RefineResult(v, RefineStatus.OK, branch, n_steps, tuple(iterates), tuple(steps), -1, tuple(non_mono))


@dataclass(frozen=True)
class CoreResult:
    v: float
    status: RefineStatus
    seed: Seed | None
    refine: RefineResult | None
    micro_path: str = ""      # "deep_tail" / "rational_seed" / "zero_vol_limit" nel dominio microscopico


def solve_normalized(x, c):
    """Nucleo ThiopheneIV-core su input normalizzati (x <= 0, 0 < c < 1): seed (passo 4) + 3 passi + DV6.

    Nel dominio microscopico (c <= 1e-6, |x| <= 1e-8) usa il ramo di Bachelier di LF2026 App. B.1
    (bachelier_micro.solve_micro). Non è la funzione pubblica (passo 6: quotazione -> sigma).
    """
    if in_micro_box(x, c):
        v, path = solve_micro(x, c)
        return CoreResult(v, RefineStatus.OK_MICRO_ATM_BACHELIER, None, None, path)
    s = initial_seed(x, c)          # valida x <= 0 e 0 < c < 1
    r = refine(x, c, s.v0)
    return CoreResult(r.v, r.status, s, r)
