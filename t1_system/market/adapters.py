"""Adapter dei dati di mercato: interfaccia indipendente dal fornitore + adapter CSV, sintetico e modello per un fornitore reale.

Per collegare un fornitore reale si implementa una classe con `name` e `fetch(**query) -> list[OptionQuote]` che
mappa i campi del fornitore sullo schema (schema.py) rispettando le convenzioni; il motore e la pipeline non cambiano.
"""
import csv
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Protocol

import t1_lbr
from t1_system.market.schema import OptionQuote, parse_time


class MarketDataAdapter(Protocol):
    name: str

    def fetch(self, **query) -> list:
        ...


class ProviderNotConfigured(RuntimeError):
    pass


class TemplateProviderAdapter:
    """Modello per un fornitore reale (es. API di un broker o di un vendor). NON implementato: mancano credenziali e
    specifiche del fornitore. Vedi docs/T1_MARKET_DATA.md, 'Collegare un fornitore'."""
    name = "template_provider"

    def __init__(self, **settings):
        self.settings = settings

    def fetch(self, **query):
        raise ProviderNotConfigured("Nessun fornitore di dati configurato: implementare fetch() con le credenziali "
                                    "e la mappatura dei campi del fornitore (docs/T1_MARKET_DATA.md).")


DEFAULT_COLUMNS = {f: f for f in ("instrument_id", "underlying", "quote_time", "expiry", "option_type", "strike",
                                  "currency", "exercise_style", "bid", "ask", "mid", "forward", "spot", "rate",
                                  "dividend_yield", "discount_factor", "contract_multiplier", "settlement")}
NUMERIC = {"strike", "bid", "ask", "mid", "forward", "spot", "rate", "dividend_yield", "discount_factor", "contract_multiplier"}


class CSVAdapter:
    """CSV -> OptionQuote. `columns` mappa i nomi canonici sulle colonne del file; `prices_per_contract=True` divide i
    prezzi per contract_multiplier. Le righe illeggibili sono restituite in `self.parse_errors` (non scartate in silenzio)."""
    name = "csv"

    def __init__(self, path, columns=None, prices_per_contract=False):
        self.path, self.columns = Path(path), {**DEFAULT_COLUMNS, **(columns or {})}
        self.prices_per_contract = prices_per_contract
        self.parse_errors = []

    def fetch(self, **query):
        out = []
        with open(self.path, newline="", encoding="utf-8") as f:
            for i, row in enumerate(csv.DictReader(f), start=2):
                try:
                    out.append(self._row(row))
                except Exception as e:      # riga illeggibile: registrata, non inventata
                    self.parse_errors.append({"line": i, "error": f"{type(e).__name__}: {e}", "row": row})
        return out

    def _row(self, row):
        g = {k: (row.get(c, "") or "").strip() for k, c in self.columns.items()}
        num = {k: (float(g[k]) if g[k] != "" else None) for k in NUMERIC}
        mult = num["contract_multiplier"] or 1.0
        if self.prices_per_contract:
            for k in ("bid", "ask", "mid"):
                if num[k] is not None:
                    num[k] /= mult
        qt, a1 = parse_time(g["quote_time"])
        ex, a2 = parse_time(g["expiry"])
        q = OptionQuote(instrument_id=g["instrument_id"], underlying=g["underlying"], quote_time=qt, expiry=ex,
                        option_type=g["option_type"].lower(), strike=num["strike"], currency=g["currency"],
                        exercise_style=(g["exercise_style"].lower() or None), bid=num["bid"], ask=num["ask"],
                        mid=num["mid"], forward=num["forward"], spot=num["spot"], rate=num["rate"],
                        dividend_yield=num["dividend_yield"], discount_factor=num["discount_factor"],
                        contract_multiplier=mult, settlement=g["settlement"] or None, source=f"csv:{self.path.name}")
        q.extra["assumed_utc"] = a1 or a2
        return q


class SyntheticChainAdapter:
    """Catena sintetica europea con smile parametrico noto (verità salvata in extra['sigma_true']).

    sigma(k) = atm_vol + skew * k + curvature * k^2, k = ln(K/F). Prezzi dal valutatore di Jäckel (t1_lbr), arrotondati
    al tick; bid/ask = mid -/+ half_spread (relativo, minimo un tick). adverse=True aggiunge casi avversi etichettati
    in extra['scenario'] (incrociata, mancante, americana, scaduta, bid nullo, ITM senza valore temporale, valuta
    errata, prezzo sotto l'intrinseco).
    """
    name = "synthetic"

    def __init__(self, seed=7, spot=100.0, rate=0.03, div=0.01, atm_vol=0.22, skew=-0.25, curvature=0.6,
                 expiries_days=(7, 30, 91, 182, 365), strikes_rel=None, rel_half_spread=0.01, tick=0.01,
                 quote_time="2026-11-16T15:00:00+00:00", adverse=False, underlying="SYNTH", currency="EUR"):
        self.__dict__.update(locals())
        del self.__dict__["self"]
        self.strikes_rel = strikes_rel or [0.6, 0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.2, 1.35, 1.5]

    def _price(self, cp, F, K, T, sig, D):
        x = math.log(min(F, K) / max(F, K))
        c_otm = t1_lbr.c_from_v(x, sig * math.sqrt(T)) * min(F, K)       # call/put OTM non scontata
        if cp == "call":
            p = c_otm + max(F - K, 0.0)
        else:
            p = c_otm + max(K - F, 0.0)
        return D * p

    def fetch(self, **query):
        rng = random.Random(self.seed)
        qt, _ = parse_time(self.quote_time)
        out = []
        for days in self.expiries_days:
            ex = qt + timedelta(days=days)
            T = days / 365.0
            F = self.spot * math.exp((self.rate - self.div) * T)
            D = math.exp(-self.rate * T)
            for kr in self.strikes_rel:
                K = round(self.spot * kr, 2)
                k = math.log(K / F)
                sig = max(0.03, self.atm_vol + self.skew * k + self.curvature * k * k)
                for cp in ("call", "put"):
                    mid = self._price(cp, F, K, T, sig, D)
                    hs = max(self.tick, self.rel_half_spread * mid)
                    bid = max(0.0, round((mid - hs) / self.tick) * self.tick)
                    ask = round((mid + hs) / self.tick) * self.tick
                    out.append(OptionQuote(instrument_id=f"{self.underlying}-{days}D-{K:g}-{cp[0].upper()}",
                                           underlying=self.underlying, quote_time=qt, expiry=ex, option_type=cp,
                                           strike=K, currency=self.currency, exercise_style="european", bid=bid,
                                           ask=ask, spot=self.spot, rate=self.rate, dividend_yield=self.div,
                                           source="synthetic", extra={"sigma_true": sig, "mid_exact": mid,
                                                                      "scenario": "regular"}))
        if self.adverse:
            out += self._adverse(qt)
        rng.shuffle(out)
        return out

    def _adverse(self, qt):
        T, days = 30 / 365.0, 30
        F = self.spot * math.exp((self.rate - self.div) * T)
        D = math.exp(-self.rate * T)
        ex = qt + timedelta(days=days)
        base = dict(underlying=self.underlying, quote_time=qt, expiry=ex, currency=self.currency,
                    exercise_style="european", spot=self.spot, rate=self.rate, dividend_yield=self.div, source="synthetic")

        def mk(sc, **kw):
            d = {**base, **kw}
            d.setdefault("instrument_id", f"ADV-{sc}")
            return OptionQuote(**d, extra={"scenario": sc})
        p = self._price("call", F, 100.0, T, 0.2, D)
        return [
            mk("crossed", option_type="call", strike=100.0, bid=p + 0.5, ask=p - 0.5),
            mk("missing_strike", option_type="call", strike=None, bid=1.0, ask=1.1),
            mk("american", option_type="put", strike=95.0, bid=1.0, ask=1.1, exercise_style="american"),
            mk("unknown_exercise", option_type="put", strike=95.0, bid=1.0, ask=1.1, exercise_style=None),
            mk("expired", option_type="call", strike=100.0, bid=1.0, ask=1.1, expiry=qt - timedelta(days=1)),
            mk("zero_bid", option_type="call", strike=200.0, bid=0.0, ask=0.01),
            mk("below_intrinsic", option_type="call", strike=50.0, bid=40.0, ask=40.05),
            mk("deep_itm_no_time_value", option_type="put", strike=300.0,
               bid=round(D * (300.0 - F), 10), ask=round(D * (300.0 - F), 10)),
            mk("wrong_currency", option_type="call", strike=100.0, bid=p - 0.05, ask=p + 0.05, currency="USD"),
            mk("negative_price", option_type="put", strike=90.0, bid=-0.1, ask=0.2),
            mk("wide_spread", option_type="call", strike=130.0, bid=0.01, ask=2.0),
        ]
