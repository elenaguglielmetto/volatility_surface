"""T2 — dati sintetici con soluzione nota per la validazione (nessun dato reale).

Superficie generatrice: SSVI di Gatheral–Jacquier [GJ2014, arXiv:1204.0646v4]
  w(k, theta_t) = theta_t / 2 * {1 + rho phi(theta_t) k + sqrt((phi(theta_t) k + rho)^2 + 1 - rho^2)}   eq. (4.1), Def. 4.1 p. 11
  con phi "power-law" phi(theta) = eta * theta^(-gamma), 0 < gamma < 1 (Example 4.2 p. 14), oppure "Heston-like"
  phi(theta) = 1/(lambda theta) * {1 - (1 - e^{-lambda theta}) / (lambda theta)} (Example 4.1 p. 13).
Garanzie usate (verificate dai test sui parametri scelti, sull'intervallo di theta effettivamente usato):
  - niente arbitraggio di calendario se theta_t è crescente e 0 <= d(theta phi)/dtheta <= (1+sqrt(1-rho^2))/rho^2 phi
    (Theorem 4.1 p. 12; per la power-law il rapporto vale 1 - gamma, Example 4.2);
  - niente arbitraggio butterfly se theta phi (1+|rho|) < 4 e theta phi^2 (1+|rho|) <= 4 (Theorem 4.2 p. 14).
Il resto (forward, sconto, strike di mercato, tick, spread, quotazioni mancanti) è una costruzione nostra, pensata per
assomigliare a una catena SPXW ma con verità nota.
"""
import math
from dataclasses import dataclass, field

import numpy as np
from scipy.special import ndtr


@dataclass
class SSVI:
    rho: float = -0.7
    eta: float = 1.0
    gamma: float = 0.5
    phi_kind: str = "power"            # "power" | "heston"
    lam: float = 10.0                  # solo per "heston"
    atm_vol: tuple = (0.17, 0.15, 0.002)   # sigma_ATM(t) = a - b * (1 - exp(-t/0.25)) + c * t (crescita lenta)

    def theta(self, t):
        a, b, c = self.atm_vol
        s = a - (a - b) * (1 - np.exp(-np.asarray(t, float) / 0.25)) + c * np.asarray(t, float)
        return s * s * np.asarray(t, float)

    def phi(self, th):
        th = np.asarray(th, float)
        if self.phi_kind == "power":
            return self.eta * th ** (-self.gamma)
        x = self.lam * th
        return (1.0 - (1.0 - np.exp(-x)) / x) / x

    def w(self, k, t):
        th = self.theta(t)
        ph = self.phi(th)
        k = np.asarray(k, float)
        return 0.5 * th * (1 + self.rho * ph * k + np.sqrt((ph * k + self.rho) ** 2 + 1 - self.rho ** 2))

    def sigma(self, k, t):
        return np.sqrt(self.w(k, t) / np.asarray(t, float))

    def conditions(self, t_grid):
        """Condizioni dei Theorem 4.1/4.2 [GJ2014] valutate sull'intervallo di theta usato (valori numerici)."""
        th = self.theta(np.asarray(t_grid, float))
        ph = self.phi(th)
        h = 1e-7 * th
        dthphi = ((th + h) * self.phi(th + h) - (th - h) * self.phi(th - h)) / (2 * h)
        bound = (1 + math.sqrt(1 - self.rho ** 2)) / self.rho ** 2 if self.rho != 0 else math.inf
        return {"theta_increasing": bool(np.all(np.diff(th) > 0)),
                "calendar_ratio_ok": bool(np.all(dthphi >= 0) and np.all(dthphi <= bound * ph)),
                "butterfly_1": float(np.max(th * ph * (1 + abs(self.rho)))),
                "butterfly_2": float(np.max(th * ph ** 2 * (1 + abs(self.rho)))),
                "butterfly_ok": bool(np.all(th * ph * (1 + abs(self.rho)) < 4) and np.all(th * ph ** 2 * (1 + abs(self.rho)) <= 4))}


def black_call_put(F, K, T, sigma, D):
    """Prezzi scontati call e put di Black (forward F, sconto D). Per i dati sintetici; precisione double."""
    s = sigma * math.sqrt(T)
    k = math.log(K / F)
    d1 = -k / s + 0.5 * s
    c = D * F * (ndtr(d1) - math.exp(k) * ndtr(d1 - s))
    p = D * F * (math.exp(k) * ndtr(-(d1 - s)) - ndtr(-d1))
    return float(c), float(p)


@dataclass
class Market:
    spot: float = 6400.0
    r: float = 0.043                   # tasso continuo (sconto D = e^{-rT})
    q: float = 0.012                   # dividendo continuo (forward F = S e^{(r-q)T})
    strike_step: float = 5.0
    days: tuple = (7, 8, 9, 10, 11, 14, 16, 18, 21, 23, 25, 28, 30, 35, 42, 49, 56, 63, 70, 77, 84, 90)
    put_delta_min: float = 0.01        # copertura in strike: |delta| >= 0.01 su entrambe le ali (verità SSVI)
    tick: float = 0.05
    rel_half_spread: float = 0.005     # semi-spread relativo; minimo 1 tick (ordine di grandezza ATM su SPX: ipotesi)
    drop_share: float = 0.0            # quota di quotazioni rimosse a caso
    mid_noise: float = 0.0             # 0: prezzo vero al centro dello spread; 1: centro spostato U(-h, h) (vero
                                       #    comunque dentro [bid, ask]); simula medie di mercato non centrate
    seed: int = 7
    extra: dict = field(default_factory=dict)

    def F(self, T):
        return self.spot * math.exp((self.r - self.q) * T)

    def D(self, T):
        return math.exp(-self.r * T)


def chain(surface, market, noisy=True):
    """Catena sintetica: per ogni scadenza, strike a passo fisso tra le delta estreme, call e put con prezzi veri,
    bid/ask arrotondati al tick (se noisy) e verità (sigma_true, F_true). Record nel formato dei campi T1 usati da T2."""
    rng = np.random.default_rng(market.seed)
    recs = []
    for d in market.days:
        T = d / 365.0
        F, D = market.F(T), market.D(T)
        # estremi in k dove la call (destra) e la put (sinistra) hanno delta forward pari a put_delta_min
        ks = np.linspace(-1.5, 0.6, 4001)
        sig = surface.sigma(ks, T)
        d1 = -ks / (sig * math.sqrt(T)) + 0.5 * sig * math.sqrt(T)
        call_delta = ndtr(d1)
        ok = (call_delta >= market.put_delta_min) & (call_delta <= 1 - market.put_delta_min)
        klo, khi = ks[ok].min(), ks[ok].max()
        Ks = np.arange(math.ceil(F * math.exp(klo) / market.strike_step) * market.strike_step,
                       F * math.exp(khi) + 1e-9, market.strike_step)
        for K in Ks:
            k = math.log(K / F)
            s_true = float(surface.sigma(k, T))
            c, p = black_call_put(F, K, T, s_true, D)
            for typ, price in (("call", c), ("put", p)):
                if market.drop_share and rng.random() < market.drop_share:
                    continue
                if noisy:
                    half = max(market.tick, market.rel_half_spread * price)
                    centre = price + (market.mid_noise * half * rng.uniform(-1, 1) if market.mid_noise else 0.0)
                    bid = min(math.floor((centre - half) / market.tick) * market.tick, price)
                    ask = max(math.ceil((centre + half) / market.tick) * market.tick, price)
                    bid = max(bid, 0.0)
                else:
                    bid = ask = price
                recs.append(dict(obs_date="SYNTH", exdate=f"D+{d}", settlement_ampm="PM", T=T, strike=float(K),
                                 option_type=typ, forward=F, discount_factor=D, price_bid=bid, price_ask=ask,
                                 price_mid=0.5 * (bid + ask), price_true=price, sigma_true=s_true, F_true=F,
                                 k_true=k))
    return recs
