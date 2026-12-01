"""Riferimenti in multiprecisione (mpmath) per il passo 4: Black normalizzato, Phi^{-1}, L3 esatto, v_*.

Indipendenti dal codice testato: non usano erfcx né le formule DV2. Gli input sono i double (x, c)
interpretati come numeri esatti.
"""
import math

import mpmath as mp
from scipy.special import ndtri

DPS = 100


def black_c(x, v):
    """c(x, v) = Phi(x/v + v/2) - e^{-x} Phi(x/v - v/2) (LF2026 eq. (3), normalizzato su F*)."""
    with mp.workdps(DPS):
        x, v = mp.mpf(x), mp.mpf(v)
        return mp.ncdf(x / v + v / 2) - mp.exp(-x) * mp.ncdf(x / v - v / 2)


def ndtri_mp(p):
    """Phi^{-1}(p) per 0 < p <= 1/2 con Newton su ln Phi (partenza da scipy). Precisione ~DPS-10 cifre."""
    with mp.workdps(DPS):
        p = mp.mpf(p)
        if p > mp.mpf("0.5"):
            return -ndtri_mp(1 - p)
        guess = float(ndtri(max(float(p), 5e-324)))
        z = mp.mpf(guess if math.isfinite(guess) else -38.0)
        lp = mp.log(p)
        for _ in range(60):
            Fz = mp.ncdf(z)
            dz = (mp.log(Fz) - lp) * Fz / mp.npdf(z)
            z -= dz
            if abs(dz) < mp.mpf(10) ** (-(DPS - 15)) * (1 + abs(z)):
                break
        return z


def l3_exact(x, c):
    """L3 di CHS2024 (= LF2026 (A2)–(A5)) in multiprecisione, senza serie (A6) e senza clamp.

    Restituisce (v_L3, p_usato, z3, k) dove p_usato è p3 se p3 <= 1/2, altrimenti 1-p3.
    """
    with mp.workdps(DPS):
        x, c = mp.mpf(x), mp.mpf(c)
        k = -x
        E = mp.exp(k)
        den = 2 * c + E - 1
        p3 = c * (c + E) / den
        q3 = (1 - c) * (E - 1 + c) / den
        if p3 > mp.mpf("0.5"):
            p_used, z = q3, -ndtri_mp(q3)
        else:
            p_used, z = p3, ndtri_mp(p3)
        s = mp.sqrt(z * z + 2 * k)
        v = z + s if z >= 0 else 2 * k / (s - z)
        return v, p_used, z, k


def kappa_seed(p_used, z, k):
    """Sensibilità relativa di v_L3 a errori relativi su p_usato e assoluti (in unità |z|) su z3.

    v = d1^{-1}(z): dv/dz = v / sqrt(z^2+2k); dz = (dp/p) * p/phi(z).
    Restituisce (p/phi(z) + |z|) / sqrt(z^2 + 2k).
    """
    with mp.workdps(DPS):
        s = mp.sqrt(z * z + 2 * k)
        return float((p_used / mp.npdf(z) + abs(z)) / s)


def vstar(x, c, v_start=None):
    """Vol implicita esatta v_* per i double (x, c): Newton sul log-prezzo da un lower bound (CHS2024 Prop. 6)."""
    with mp.workdps(DPS):
        xm, cm = mp.mpf(x), mp.mpf(c)
        v = mp.mpf(v_start) if v_start is not None else l3_exact(x, c)[0]
        lc = mp.log(cm)
        for _ in range(500):
            cv = black_c(xm, v)
            dv = (lc - mp.log(cv)) * cv / mp.npdf(xm / v + v / 2)
            v += dv
            if abs(dv) < mp.mpf(10) ** (-(DPS - 20)) * v:
                break
        else:
            raise RuntimeError(f"v_* non convergente per x={x!r}, c={c!r}")
        return v


# Griglia (x, v) -> c = double(black_c). Punti con c non in (0,1) o nel dominio DV1 sono scartati da chi la usa.
GRID_X = [0.0, -1e-7, -1e-5, -1e-3, -0.005, -0.01, -0.05, -0.1, -0.3, -1.0, -3.0, -10.0, -30.0, -100.0, -300.0, -700.0]
GRID_V = [1e-4, 1e-3, 0.01, 0.03, 0.1, 0.3, 1.0, 2.0, 5.0, 10.0, 20.0, 40.0]
EXTRA_XC = [
    (-1e-6, 0.9999),                     # RC03
    (-0.5, 1.0 - 1e-12),                 # P3 I22 punto 2
    (-1e-12, 0.3),                       # k minuscolo, c normale
    (-2e-8, 1e-7),                       # appena fuori DV1 (|x| > 1e-8)
    (0.0, 1.5e-6),                       # ATM appena fuori DV1, serie (A6)
    (0.0, 5e-5), (0.0, 9.99e-5), (0.0, 1e-4), (0.0, 0.3), (0.0, 0.999),
    (-720.0, 1e-300), (-50.0, 1e-30),
]


# ------------------------------------------------------------------ passo 5: mappe (15) e (16) in multiprecisione
def _d1_terms(x, v):
    d1 = x / v + v / 2
    dd1 = mp.mpf(1) / 2 - x / (v * v)          # dd1/dv
    return d1, dd1


def ec_step_mp(x, v, c_target):
    """Eq. (15) in mp. g' = phi(d1)/c, q = g''/g' = -d1 dd1/dv - g' (P2 I12; indipendente da erfcx)."""
    with mp.workdps(DPS):
        x, v, ct = mp.mpf(x), mp.mpf(v), mp.mpf(c_target)
        cv = black_c(x, v)
        d1, dd1 = _d1_terms(x, v)
        g = mp.log(cv) - mp.log(ct)
        g1 = mp.npdf(d1) / cv
        q = -d1 * dd1 - g1
        eta = -g / g1
        return v + eta * (1 - q * eta / 2)


def halley_step_mp(x, v, c_target):
    """Eq. (16) in mp. l' = -phi(d1)/(1-c), r = l''/l' = -d1 dd1/dv - l' (P2 I12)."""
    with mp.workdps(DPS):
        x, v, ct = mp.mpf(x), mp.mpf(v), mp.mpf(c_target)
        qv = 1 - black_c(x, v)
        d1, dd1 = _d1_terms(x, v)
        ell = mp.log(qv) - mp.log(1 - ct)
        l1 = -mp.npdf(d1) / qv
        r = -d1 * dd1 - l1
        eta = -ell / l1
        lam = -r * eta
        return v + eta / (1 - lam / 2)


def iterate_mp(x, c, v0, branch, n=3):
    """n passi della mappa scelta ('ec' o 'halley') in mp, dal seed v0 (mp)."""
    step = ec_step_mp if branch == "ec" else halley_step_mp
    with mp.workdps(DPS):                      # mpf(v0) DENTRO workdps: altrimenti v0 è troncato (bug corretto)
        vs = [mp.mpf(v0)]
        for _ in range(n):
            vs.append(step(x, vs[-1], c))
    return vs


def ln_c_derivatives_mp(x, v):
    """(g', q) di g0 = ln c con mp.diff (controllo indipendente delle identità usate sopra)."""
    with mp.workdps(DPS):
        xm = mp.mpf(x)
        # prezzo alla precisione CORRENTE (mp.diff la alza internamente; black_c la riporterebbe a DPS)
        f = lambda w: mp.log(mp.ncdf(xm / w + w / 2) - mp.exp(-xm) * mp.ncdf(xm / w - w / 2))
        g1 = mp.diff(f, mp.mpf(v), 1)
        g2 = mp.diff(f, mp.mpf(v), 2)
        return g1, g2 / g1


def kappa_iv(x, c, vs):
    """Condizionamento della vol implicita: |d ln v / d ln c| (ramo basso) o |d ln v / d ln(1-c)| (ramo alto)."""
    with mp.workdps(DPS):
        x, vs = mp.mpf(x), mp.mpf(vs)
        phi = mp.npdf(x / vs + vs / 2)
        cv = black_c(x, vs)
        w = cv if c <= 0.5 else 1 - cv
        return float(w / (vs * phi))


def ulp_distance(a, b):
    """|a - b| in ulp di b (b in mp, a double)."""
    with mp.workdps(DPS):
        bf = float(b)
        return float(abs(mp.mpf(a) - b) / mp.mpf(math.ulp(bf)))


# ------------------------------------------------------------------ passo 6: quotazioni (riferimento end-to-end)
def black_quote(is_call, F, K, sigma, T, D=1.0):
    """Prezzo SCONTATO di Black in mp (formula da manuale, indipendente da normalize)."""
    with mp.workdps(DPS):
        F, K, sigma, T, D = (mp.mpf(a) for a in (F, K, sigma, T, D))
        v = sigma * mp.sqrt(T)
        d1 = mp.log(F / K) / v + v / 2
        d2 = d1 - v
        call = F * mp.ncdf(d1) - K * mp.ncdf(d2)
        put = K * mp.ncdf(-d2) - F * mp.ncdf(-d1)
        return D * (call if is_call else put)


def normalize_exact(is_call, price, F, K, D=1.0):
    """Normalizzazione OTM esatta in mp degli stessi double (per separare l'errore di normalizzazione)."""
    with mp.workdps(DPS):
        p, F, K = mp.mpf(price) / mp.mpf(D), mp.mpf(F), mp.mpf(K)
        if is_call:
            otm = p - (F - K) if F > K else p
        else:
            otm = p - (K - F) if F < K else p
        Fs, Ks = min(F, K), max(F, K)
        return mp.log(Fs / Ks), otm / Fs


def vstar_quote(is_call, price, F, K, T, D=1.0):
    """v_* della quotazione (double interpretati come esatti), senza alcun arrotondamento intermedio."""
    x, c = normalize_exact(is_call, price, F, K, D)
    with mp.workdps(DPS):
        k = -x
        E = mp.exp(k)
        den = 2 * c + E - 1
        p3, q3 = c * (c + E) / den, (1 - c) * (E - 1 + c) / den
        z = -ndtri_mp(q3) if p3 > mp.mpf("0.5") else ndtri_mp(p3)
        s = mp.sqrt(z * z + 2 * k)
        v0 = z + s if z >= 0 else 2 * k / (s - z)
        lc = mp.log(c)
        v = v0
        for _ in range(500):
            cv = black_c(x, v)
            dv = (lc - mp.log(cv)) * cv / mp.npdf(x / v + v / 2)
            v += dv
            if abs(dv) < mp.mpf(10) ** -(DPS - 20) * v:
                return v
        raise RuntimeError("v_* della quotazione non convergente")
