"""Validazione delle quotazioni (per quotazione, prima di qualsiasi inversione).

Ogni controllo produce un flag; i flag in BLOCKING impediscono l'inversione, gli altri sono avvertimenti.
"""
import math

from t1_system.market.schema import REQUIRED

BLOCKING = {
    "MISSING_FIELD", "INVALID_OPTION_TYPE", "NON_POSITIVE_STRIKE", "EXPIRED", "NO_USABLE_PRICE", "NEGATIVE_PRICE",
    "CROSSED_QUOTE", "MODEL_INCOMPATIBLE", "CURRENCY_MISMATCH", "NO_FORWARD", "NO_DISCOUNT", "INVALID_FORWARD",
    "BELOW_INTRINSIC", "ABOVE_UPPER_BOUND",          # emessi dopo la normalizzazione: prezzo non invertibile
    # adapter OptionMetrics (docs/T1_OPTIONMETRICS.md)
    "SETTLEMENT_UNKNOWN", "SETTLEMENT_CONFLICT", "FORWARD_NOT_MATCHED", "FORWARD_AMBIGUOUS", "EXERCISE_CONFLICT",
    "CURVE_MISSING_DATE", "CURVE_INVALID", "CURVE_OUT_OF_RANGE", "SATURDAY_EXPIRY_REJECTED", "EARLY_CLOSE_OBSERVATION",
}
WARNING = {"LOCKED_QUOTE", "ZERO_BID", "WIDE_SPREAD", "ASSUMED_UTC", "EXERCISE_OVERRIDE", "STALE_QUOTE",
           "CURVE_EXTRAPOLATED_SHORT", "CURVE_EXTRAPOLATED_LONG", "SATURDAY_EXPIRY_ADJUSTED", "SATURDAY_EXPIRY_KEPT", "FORWARD_FROM_OPTION_TABLE",
           "FORWARD_MISMATCH_OPTION_TABLE", "FORWARD_ATTRIBUTE_MISMATCH", "NONSTANDARD_CONTRACT_SIZE",
           "OM_IV_MISSING", "EARLY_CLOSE_EXPIRY"}

FLAG_DOC = {
    "MISSING_FIELD": "campo obbligatorio mancante",
    "INVALID_OPTION_TYPE": "option_type diverso da call/put",
    "NON_POSITIVE_STRIKE": "strike <= 0 o non finito",
    "EXPIRED": "scadenza non successiva all'istante di quotazione (T <= 0)",
    "NO_USABLE_PRICE": "nessun prezzo utilizzabile per il lato richiesto",
    "NEGATIVE_PRICE": "prezzo negativo",
    "CROSSED_QUOTE": "bid > ask",
    "LOCKED_QUOTE": "bid == ask",
    "ZERO_BID": "bid nullo: l'intervallo IV denaro è illimitato inferiormente",
    "WIDE_SPREAD": "spread relativo oltre la soglia configurata",
    "MODEL_INCOMPATIBLE": "esercizio non europeo o sconosciuto: la formula di Black europea non si applica",
    "EXERCISE_OVERRIDE": "esercizio non europeo trattato come europeo per scelta esplicita della configurazione",
    "CURRENCY_MISMATCH": "valuta diversa da quella attesa per il sottostante",
    "NO_FORWARD": "forward non disponibile né derivabile",
    "NO_DISCOUNT": "fattore di sconto non disponibile né derivabile",
    "INVALID_FORWARD": "forward o fattore di sconto non positivo o non finito",
    "ASSUMED_UTC": "istante senza fuso orario, interpretato come UTC",
    "STALE_QUOTE": "quotazione più vecchia della soglia configurata rispetto all'istante di valutazione",
    "BELOW_INTRINSIC": "prezzo <= valore intrinseco scontato: non invertibile",
    "ABOVE_UPPER_BOUND": "prezzo oltre il limite superiore di non arbitraggio",
    "ITM_QUOTE": "quotazione ITM: l'errore relativo è amplificato dalla sottrazione dell'intrinseco",
    "ITM_TIME_VALUE_SMALL": "valore temporale minuscolo rispetto al prezzo (amplificazione > 1e4)",
    "NOT_SELECTED_ITM_LEG": "gamba ITM scartata dalla regola 'solo OTM' (la gamba OTM sullo stesso strike è usata)",
    "ACCURACY_WARNING": "il motore non ha raggiunto la tolleranza sul residuo",
    # --- adapter OptionMetrics IvyDB US (docs/T1_OPTIONMETRICS.md)
    "SETTLEMENT_UNKNOWN": "regolamento AM/PM assente o con codice non riconosciuto: nessun join con il forward",
    "SETTLEMENT_CONFLICT": "i campi di regolamento della riga sono in disaccordo (es. am_settlement vs am_set_flag)",
    "FORWARD_NOT_MATCHED": "nessuna riga Forward Price con stessi secid, data, scadenza e regolamento AM/PM",
    "FORWARD_AMBIGUOUS": "più righe Forward Price con la stessa chiave e valori diversi",
    "EXERCISE_CONFLICT": "stile di esercizio diverso tra Option Prices e Forward Price",
    "CURVE_MISSING_DATE": "nessuna curva zero per la data di osservazione",
    "CURVE_INVALID": "curva zero della data non valida (scadenze duplicate/non positive o tasso fuori dai limiti: controllare rate_unit)",
    "CURVE_OUT_OF_RANGE": "scadenza oltre la curva zero ed estrapolazione non ammessa dalla configurazione",
    "CURVE_EXTRAPOLATED_SHORT": "scadenza prima del primo nodo della curva: tasso estrapolato piatto",
    "CURVE_EXTRAPOLATED_LONG": "scadenza oltre l'ultimo nodo della curva: tasso estrapolato piatto (solo se long_end = 'flat')",
    "SATURDAY_EXPIRY_ADJUSTED": "exdate di sabato (convenzione storica): scadenza spostata al venerdì precedente",
    "SATURDAY_EXPIRY_KEPT": "exdate di sabato mantenuta per configurazione",
    "SATURDAY_EXPIRY_REJECTED": "exdate di sabato rifiutata per configurazione",
    "FORWARD_FROM_OPTION_TABLE": "forward preso da forward_price della tabella Option Prices (Forward Price senza corrispondenza)",
    "FORWARD_MISMATCH_OPTION_TABLE": "forward_price della tabella Option Prices diverso dal forward della tabella Forward Price",
    "FORWARD_ATTRIBUTE_MISMATCH": "div_convention o index_flag diversi tra Option Prices e Forward Price",
    "NONSTANDARD_CONTRACT_SIZE": "contract_size diverso da quello atteso (possibile contratto rettificato)",
    "EARLY_CLOSE_EXPIRY": "scadenza PM in un giorno di chiusura anticipata: orario di scadenza da early_close (calendario NYSE)",
    "EARLY_CLOSE_OBSERVATION": "data di osservazione con chiusura anticipata: orario di rilevazione OptionMetrics non documentato",
    "OM_IV_MISSING": "impl_volatility di OptionMetrics assente o con valore sentinella (solo confronto, non usata)",
}


def _finite(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def validate(q, cfg, assumed_utc=False):
    flags = []
    for f in REQUIRED:
        if getattr(q, f) in (None, ""):
            flags.append("MISSING_FIELD")
            break
    if q.option_type not in ("call", "put"):
        flags.append("INVALID_OPTION_TYPE")
    if not (_finite(q.strike) and q.strike > 0):
        flags.append("NON_POSITIVE_STRIKE")
    if q.quote_time is not None and q.expiry is not None and not q.T > 0:
        flags.append("EXPIRED")
    style = (q.exercise_style or "").lower()
    if style != "european":
        if cfg.get("allow_non_european_as_european", False):
            flags.append("EXERCISE_OVERRIDE")
        else:
            flags.append("MODEL_INCOMPATIBLE")
    exp_ccy = cfg.get("expected_currency", {}).get(q.underlying)
    if exp_ccy and q.currency != exp_ccy:
        flags.append("CURRENCY_MISMATCH")
    for name in ("bid", "ask", "mid"):
        v = getattr(q, name)
        if _finite(v) and v < 0:
            flags.append("NEGATIVE_PRICE")
            break
    if _finite(q.bid) and _finite(q.ask):
        if q.bid > q.ask:
            flags.append("CROSSED_QUOTE")
        elif q.bid == q.ask:
            flags.append("LOCKED_QUOTE")
        mid = 0.5 * (q.bid + q.ask)
        if mid > 0 and (q.ask - q.bid) / mid > cfg.get("max_relative_spread", math.inf):
            flags.append("WIDE_SPREAD")
    if _finite(q.bid) and q.bid == 0:
        flags.append("ZERO_BID")
    if assumed_utc:
        flags.append("ASSUMED_UTC")
    return flags


def is_blocking(flags):
    return any(f in BLOCKING for f in flags)
