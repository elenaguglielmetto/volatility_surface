"""ThiopheneIV-core — ramo microscopico di Bachelier (LF2026 App. B.1, pp. 15–16). Aggiunto il 2026-11-21.

Fino al 2026-11-21 il dominio era escluso (DV1) perché mancava la fonte del seed razionale
(Le Floc'h, "Fast and Accurate Analytic Basis Point Volatility", SSRN 2420757, v3.1, giugno 2016 = LF2016,
in papers/pdf/LF2016_BPVol__SSRN2420757v3.1.pdf). Con LF2016 il ramo è implementato come descritto da LF2026:

Dominio (LF2026 App. B.1): c <= 1e-6 (tolleranza relativa 1e-12, P4 A27), |x| <= 1e-8, x <= 0.
Variabili: beta = c e^{x/2}, m = -x >= 0, a = m / v.
  1. Coda profonda: se m > 0 e ln(m/beta) > 20, si risolve in a l'equazione normale
         ln(beta/m) = -a^2/2 - ln(2 pi)/2 + ln(1/a - sqrt(pi/2) erfcx(a/sqrt 2))
     e la si accetta se m/v = a > 4.
  2. Altrimenti: seed razionale di Bachelier di LF2016 (LFK-4, eq. (26)–(29) del TESTO, beta_e = 300 ln 10)
     seguito da due correzioni di Newton sull'espansione
         beta_Bl(m, v) ~ I0 - I2/8 + I4/128,
         I0 = v phi(a) - m Phi(-a), I2 = (v^3 phi(a) - m^2 I0)/3, I4 = (v^5 phi(a) - m^2 I2)/5,
     con la vega esatta d beta / d v = phi(a) e^{-v^2/8}.
  3. Uscita difensiva: se nessun percorso dà un valore finito positivo, limite di volatilità zero (v = 0).

Scelte dichiarate (deviazioni rispetto alla lettera del paper):
  - DV9 (nuova). La differenza D(a) = 1/a - sqrt(pi/2) erfcx(a/sqrt 2) (= 1/a meno il rapporto di Mills) è calcolata
    SENZA sottrazione per a >= 3: con la frazione continua di Laplace del rapporto di Mills,
    R(a) = 1/(a + t), t = 1/(a + 2/(a + 3/(a + ...))), si ha D(a) = t / (a (a + t)). La forma letterale perde circa
    2 log10(a) cifre per cancellazione: LF2026 dichiara 5.0e-15 di errore relativo sul suo esempio (RC04), sopra la
    soglia C1 (16 eps ~ 3.6e-15). Stessa equazione, valutata in modo più accurato.
  - Il metodo di soluzione in a non è indicato da LF2026 (P4 A26): Newton con la derivata esatta
    h'(a) = -1 / (a^2 D(a)), che è monotona; partenza dall'asintotica a^2 ~ 2 ln(m/beta).
  - La forma delle "due correzioni di Newton" non è scritta nel paper (A30): v <- v - (beta_Bl(v) - beta) / vega.
  - LF2016: fa fede il TESTO (coefficienti di eq. (26)–(29), limiti 0.01 e 0.09, beta_e = 300 ln 10). Il listato Matlab
    della sua App. B usa coefficienti e limiti diversi e NON riproduce l'esempio RC05 di LF2026 (VERIFICATION_LOG §34).
    La funzione eta dell'eq. (11) è usata nella forma positiva eta(z) = -z / ln(1 - z) (come nel listato; il segno
    nel testo estratto non è leggibile), con lo sviluppo di Taylor (22) per z < 1e-2.
"""
import math

from scipy.special import erfcx

from t1_core.normalization_pricing import MICRO_ABS_X_MAX, MICRO_C_MAX, MICRO_C_TOL

SQRT2 = math.sqrt(2.0)
SQRT2PI = math.sqrt(2.0 * math.pi)
SQRT_PI_2 = math.sqrt(0.5 * math.pi)
HALF_LN_2PI = 0.5 * math.log(2.0 * math.pi)

DEEP_TAIL_LOG_RATIO = 20.0     # LF2026 App. B.1: ln(m/beta) > 20
DEEP_TAIL_MIN_A = 4.0          # LF2026 App. B.1: accettato solo se m/v > 4
N_NEWTON = 2                   # LF2026 App. B.1: "two Newton corrections"
CF_THRESHOLD = 3.0             # DV9: frazione continua per a >= 3
CF_TERMS = 120

# LF2016 (SSRN 2420757 v3.1), LFK-4, testo eq. (26)–(29)
_LFK4_A = (0.06155371425063157, 2.723711658728403, 10.83806891491789, 301.0827907126612,
           1082.864564205999, 790.7079667603721, 109.330638190985, 0.1515726686825187)
_LFK4_B = (1.0, 1.436062756519326, 118.6674859663193, 441.1914221318738, 313.4771127147156, 40.90187645954703)
_LFK4_C = (0.6409168551974356, 776.7622553541449, 431496.7672664836, 142810081.2530825, 30593703611.75923,
           4296256150040.825, 377808909050483.9, 1.799539603508817e+16, 2.864267851212242e+17, 1.505975341130321e+16)
_LFK4_D = (1.0, 640.570978803313, 206873.1616020722, 40411807.74439474, 5007804896.265911, 379858284395.2218,
           15253797078346.91, 211469320780659.9)
_LFK4_E = (0.6421698396894946, 639.0799338046976, 278070.4504753253, 64309618.34521588, 8434470508.516712,
           429163238246.6056, 8127970878235.127, 53601225394979.81, 92738918006503.35, 54928597545.97237)
_LFK4_F = (1.0, 428.4860093838116, 86806.89002606465, 8635134.393384729, 368872214.1525768, 6359299149.626331,
           39926015967.88848, 67434966969.06365)
_LFK4_G = (0.9419766804760195, 319.5904313022832, 169280.1584005307, 7680298.116948191, 102052455.1237945,
           497528976.6077898, 930641173.0039455, 619268950.1849232, 109068992.0230439, 672.856898188759)
_LFK4_H = (1.0, 170.3825619167351, 6344.159541465554, 78484.04408022196, 370696.1131305614, 682908.5433659635,
           451067.0450625782, 79179.06152239779)
LFK4_ALPHA = 0.15                       # cutoff ITM/OTM di LFK-4
LFK4_BETA_S = -math.log(LFK4_ALPHA)     # eq. (18): beta_s = -log(alpha)
LFK4_BETA_E = 300.0 * math.log(10.0)    # eq. (18): beta_e = 300 log(10)


def in_micro_box(x, c):
    """Dominio del ramo (LF2026 App. B.1), con la tolleranza relativa 1e-12 di P4 A27."""
    return 0.0 < c <= MICRO_C_MAX * (1.0 + MICRO_C_TOL) and abs(x) <= MICRO_ABS_X_MAX and x <= 0.0


def _poly(coef, u):
    s = 0.0
    for a in reversed(coef):
        s = s * u + a
    return s


def _eta(z):
    """LF2016 eq. (11) e (22): eta(z) = -z / ln(1 - z), con Taylor di ordine 7 per z < 1e-2."""
    if z < 1e-2:
        return 1.0 - z * (0.5 + z * (1.0 / 12 + z * (1.0 / 24 + z * (19.0 / 720 + z * (3.0 / 160
                     + z * (863.0 / 60480 + z * (275.0 / 24192)))))))
    return -z / math.log1p(-z)


def lfk4_normal_vol(m, beta):
    """Volatilità totale di Bachelier (T = 1) di una call con F - K = -m <= 0 e prezzo beta > 0 (LF2016 LFK-4)."""
    if m == 0.0:
        return beta * SQRT2PI                       # ATM esatto: prezzo = v / sqrt(2 pi)
    z = beta / m                                    # -C(x)/x per x = -m
    if z >= LFK4_ALPHA:                             # rappresentazione ITM, eq. (26): prezzo ITM = beta + m
        p_itm = beta + m
        u = _eta(m / p_itm)
        return p_itm * _poly(_LFK4_A, u) / _poly(_LFK4_B, u)
    u = -(math.log(z) + LFK4_BETA_S) / (LFK4_BETA_E - LFK4_BETA_S)
    if u < 0.01:
        num, den = _LFK4_C, _LFK4_D                 # eq. (27)
    elif u < 0.09:
        num, den = _LFK4_E, _LFK4_F                 # eq. (28)
    else:
        num, den = _LFK4_G, _LFK4_H                 # eq. (29)
    h = _poly(num, u) / _poly(den, u)
    return m / math.sqrt(h)


def _phi(a):
    return math.exp(-0.5 * a * a) / SQRT2PI


def mills_gap(a):
    """D(a) = 1/a - R(a), R = Phi(-a)/phi(a) (rapporto di Mills), per a > 0. DV9: senza sottrazione per a >= 3."""
    if a >= CF_THRESHOLD:
        t = 0.0
        for k in range(CF_TERMS, 1, -1):            # t = 1/(a + 2/(a + 3/(a + ...)))
            t = k / (a + t)
        t = 1.0 / (a + t)
        return t / (a * (a + t))
    return 1.0 / a - SQRT_PI_2 * erfcx(a / SQRT2)


def one_minus_a_mills(a):
    """1 - a R(a) (>= 0), per a >= 0: senza cancellazione per a >= 3 (= a D(a))."""
    if a >= CF_THRESHOLD:
        return a * mills_gap(a)
    return 1.0 - a * SQRT_PI_2 * erfcx(a / SQRT2)


def black_expansion(m, v):
    """beta_Bl(m, v) ~ I0 - I2/8 + I4/128 (LF2026 App. B.1) e la vega esatta phi(a) e^{-v^2/8}."""
    a = m / v
    ph = _phi(a)
    i0 = v * ph * one_minus_a_mills(a)              # = v phi(a) - m Phi(-a)
    i2 = (v ** 3 * ph - m * m * i0) / 3.0
    i4 = (v ** 5 * ph - m * m * i2) / 5.0
    return i0 - i2 / 8.0 + i4 / 128.0, ph * math.exp(-v * v / 8.0)


def solve_deep_tail(m, beta, max_iter=60):
    """Coda profonda: soluzione in a di ln(beta/m) = -a^2/2 - ln(2pi)/2 + ln D(a). Restituisce a (nan se fallisce)."""
    target = math.log(beta) - math.log(m)
    a = math.sqrt(max(-2.0 * target, 1.0))
    for _ in range(max_iter):
        d = mills_gap(a)
        if not (d > 0.0) or not math.isfinite(d):
            return math.nan
        h = -0.5 * a * a - HALF_LN_2PI + math.log(d) - target
        step = h * a * a * d                        # Newton: h'(a) = -1 / (a^2 D(a))
        a_new = a + step
        if not (a_new > 0.0) or not math.isfinite(a_new):
            return math.nan
        if abs(a_new - a) <= 1e-17 * a:
            return a_new
        a = a_new
    return a


def solve_micro(x, c):
    """Volatilità totale v nel dominio microscopico. Restituisce (v, percorso)."""
    beta = c * math.exp(0.5 * x)
    m = -x
    if m > 0.0 and math.log(m) - math.log(beta) > DEEP_TAIL_LOG_RATIO:
        a = solve_deep_tail(m, beta)
        if math.isfinite(a) and a > DEEP_TAIL_MIN_A:
            return m / a, "deep_tail"
    v = lfk4_normal_vol(m, beta)
    if math.isfinite(v) and v > 0.0:
        for _ in range(N_NEWTON):
            f, vega = black_expansion(m, v)
            if not (vega > 0.0) or not math.isfinite(f):
                break
            v_new = v - (f - beta) / vega
            if not (v_new > 0.0) or not math.isfinite(v_new):
                break
            v = v_new
        return v, "rational_seed"
    return 0.0, "zero_vol_limit"
