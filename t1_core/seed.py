"""ThiopheneIV-core — seed iniziale: L3 di Choi–Huh–Su e riparazione (passo 4).

Fonti:
  - F. Le Floc'h, "Faster Monotone Implied Volatility Solver", arXiv:2605.22427 v3 (LF2026):
    §3.2 eq. (14) (p. 6); App. E eq. (A1)–(A6) (p. 20); App. B.2 "Choi seed repair" (p. 16).
  - J. Choi, J. Huh, N. Su, arXiv:2302.08758 v2 (CHS2024): Cor. 5.2 (lower bound L3), p. 7.
Voci delle schede: P3 S31–S41, I17–I22, C13–C18 (method_specs/T1_ThiopheneIV_SPEC_Part3.md).
Deviazioni: method_specs/T1_IMPLEMENTATION_READINESS.md §5.

Scelte dichiarate in questo modulo (tutte DRAFT):
  - DV2: (A2) moltiplicata sopra e sotto per u = 1/E = e^{-k} (identità algebrica):
        p3     = c (1 + c u) / (m + 2 c u),          m = 1 - u = -expm1(-k)
        1 - p3 = (1 - c)(m + c u) / (m + 2 c u)       (P3 I17, moltiplicata per u)
    Tutti i termini sono positivi: niente cancellazione per k piccolo (P3 I22.1) e niente overflow per k
    grande (P3 I22.3). CONSEGUENZA: il caso avverso di App. B.2 (x ≃ -720, c = nextUp(0)), per cui il paper
    dice che "the L3 probability calculation becomes non-finite in double precision", con DV2 dà un seed L3
    finito e NON passa dalla riparazione. La riparazione resta implementata e testata direttamente.
  - DV3: se p3 > 1/2 si usa z3 = -Phi^{-1}(1 - p3), con 1 - p3 dalla formula sopra (P3 I22.2, C15).
  - DV4: clamp dell'argomento di Phi^{-1} a [nextUp(0), nextDown(1)] (P3 S36, A17, C17). Il flag `clamped`
    segnala quando interviene.
  - DV5: L3 per TUTTI gli input non esclusi, compreso c <= 5e-4, |x| < 0.01 (incoerenza A38 non risolta):
    nessun "near-ATM small-price seed branch" nel percorso normale.
  - DV8: Phi^{-1} = scipy.special.ndtri (validata: t1_validation/special_functions/REPORT.md).
  - k = 0 esatto (x == 0.0): (A5) e, per c < 1e-4, la serie (A6). Per 0 < k piccolo si usa (A2) senza soglie,
    come scritto nel paper (P3 A16, C16).
  - Riparazione (App. B.2) usata solo se il seed L3 non è finito o non è positivo. Interpretazioni nostre
    (testo ambiguo, voce A40 in t1_core/README.md):
      * il controllo "finito e positivo" si applica a ogni ramo; se il ramo near-ATM fallisce si passa al
        ramo terminale (il paper non dice cosa succede);
      * il "positive floor 1e-10" si applica solo al ramo terminale: v0 = max(sqrt(2|x|), 1e-10).
  - Il dominio microscopico DV1 NON è controllato qui: lo esclude normalization_pricing.normalize.
  - Nessuna garanzia di lower bound in floating point (P3 I21): il seed calcolato può superare v_* di
    pochi ulp; i seed di riparazione non sono lower bound.
"""
from dataclasses import dataclass
from enum import Enum
import math

from scipy.special import ndtri

TWO_PI = 2.0 * math.pi
SQRT_2PI = math.sqrt(TWO_PI)
LN_2PI = math.log(TWO_PI)

P_MIN = math.nextafter(0.0, 1.0)   # DV4: nextUp(0)
P_MAX = math.nextafter(1.0, 0.0)   # DV4: nextDown(1)

ATM_SERIES_C_MAX = 1e-4            # (A6): "c < 10^{-4}"
REPAIR_NEAR_ATM_C_MAX = 1e-4       # App. B.2: "c < 10^{-4}"
REPAIR_NEAR_ATM_ABS_X_MAX = 0.01   # App. B.2: "|x| < 0.01"
REPAIR_FLOOR = 1e-10               # App. B.2: "positive floor 10^{-10}"


class SeedSource(str, Enum):
    L3 = "L3"                                   # (A2)–(A4), k > 0
    L3_ATM = "L3_ATM"                           # (A5), k = 0
    L3_ATM_SERIES = "L3_ATM_SERIES"             # (A6), k = 0, c < 1e-4
    REPAIR_NEAR_ATM = "REPAIR_NEAR_ATM"         # App. B.2, v0 = sqrt(x^2 + 2 pi c^2)
    REPAIR_ASYMPTOTIC = "REPAIR_ASYMPTOTIC"     # App. B.2, seed asintotico OTM con D
    REPAIR_TERMINAL = "REPAIR_TERMINAL"         # App. B.2, max(sqrt(2|x|), 1e-10)


@dataclass(frozen=True)
class L3Result:
    """Seed L3 calcolato in doppia precisione, con i valori intermedi (per diagnostica)."""
    v: float                # v_L3 (può essere nan/inf/<=0 se il calcolo fallisce)
    valid: bool             # finito e > 0
    branch: SeedSource      # L3, L3_ATM o L3_ATM_SERIES
    p3: float               # nan nel ramo della serie
    q3: float               # 1 - p3 (nan nel ramo della serie)
    z3: float               # Phi^{-1}(p3) (nan nel ramo della serie)
    used_complement: bool   # DV3
    clamped: bool           # DV4 attivo
    denominator_ok: bool    # P3 S36: denominatore finito e > 0


@dataclass(frozen=True)
class Seed:
    """Seed iniziale per le iterazioni (L3, oppure riparazione di App. B.2)."""
    v0: float
    source: SeedSource
    l3: L3Result
    repaired: bool


def _check_xc(x, c):
    for name, val in (("x", x), ("c", c)):
        if not isinstance(val, (int, float)) or isinstance(val, bool) or not math.isfinite(val):
            raise ValueError(f"{name} deve essere un numero finito, ricevuto {val!r}")
    if x > 0.0:
        raise ValueError(f"serve x <= 0 (normalizzazione OTM, P1 S04), ricevuto x={x!r}")
    if not 0.0 < c < 1.0:
        raise ValueError(f"serve 0 < c < 1 (P1 I04), ricevuto c={c!r}")
    return float(x), float(c)


def _clamp(p):
    """DV4: clamp a [nextUp(0), nextDown(1)]. Restituisce (valore, intervenuto?)."""
    if p < P_MIN:
        return P_MIN, True
    if p > P_MAX:
        return P_MAX, True
    return p, False


def l3_seed(x, c):
    """Seed L3 (LF2026 eq. (14), (A1)–(A6); CHS2024 Cor. 5.2), con DV2–DV5 e DV8.

    Non applica la riparazione: vedi initial_seed.
    """
    x, c = _check_xc(x, c)
    k = -x                                                   # (A1)

    if k == 0.0:                                             # limite ATM, (A5)–(A6)
        if c < ATM_SERIES_C_MAX:                             # (A6)
            v = SQRT_2PI * c * (1.0 + math.pi * c * c / 12.0)
            nan = float("nan")
            return L3Result(v, math.isfinite(v) and v > 0.0, SeedSource.L3_ATM_SERIES,
                            nan, nan, nan, False, False, True)
        p3 = (1.0 + c) / 2.0                                 # (A5): p3 = (1+c)/2 > 1/2
        q3 = (1.0 - c) / 2.0                                 # DV3: complemento esatto a meno di 1-c
        q, clamped = _clamp(q3)
        z3 = -float(ndtri(q))
        v = 2.0 * z3                                         # (A5) = (A4) con k=0, z3 >= 0
        return L3Result(v, math.isfinite(v) and v > 0.0, SeedSource.L3_ATM, p3, q3, z3, True, clamped, True)

    # DV2: (A2) moltiplicata per u = e^{-k}
    u = math.exp(-k)
    m = -math.expm1(-k)                                      # 1 - e^{-k}, senza cancellazione
    den = m + 2.0 * c * u                                    # = (2c + E - 1) / E
    den_ok = math.isfinite(den) and den > 0.0                # P3 S36: rifiuto dei denominatori non validi
    if not den_ok:
        nan = float("nan")
        return L3Result(nan, False, SeedSource.L3, nan, nan, nan, False, False, False)
    p3 = c * (1.0 + c * u) / den
    q3 = (1.0 - c) * (m + c * u) / den                       # P3 I17

    if p3 > 0.5:                                             # DV3
        q, clamped = _clamp(q3)
        z3 = -float(ndtri(q))
        used_complement = True
    else:
        p, clamped = _clamp(p3)
        z3 = float(ndtri(p))
        used_complement = False

    s = math.sqrt(z3 * z3 + 2.0 * k)
    if z3 >= 0.0:                                            # (A4), primo ramo
        v = z3 + s
    else:                                                    # (A4), forma razionalizzata
        v = 2.0 * k / (s - z3)
    return L3Result(v, math.isfinite(v) and v > 0.0, SeedSource.L3, p3, q3, z3, used_complement, clamped, True)


def repair_seed(x, c):
    """Riparazione del seed, LF2026 App. B.2 (p. 16). Fuori dalle garanzie di convergenza (P3 S40, I21).

    Restituisce (v0, sorgente). Interpretazioni dichiarate nel docstring del modulo (A40).
    """
    x, c = _check_xc(x, c)
    if c < REPAIR_NEAR_ATM_C_MAX and abs(x) < REPAIR_NEAR_ATM_ABS_X_MAX:
        v0 = math.sqrt(x * x + TWO_PI * c * c)
        if math.isfinite(v0) and v0 > 0.0:
            return v0, SeedSource.REPAIR_NEAR_ATM
    else:
        D2 = max(-2.0 * math.log(c) - LN_2PI, 0.0)
        D = math.sqrt(D2)
        disc = D * D - 2.0 * x                               # discriminante D^2 - 2x
        if math.isfinite(disc) and disc > 0.0:
            denom = D + math.sqrt(disc)
            if math.isfinite(denom) and denom > 0.0:
                v0 = -2.0 * x / denom
                if math.isfinite(v0) and v0 > 0.0:
                    return v0, SeedSource.REPAIR_ASYMPTOTIC
    return max(math.sqrt(2.0 * abs(x)), REPAIR_FLOOR), SeedSource.REPAIR_TERMINAL


def initial_seed(x, c):
    """Seed di ThiopheneIV-core: L3 (Figura 3, DV5); riparazione App. B.2 solo se L3 non è finito o non è > 0."""
    l3 = l3_seed(x, c)
    if l3.valid:
        return Seed(l3.v, l3.branch, l3, False)
    v0, src = repair_seed(x, c)
    return Seed(v0, src, l3, True)
