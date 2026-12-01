"""Baseline per T1: Newton sul log-prezzo (CHS2024 Prop. 6) e Brent con bracket certificato.

Problema risolto (IDENTICO a ThiopheneIV-core, t1_core): dati x = ln(F*/K*) <= 0 e c = C_OTM/F* in (0, 1)
(normalizzazione LF2026 §2.1 = prezzo standardizzato di CHS2024 §2.1, P3 I15), trovare v = sigma sqrt(T) > 0 con
    c(x, v) = Phi(x/v + v/2) - e^{-x} Phi(x/v - v/2)        (LF2026 eq. (3); CHS2024 §2.1)
Le quotazioni si normalizzano con t1_core.normalization_pricing.normalize (stessa funzione di ThiopheneIV).

Questo modulo NON modifica t1_core: ne importa in sola lettura il seed L3 e le formule di log-prezzo validate.

---------------------------------------------------------------------------------------------------------------
1. newton_log_price — CHS2024 arXiv v2, §3.2, Proposition 6 (p. 9, LaTeX righe 383–398); scheda P3 S51.
   Obiettivo:   g(y) = log c(y) - log c                                    (CHS eq. (root_log))
   Passo:       y_{n+1} = G(y_n),  G(y) = y + [d1(y)^2/2 - log R(y) + log(c sqrt(2 pi))] R(y)
                R(y) = c(y)/vega(y) = R_M(-d1) - R_M(-d2) = sqrt(pi/2) [erfcx(-d1/sqrt2) - erfcx(-d2/sqrt2)]
                (CHS Lemma 2 e §3.3, p. 10: R tramite erfcx di SciPy, come fanno gli autori)
   Garanzia (aritmetica esatta): da un lower bound y_0 <= sigma le iterate crescono e convergono (Prop. 6).
   Inizializzazione: seed L3 (CHS Cor. 5.2, la scelta degli autori in §3.3), calcolato con
                t1_core.seed.initial_seed (stessa formula; DV2–DV5; riparazione App. B.2 se L3 non valido —
                un seed riparato NON è un lower bound: lo si segnala).
   Obiettivo usato per TUTTI i c (come CHS: "we use it for all price ranges uniformly"): per c -> 1 il
                log-prezzo è piatto e il problema mal condizionato (lo si misura, non lo si corregge).
   Arresto (CHS non ne dà uno; SCELTA NOSTRA, B-N1):
                (a) |y_{n+1} - y_n| <= STEP_RTOL * y_{n+1}, STEP_RTOL = 4 eps -> CONVERGED;
                (b) passo <= 0 dopo il primo: in aritmetica esatta il passo è > 0 da sotto la radice, quindi un
                    passo non positivo indica il livello di rumore -> CONVERGED_NOISE, si tiene y_n (non si scende);
                (c) MAX_ITER = 100 passi -> MAX_ITER (si restituisce l'ultima iterata, stato non convergente).
   Fallimenti (B-N2): R(y) non positivo o non finito (cancellazione N+ - N-, P2 A10) -> PRICE_UNAVAILABLE;
                passo non finito o y_{n+1} <= 0 -> NONFINITE_STEP. In entrambi i casi si restituisce l'ultima
                iterata valida con lo stato; nessun metodo alternativo.

2. brent — R. P. Brent, "Algorithms for Minimization without Derivatives" (1973), via scipy.optimize.brentq
   (implementazione di riferimento; NON riletta da noi riga per riga: scelta dichiarata B-B1).
   Obiettivo (SCELTA NOSTRA B-B2, per risolvere lo stesso problema con lo stesso condizionamento di
   ThiopheneIV): f(v) = ln c(v) - ln c se c <= 1/2; f(v) = ln(1 - c) - ln(1 - c(v)) se c > 1/2
                (t1_core.normalization_pricing.log_c / log_one_minus_c: LF2026 eq. (5)–(8), erfcx DV8).
                Entrambe crescenti in v.
   Bracket (B-B3): a = seed L3 (lower bound, CHS Cor. 5.2); b = U1(c) = -2 Phi^{-1}((1-c)/(1+e^k))
                (upper bound, CHS Prop. 1 da Tehranchi 2016, P3 S45), con (1-c)/(1+e^k) = (1-c) u/(1+u),
                u = e^{-k}, per evitare l'overflow. I limiti valgono in aritmetica esatta: in double si
                CONTROLLA il segno f(a) < 0 < f(b); se manca si allarga (a /= 2, b *= 2, al massimo 64 volte).
                f(a) = 0 o f(b) = 0 -> radice trovata nel bracket.
   Arresto (B-B4): brentq con rtol = 4 eps (il minimo ammesso da SciPy), xtol = 1e-300, maxiter = 200.
   Fallimenti (B-B5): f non calcolabile (ok=False) agli estremi -> PRICE_UNAVAILABLE; segni non opposti
                dopo l'allargamento -> BRACKET_FAILED; brentq non convergente -> MAX_ITER;
                f non calcolabile durante la ricerca -> PRICE_UNAVAILABLE.

Nessun polish, nessun benchmark di velocità, nessun giudizio di accuratezza (Q4 aperto).
"""
from dataclasses import dataclass
from enum import Enum
import math

from scipy.optimize import brentq
from scipy.special import erfcx, ndtri

from t1_core.normalization_pricing import (
    MICRO_ABS_X_MAX, MICRO_C_MAX, MICRO_C_TOL, log_c, log_one_minus_c,
)
from t1_core.seed import P_MIN, initial_seed

EPS = 2.0 ** -52
SQRT2 = math.sqrt(2.0)
SQRT_HALF_PI = math.sqrt(math.pi / 2.0)
LOG_SQRT_2PI = 0.5 * math.log(2.0 * math.pi)

STEP_RTOL = 4.0 * EPS        # B-N1 (a)
NEWTON_MAX_ITER = 100        # B-N1 (c)
BRENT_RTOL = 4.0 * EPS       # B-B4
BRENT_XTOL = 1e-300
BRENT_MAX_ITER = 200
BRACKET_MAX_WIDEN = 64       # B-B3


class BaselineStatus(str, Enum):
    CONVERGED = "CONVERGED"
    CONVERGED_NOISE = "CONVERGED_NOISE"        # Newton: passo non positivo al livello di rumore (B-N1 b)
    MAX_ITER = "MAX_ITER"
    PRICE_UNAVAILABLE = "PRICE_UNAVAILABLE"
    NONFINITE_STEP = "NONFINITE_STEP"
    BRACKET_FAILED = "BRACKET_FAILED"


@dataclass(frozen=True)
class BaselineResult:
    v: float
    status: BaselineStatus
    method: str
    n_iter: int                # passi di Newton, oppure valutazioni di f riportate da brentq
    seed_v: float              # Newton: seed; Brent: estremo inferiore iniziale
    seed_repaired: bool
    in_dv1_domain: bool        # l'input cade nel dominio escluso da ThiopheneIV-core (solo informazione)
    iterates: tuple = ()       # Newton: y_0, y_1, ...
    bracket: tuple = ()        # Brent: (a, b) usato
    n_widen: int = 0           # Brent: allargamenti del bracket

    @property
    def converged(self):
        return self.status in (BaselineStatus.CONVERGED, BaselineStatus.CONVERGED_NOISE)


def _check_xc(x, c):
    for name, val in (("x", x), ("c", c)):
        if not isinstance(val, (int, float)) or isinstance(val, bool) or not math.isfinite(val):
            raise ValueError(f"{name} deve essere un numero finito, ricevuto {val!r}")
    if x > 0.0:
        raise ValueError(f"serve x <= 0, ricevuto {x!r}")
    if not 0.0 < c < 1.0:
        raise ValueError(f"serve 0 < c < 1, ricevuto {c!r}")
    return float(x), float(c)


def _in_dv1(x, c):
    return c <= MICRO_C_MAX * (1.0 + MICRO_C_TOL) and abs(x) <= MICRO_ABS_X_MAX


# ============================================================== 1. Newton sul log-prezzo (CHS Prop. 6)
def price_to_vega(x, y):
    """R(y) = c(y)/vega(y) = sqrt(pi/2) [erfcx(-d1/sqrt2) - erfcx(-d2/sqrt2)] (CHS Lemma 2, §3.3)."""
    d1 = x / y + 0.5 * y
    d2 = d1 - y
    return SQRT_HALF_PI * (float(erfcx(-d1 / SQRT2)) - float(erfcx(-d2 / SQRT2))), d1


def chs_G(x, c_log_target, y):
    """Mappa G di CHS Prop. 6: G(y) = y + [d1^2/2 - log R(y) + log(c sqrt(2 pi))] R(y).

    c_log_target = log c. Restituisce (G(y), R(y)); G = nan se R non è positivo e finito.
    """
    R, d1 = price_to_vega(x, y)
    if not (R > 0.0 and math.isfinite(R)):
        return math.nan, R
    return y + (0.5 * d1 * d1 - math.log(R) + c_log_target + LOG_SQRT_2PI) * R, R


def newton_log_price(x, c, max_iter=NEWTON_MAX_ITER):
    """Newton sul log-prezzo da L3 (CHS2024 Prop. 6, Cor. 5.2). Vedi il docstring del modulo (B-N1, B-N2)."""
    x, c = _check_xc(x, c)
    seed = initial_seed(x, c)
    y = seed.v0
    lc = math.log(c)
    its = [y]
    for n in range(1, max_iter + 1):
        y_new, R = chs_G(x, lc, y)
        if not (R > 0.0 and math.isfinite(R)):
            return BaselineResult(y, BaselineStatus.PRICE_UNAVAILABLE, "newton_log_price", n - 1, seed.v0,
                                  seed.repaired, _in_dv1(x, c), tuple(its))
        if not math.isfinite(y_new) or y_new <= 0.0:
            return BaselineResult(y, BaselineStatus.NONFINITE_STEP, "newton_log_price", n - 1, seed.v0,
                                  seed.repaired, _in_dv1(x, c), tuple(its))
        step = y_new - y
        if n > 1 and step <= 0.0:                                         # B-N1 (b)
            return BaselineResult(y, BaselineStatus.CONVERGED_NOISE, "newton_log_price", n - 1, seed.v0,
                                  seed.repaired, _in_dv1(x, c), tuple(its))
        y = y_new
        its.append(y)
        if abs(step) <= STEP_RTOL * y:                                    # B-N1 (a)
            return BaselineResult(y, BaselineStatus.CONVERGED, "newton_log_price", n, seed.v0,
                                  seed.repaired, _in_dv1(x, c), tuple(its))
    return BaselineResult(y, BaselineStatus.MAX_ITER, "newton_log_price", max_iter, seed.v0, seed.repaired,
                          _in_dv1(x, c), tuple(its))


# ============================================================== 2. Brent con bracket certificato
class _Unavailable(Exception):
    pass


def brent_objective(x, c):
    """f(v) crescente in v, sullo stesso ramo di ThiopheneIV (B-B2). Solleva _Unavailable se non calcolabile."""
    if c <= 0.5:
        target = math.log(c)

        def f(v):
            r = log_c(x, v)
            if not r.ok:
                raise _Unavailable
            return r.value - target
    else:
        target = math.log(1.0 - c)

        def f(v):
            r = log_one_minus_c(x, v)
            if not r.ok:
                raise _Unavailable
            return target - r.value
    return f


def upper_bound_U1(x, c):
    """U1(c) = -2 Phi^{-1}((1-c)/(1+e^k)) (CHS Prop. 1, P3 S45), con (1-c) u/(1+u), u = e^{-k}."""
    u = math.exp(x)                      # e^{-k}, k = -x
    q = (1.0 - c) * u / (1.0 + u)
    return -2.0 * float(ndtri(max(q, P_MIN)))


def brent(x, c):
    """Brent (scipy.optimize.brentq) su f di B-B2, bracket [L3, U1] controllato (B-B3)."""
    x, c = _check_xc(x, c)
    seed = initial_seed(x, c)
    a, b = seed.v0, upper_bound_U1(x, c)
    if not (math.isfinite(b) and b > a):
        b = 2.0 * a
    f = brent_objective(x, c)
    dv1 = _in_dv1(x, c)

    def fail(status, n=0, widen=0):
        return BaselineResult(math.nan, status, "brent", n, seed.v0, seed.repaired, dv1, (), (a, b), widen)

    try:
        fa, fb = f(a), f(b)
        widen = 0
        while (fa > 0.0 or fb < 0.0) and widen < BRACKET_MAX_WIDEN:
            if fa > 0.0:
                a, fa = a / 2.0, f(a / 2.0)
            if fb < 0.0:
                b, fb = b * 2.0, f(b * 2.0)
            widen += 1
    except _Unavailable:
        return fail(BaselineStatus.PRICE_UNAVAILABLE)
    if fa == 0.0:
        return BaselineResult(a, BaselineStatus.CONVERGED, "brent", 0, seed.v0, seed.repaired, dv1, (), (a, b), widen)
    if fb == 0.0:
        return BaselineResult(b, BaselineStatus.CONVERGED, "brent", 0, seed.v0, seed.repaired, dv1, (), (a, b), widen)
    if fa > 0.0 or fb < 0.0:
        return fail(BaselineStatus.BRACKET_FAILED, 0, widen)
    try:
        v, info = brentq(f, a, b, xtol=BRENT_XTOL, rtol=BRENT_RTOL, maxiter=BRENT_MAX_ITER,
                         full_output=True, disp=False)
    except _Unavailable:
        return fail(BaselineStatus.PRICE_UNAVAILABLE, 0, widen)
    status = BaselineStatus.CONVERGED if info.converged else BaselineStatus.MAX_ITER
    return BaselineResult(v, status, "brent", info.function_calls, seed.v0, seed.repaired, dv1, (), (a, b), widen)


# ============================================================== 3. livello quotazione (stessa normalizzazione)
METHODS = {"newton_log_price": newton_log_price, "brent": brent}


def implied_vol_baseline(method, option_type, price, forward, strike, maturity, discount=1.0):
    """Quotazione -> (sigma, BaselineResult | None, stato di normalizzazione).

    Usa t1_core.normalization_pricing.normalize, la STESSA di ThiopheneIV-core (t1_core.api), quindi le baseline
    ricevono esattamente gli stessi (x, c). Input non validi -> ValueError (come normalize). Prezzi non
    invertibili -> sigma = nan, risultato None, stato BELOW_INTRINSIC / ABOVE_UPPER_BOUND. Il dominio DV1 NON è
    escluso qui (le baseline non hanno un ramo mancante): lo segnala in_dv1_domain.
    """
    from t1_core.normalization_pricing import Status, normalize
    if option_type not in ("call", "put"):
        raise ValueError(f"option_type deve essere 'call' o 'put', ricevuto {option_type!r}")
    q = normalize(price, forward, strike, maturity, option_type == "call", discount)
    if q.status in (Status.BELOW_INTRINSIC, Status.ABOVE_UPPER_BOUND):
        return math.nan, None, q.status.value
    r = METHODS[method](q.x, q.c)
    sigma = r.v / math.sqrt(q.T) if r.converged else math.nan
    return sigma, r, q.status.value
