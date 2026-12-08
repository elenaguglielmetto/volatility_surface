"""T2 — costruzione della griglia regolare (tempo a scadenza x coordinata di moneyness) da smile osservate irregolari.

Schema (fonti e motivazioni in method_specs/T2_COORDINATES_GRID_SPEC.md):
  1. ogni scadenza osservata T_i ha una smile interpolata in k (t2_grid.smile.Smile), nan fuori dagli strike osservati;
  2. nodi temporali tau fissi (anni ACT/365, coerenti con T1);
  3. nodi di moneyness: "delta_ref" = delta di riferimento con volatilità costante sigma_ref [MM2023 §6.3 p. 26],
     oppure "k" = log-forward-moneyness fisse;
  4. in tempo, a k FISSO, interpolazione lineare della varianza totale w tra le due scadenze osservate adiacenti
     [MM2023 §6.3 p. 26: "interpolation on the time-to-maturity direction is done on the implied total variances ...
     interpolating linearly"]. Il k fisso è la coordinata in cui GJ2014 Lemma 2.1 p. 3 caratterizza l'assenza di
     arbitraggio di calendario (dw/dt >= 0 a k fisso): se w(k, T_a) <= w(k, T_b), l'interpolante lineare è monotono
     in t e conserva questa proprietà tra i nodi (conseguenza elementare, verificata anche numericamente);
  5. prima della prima scadenza: punto sintetico w(k, 0) = 0 e interpolazione lineare [MM2023 §6.3], cioè volatilità
     costante a k fisso (lo stesso effetto dell'estrapolazione eSSVI "before the 1st maturity", M2022 §5.2.1 p. 16);
  6. dopo l'ultima scadenza: nessuna estrapolazione (nan), scelta nostra: il campione T1 copre 7–90 giorni.
"""
import math
from dataclasses import dataclass

import numpy as np

from t2_grid.coordinates import reference_delta_grid, reference_k_grid
from t2_grid.smile import Smile


@dataclass
class GridSpec:
    tau_days: tuple = (7, 14, 30, 45, 60, 90)          # giorni di calendario -> anni ACT/365 (convenzione T1)
    coordinate: str = "delta_ref"                       # "delta_ref" | "k" | "delta_market"
    deltas: tuple = tuple(reference_delta_grid())       # MM2023 §6.3: 17 punti da 0.015 a 0.985
    sigma_ref: float = 0.1                              # MM2023 §6.3: volatilità "simbolica" 0.1
    k_nodes: tuple = tuple(np.round(np.linspace(-0.3, 0.1, 17), 6))
    smile_method: str = "linear_w"                      # scelta motivata da E2/E5 (docs/T2_DECISIONS.md, T2-D4)

    def taus(self):
        return np.asarray(self.tau_days, float) / 365.0

    def nodes(self, tau):
        if self.coordinate == "delta_ref":
            return np.asarray(self.deltas, float), reference_k_grid(tau, self.deltas, self.sigma_ref)
        if self.coordinate == "k":
            kn = np.asarray(self.k_nodes, float)
            return kn, kn
        raise ValueError(f"coordinata sconosciuta: {self.coordinate}")


def build_smiles(slices, method):
    """slices: lista di dict {T, k, sigma}; restituisce lista ordinata per T di (T, Smile) (scarta T duplicati/corti)."""
    out = []
    for s in sorted(slices, key=lambda s: s["T"]):
        if len(s["k"]) < 2 or (out and abs(s["T"] - out[-1][0]) < 1e-12):
            continue
        out.append((float(s["T"]), Smile(s["k"], s["sigma"], s["T"], method)))
    return out


def w_at(smiles, tau, k):
    """Varianza totale a (tau, k) con lo schema in tempo (passi 4–6 sopra): (w, stato, T_a, T_b)."""
    Ts = [T for T, _ in smiles]
    if not Ts:
        return math.nan, "NO_SLICES", math.nan, math.nan
    if tau > Ts[-1] + 1e-12:
        return math.nan, "BEYOND_LAST_MATURITY", math.nan, math.nan
    if tau < Ts[0] - 1e-12:
        w1 = smiles[0][1].total_variance(k)
        if math.isfinite(w1):
            return tau / Ts[0] * w1, "OK_BEFORE_FIRST_MATURITY", math.nan, Ts[0]
        return math.nan, "K_OUTSIDE_QUOTED_RANGE", math.nan, Ts[0]
    j = int(np.searchsorted(Ts, tau))                      # Ts[j-1] < tau <= Ts[j]
    if j < len(Ts) and abs(Ts[j] - tau) <= 1e-12:
        w = smiles[j][1].total_variance(k)
        return w, ("OK_ON_MATURITY" if math.isfinite(w) else "K_OUTSIDE_QUOTED_RANGE"), Ts[j], Ts[j]
    (Ta, sa), (Tb, sb) = smiles[j - 1], smiles[j]
    wa, wb = sa.total_variance(k), sb.total_variance(k)
    if not (math.isfinite(wa) and math.isfinite(wb)):
        return math.nan, "K_OUTSIDE_QUOTED_RANGE", Ta, Tb
    lam = (tau - Ta) / (Tb - Ta)
    st = "OK_INTERPOLATED_CALENDAR_INVERSION" if wb < wa else "OK_INTERPOLATED"   # dati: w decrescente a k fisso
    return wa + lam * (wb - wa), st, Ta, Tb


def market_delta_nodes(smiles, tau, deltas, n_scan=801):
    """k dei nodi alla delta DI MERCATO: N(d1(k, sigma_tau(k))) = delta sulla smile interpolata a tau [M2023 eq. (1)].

    Si cerca l'intervallo continuo di k dove la smile a tau è definita, poi bisezione (coordinates.k_of_delta_on_smile),
    che richiede d1 decrescente (M2023 Lemma 4.1). Nodi fuori dall'immagine -> nan (nessuna estrapolazione).
    """
    from t2_grid.coordinates import k_of_delta_on_smile
    lo = min(s.k_min for _, s in smiles)
    hi = max(s.k_max for _, s in smiles)
    grid = np.linspace(lo, hi, n_scan)
    ok = np.array([math.isfinite(w_at(smiles, tau, kk)[0]) for kk in grid])
    if not ok.any():
        return np.full(len(deltas), np.nan)
    # intervallo continuo più lungo
    best, cur, bs = (0, -1), None, None
    for i, v in enumerate(ok):
        if v and cur is None:
            cur = i
        if (not v or i == ok.size - 1) and cur is not None:
            end = i if v else i - 1
            if end - cur > best[1] - best[0]:
                best = (cur, end)
            cur = None
    k_lo, k_hi = grid[best[0]], grid[best[1]]
    sig = lambda kk: math.sqrt(w_at(smiles, tau, kk)[0] / tau)
    return np.array([k_of_delta_on_smile(float(d), sig, k_lo, k_hi, tau) for d in deltas])


def grid_values(smiles, spec):
    """Valori della griglia: lista di dict (uno per nodo) con tau, coordinata, k, w, sigma, stato e scadenze usate."""
    rows = []
    for tau in spec.taus():
        if spec.coordinate == "delta_market":
            coord = np.asarray(spec.deltas, float)
            ks = market_delta_nodes(smiles, tau, coord) if smiles else np.full(coord.size, np.nan)
        else:
            coord, ks = spec.nodes(tau)
        for c, k in zip(coord, ks):
            row = dict(tau=float(tau), tau_days=float(tau * 365.0), coordinate=spec.coordinate, node=float(c), k=float(k),
                       w=math.nan, sigma=math.nan, status="", T_a=math.nan, T_b=math.nan)
            if not math.isfinite(k):
                row["status"] = "DELTA_OUTSIDE_QUOTED_RANGE" if smiles else "NO_SLICES"
            else:
                w, st, Ta, Tb = w_at(smiles, tau, k)
                row.update(w=w, status=st, T_a=Ta, T_b=Tb)
            if math.isfinite(row["w"]) and row["w"] > 0:
                row["sigma"] = math.sqrt(row["w"] / tau)
            rows.append(row)
    return rows
