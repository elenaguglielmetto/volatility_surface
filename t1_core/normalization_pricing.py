"""ThiopheneIV-core — normalizzazione e formule di prezzo di Black (passo 3).

Fonte: F. Le Floc'h, "Faster Monotone Implied Volatility Solver", arXiv:2605.22427 v3 (LF2026).
Ogni funzione cita le voci delle schede in method_specs/ (P1 = T1_ThiopheneIV_SPEC.md,
P2 = ..._Part2.md, ...) e le deviazioni DV di method_specs/T1_IMPLEMENTATION_READINESS.md §5.

Scelte dichiarate in questo modulo:
  - DV8: erfcx = scipy.special.erfcx (algoritmo di Johnson). Validata con limitazioni in
    t1_validation/special_functions/REPORT.md: nel ramo ln c vicino all'ATM l'errore è amplificato
    dalla cancellazione N+ - N- (P2 A10).
  - La formula "da manuale" eq. (3) usa scipy.special.ndtr. Serve SOLO come diagnostica (il nucleo usa
    eq. (5) e (7)); ndtr non è stata validata al passo 1: è testata solo nei test di questo modulo.
  - Nessuna formula alternativa: se N+ - N- <= 0 in doppia precisione, ln c NON viene calcolato con un'altra
    formula; la funzione restituisce ok=False e value=nan.
  - Input economicamente non invertibili (c <= 0 o c >= 1) -> codice di stato. Il dominio microscopico ATM è
    segnalato con lo stato MICRO_ATM e risolto dal ramo di Bachelier (bachelier_micro.py; fino al 2026-11-21: DV1).
  - Input malformati (non finiti, F, K, T o D non positivi, prezzo negativo) -> ValueError.
"""
from dataclasses import dataclass
from enum import Enum
import math

from scipy.special import erfcx, ndtr

SQRT2 = math.sqrt(2.0)
SQRT2PI = math.sqrt(2.0 * math.pi)
LN2 = math.log(2.0)

# P4 S67; LF2026 App. B.1, p. 15: dominio del ramo microscopico di Bachelier (bachelier_micro.py; era DV1 fino al 2026-11-21).
MICRO_C_MAX = 1e-6
MICRO_C_TOL = 1e-12        # "one-part-in 10^12 tolerance": interpretata come relativa (P4 A27, C21) — scelta nostra
MICRO_ABS_X_MAX = 1e-8


class Status(str, Enum):
    OK = "OK"
    BELOW_INTRINSIC = "BELOW_INTRINSIC"            # c <= 0 (P1 I04, C04)
    ABOVE_UPPER_BOUND = "ABOVE_UPPER_BOUND"        # c >= 1 (P1 I04, C04)
    MICRO_ATM = "MICRO_ATM"                        # dominio del ramo di Bachelier (LF2026 App. B.1)


@dataclass(frozen=True)
class NormalizedQuote:
    """Risultato della normalizzazione OTM (P1 S04–S06, eq. (1))."""
    status: Status
    x: float                 # ln(F*/K*) <= 0
    c: float                 # C_OTM / F*
    F_star: float            # min(F, K)
    K_star: float            # max(F, K)
    C_otm: float             # prezzo OTM non scontato
    T: float
    was_itm: bool            # la quotazione era ITM e il valore intrinseco è stato sottratto (P1 S09 nota b)
    itm_amplification: float  # prezzo non scontato / C_OTM: amplificazione dell'errore relativo (P1 I07). 1.0 se OTM


def _finite(name, value):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise ValueError(f"{name} deve essere un numero finito, ricevuto {value!r}")
    return float(value)


def normalize(price, F, K, T, is_call, discount=1.0):
    """Normalizzazione OTM di LF2026 §2.1 (P1 S01–S06; C01 per lo sconto; C08 per la put con F = K).

    price: prezzo di mercato SCONTATO dell'opzione europea; discount: fattore di sconto D > 0.
    """
    price, F, K, T, discount = (_finite(n, v) for n, v in
                                (("price", price), ("F", F), ("K", K), ("T", T), ("discount", discount)))
    if not isinstance(is_call, bool):
        raise ValueError("is_call deve essere True o False")
    if F <= 0 or K <= 0:
        raise ValueError("F e K devono essere > 0")
    if T <= 0:
        raise ValueError("T deve essere > 0 (P1 I04)")
    if discount <= 0:
        raise ValueError("discount deve essere > 0")
    if price < 0:
        raise ValueError("price deve essere >= 0")

    p = price / discount                       # C01: prezzo non scontato
    if is_call:
        was_itm = F > K
        otm = p - (F - K) if was_itm else p     # S04 righe 1-2
    else:
        was_itm = F < K
        otm = p - (K - F) if was_itm else p     # S04 righe 3-4; F == K -> P (C08)
    F_star, K_star = min(F, K), max(F, K)
    x = math.log(F_star / K_star)               # eq. (1): x = ln(F*/K*) (forma usata anche in App. A.3)
    c = otm / F_star                            # eq. (1)
    amp = (p / otm) if (was_itm and otm > 0) else 1.0

    if not c > 0.0:
        status = Status.BELOW_INTRINSIC
    elif not c < 1.0:
        status = Status.ABOVE_UPPER_BOUND
    elif c <= MICRO_C_MAX * (1.0 + MICRO_C_TOL) and abs(x) <= MICRO_ABS_X_MAX:
        status = Status.MICRO_ATM
    else:
        status = Status.OK
    return NormalizedQuote(status, x, c, F_star, K_star, otm, T, was_itm, amp)


def _check_xv(x, v):
    x, v = _finite("x", x), _finite("v", v)
    if x > 0:
        raise ValueError("x deve essere <= 0 (P1 S06)")
    if v <= 0:
        raise ValueError("v deve essere > 0")
    return x, v


def beta_from_c(x, c):
    """Prezzo sqrt-forward, eq. (2) (P1 S07): beta = c * e^{x/2}."""
    return c * math.exp(0.5 * x)


def black_normalized_cdf(x, v):
    """Eq. (3) "da manuale" con la CDF (P1 S11). SOLO diagnostica: soffre di cancellazione nelle code (P2 S24)."""
    x, v = _check_xv(x, v)
    h, t = x / v, 0.5 * v
    return float(ndtr(h + t) - math.exp(-x) * ndtr(h - t))


@dataclass(frozen=True)
class ErfcxLog:
    value: float   # ln c oppure ln(1-c)
    plus: float    # N+ oppure M+
    minus: float   # N- oppure M-
    ok: bool       # False se il logaritmo non è calcolabile in doppia precisione (nessuna formula alternativa)


def log_c(x, v):
    """ln c con erfcx, Prop. 1, eq. (5)-(6) (P2 S16). DV8: erfcx di SciPy."""
    x, v = _check_xv(x, v)
    h, t = x / v, 0.5 * v
    n_plus = float(erfcx(-(h + t) / SQRT2))
    n_minus = float(erfcx(-(h - t) / SQRT2))
    diff = n_plus - n_minus
    if not (diff > 0.0 and math.isfinite(diff)):
        return ErfcxLog(math.nan, n_plus, n_minus, False)     # cancellazione completa (P2 A10)
    return ErfcxLog(-0.5 * (h * h + t * t) - LN2 - 0.5 * x + math.log(diff), n_plus, n_minus, True)


def log_one_minus_c(x, v):
    """ln(1-c) con erfcx, Prop. 2, eq. (7)-(8) (P2 S18). DV8: erfcx di SciPy."""
    x, v = _check_xv(x, v)
    h, t = x / v, 0.5 * v
    m_plus = float(erfcx((h + t) / SQRT2))
    m_minus = float(erfcx(-(h - t) / SQRT2))
    s = m_plus + m_minus
    if not (s > 0.0 and math.isfinite(s)):
        return ErfcxLog(math.nan, m_plus, m_minus, False)
    return ErfcxLog(-0.5 * (h + t) ** 2 - LN2 + math.log(s), m_plus, m_minus, True)


@dataclass(frozen=True)
class LogCDerivatives:
    g1: float      # g0'(v), eq. (9)
    q: float       # g0''/g0', eq. (10)
    r3: float      # g0'''/g0', eq. (11)
    ok: bool


def log_c_derivatives(x, v):
    """Derivate di g0 = ln c, Prop. 3, eq. (9)-(11) (P2 S27). Riusa N+ e N- dell'eq. (6)."""
    lc = log_c(x, v)
    if not lc.ok:
        return LogCDerivatives(math.nan, math.nan, math.nan, False)
    h, t = x / v, 0.5 * v
    g1 = (2.0 / SQRT2PI) / (lc.plus - lc.minus)
    q = (h + t) * (h - t) / v - g1
    r3 = (-3.0 * h * h - t * t + (h * h - t * t) ** 2) / (v * v) - 3.0 * g1 * q - g1 * g1
    return LogCDerivatives(g1, q, r3, True)


@dataclass(frozen=True)
class LogQDerivatives:
    l1: float      # l_q'(v), eq. (12)
    r: float       # l_q''/l_q', eq. (13)
    ok: bool


def log_one_minus_c_derivatives(x, v):
    """Derivate di l_q = ln(1-c), eq. (12)-(13) (P2 S29). Riusa M+ e M- dell'eq. (8)."""
    lq = log_one_minus_c(x, v)
    if not lq.ok:
        return LogQDerivatives(math.nan, math.nan, False)
    h, t = x / v, 0.5 * v
    s = lq.plus + lq.minus
    l1 = -2.0 / (SQRT2PI * s)
    r = -(h + t) * (0.5 - x / (v * v)) + 2.0 / (SQRT2PI * s)
    return LogQDerivatives(l1, r, True)
