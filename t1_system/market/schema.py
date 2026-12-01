"""Schema delle quotazioni di opzioni per T1 e convenzioni (indipendente dal fornitore di dati).

CONVENZIONI (docs/T1_MARKET_DATA.md):
  - Prezzi: premio per UNA unità di sottostante, nella valuta `currency`, già diviso per il moltiplicatore del
    contratto (se il fornitore dà il premio per contratto, l'adapter divide per `contract_multiplier`).
  - Prezzi SCONTATI (premio pagato oggi). Il motore lavora sul prezzo non scontato p = prezzo / D.
  - Tempo a scadenza: T = (expiry - quote_time) in anni ACT/365F (secondi / 31 536 000), entrambi in UTC.
  - Tassi: continui annui (r, q). D = exp(-r T) se non dato; F = S exp((r - q) T) se non dato (modo "carry").
  - Strike nella stessa unità del sottostante e del forward.
  - Solo opzioni EUROPEE sono compatibili con la formula di Black usata dal motore; esercizio americano/bermuda o
    sconosciuto -> MODEL_INCOMPATIBLE (nessuna inversione, salvo override esplicito e segnalato).
"""
from dataclasses import dataclass, field, fields
from datetime import datetime, timezone
from typing import Optional

SECONDS_PER_YEAR = 365.0 * 24 * 3600          # ACT/365F

REQUIRED = ("instrument_id", "underlying", "quote_time", "expiry", "option_type", "strike", "currency")
# exercise_style è validato a parte: assente/sconosciuto -> MODEL_INCOMPATIBLE (validation.py)


@dataclass
class OptionQuote:
    instrument_id: str
    underlying: str
    quote_time: datetime                      # UTC
    expiry: datetime                          # UTC
    option_type: str                          # "call" | "put"
    strike: float
    currency: str
    exercise_style: Optional[str]             # "european" | "american" | "bermudan" | None (sconosciuto)
    bid: Optional[float] = None
    ask: Optional[float] = None
    mid: Optional[float] = None               # se assente e bid/ask validi: (bid + ask) / 2
    forward: Optional[float] = None
    spot: Optional[float] = None
    rate: Optional[float] = None              # continuo annuo
    dividend_yield: Optional[float] = None    # continuo annuo
    discount_factor: Optional[float] = None
    contract_multiplier: float = 1.0
    settlement: Optional[str] = None          # "cash" | "physical" | None
    source: str = ""                          # nome dell'adapter / fornitore
    extra: dict = field(default_factory=dict)

    @property
    def T(self):
        return (self.expiry - self.quote_time).total_seconds() / SECONDS_PER_YEAR


def parse_time(s):
    """ISO 8601; senza fuso orario -> si assume UTC (dichiarato nel flag ASSUMED_UTC dal chiamante)."""
    if isinstance(s, datetime):
        dt = s
    else:
        dt = datetime.fromisoformat(str(s).strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc), True
    return dt.astimezone(timezone.utc), False


FIELD_NAMES = [f.name for f in fields(OptionQuote)]
