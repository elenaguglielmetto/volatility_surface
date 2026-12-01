"""Adapter OptionMetrics IvyDB US (esportazioni WRDS) -> OptionQuote per la pipeline T1.

Tre esportazioni WRDS (nomi dei campi verificati dalla studentessa nell'interfaccia di query WRDS, 2026-11-17):
  Option Prices          secid, date, optionid, symbol, exdate, cp_flag, strike_price, best_bid, best_offer, volume,
                         open_interest, impl_volatility, exercise_style, index_flag, am_set_flag, am_settlement,
                         forward_price, contract_size, expiry_indicator, div_convention
  Forward Price          secid, date, expiration, amsettlement, forwardprice, div_convention, exercise_style,
                         am_set_flag, ticker, index_flag
  Zero Coupon Yield Curve date, days, rate

STATO DELLE CONVENZIONI (fonti in docs/T1_OPTIONMETRICS.md §3; "manuale" = IvyDB US Reference Manual v5.0, rev.
01/12/2021, OptionMetrics):
  VERIFICATE su documentazione ufficiale e applicate:
    strike = strike_price / 1000 (WRDS; manuale p. 19); cp_flag C/P (manuale p. 19); quotazioni best bid/offer alle
    15:59 ET dal 30/7/2009 (manuale pp. 4, 19, 38); AMSettlement 0 = scadenza alla chiusura, 1 = all'apertura
    dell'ultimo giorno di negoziazione (manuale pp. 20, 22); Exercise Style E/A/? (p. 17); ExpiryIndicator
    vuoto/w/d/m (p. 21); Index Flag 1 = indice (p. 6); impl_volatility = -99.99 se non calcolabile (p. 39); tasso
    zero continuo, base Actual/365, interpolazione lineare tra i due nodi più vicini (pp. 23, 33); Days = giorni a
    scadenza (p. 23); forward per (security, expiration, AMSettlement) (p. 22); SPXW = radice delle SPX Weeklys,
    europee, regolamento PM (specifiche Cboe).
  NON VERIFICATE (mai risolte in silenzio):
    unità di `rate` (percentuale o decimale): il manuale non la dichiara -> `rate_unit = "verify"` la determina dai
      dati SOLO se un intervallo atteso dichiarato lo rende univoco, altrimenti errore;
    significato di `am_set_flag` (campo WRDS non descritto nel manuale) -> non usato, solo tabulato nel manifest;
    formato esatto di `symbol` -> la radice (SPX/SPXW) è accettata solo se il simbolo, letto in formato OSI, coincide
      con exdate, cp_flag e strike_price della stessa riga;
    orario numerico della "chiusura" (16:00 ET assunto) e metodo della curva zero dopo la fine del LIBOR.

Con `strict.enabled = true` i controlli di convenzione (CHECKS) sono bloccanti: se uno fallisce non si esporta nessuna
IV e si scrive solo un rapporto aggregato (ConventionCheckFailed).
"""
import copy
import hashlib
import math
import re
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

from t1_system.market.schema import OptionQuote

SOURCE = "optionmetrics_ivydb_us"
MANUAL = "IvyDB US Reference Manual v5.0 (rev. 01/12/2021)"

TABLE_FIELDS = {
    "options": ["secid", "date", "optionid", "symbol", "exdate", "cp_flag", "strike_price", "best_bid", "best_offer",
                "volume", "open_interest", "impl_volatility", "exercise_style", "index_flag", "am_set_flag",
                "am_settlement", "forward_price", "contract_size", "expiry_indicator", "div_convention"],
    "forward": ["secid", "date", "expiration", "amsettlement", "forwardprice", "div_convention", "exercise_style",
                "am_set_flag", "ticker", "index_flag"],
    "zero": ["date", "days", "rate"],
}
REQUIRED_FIELDS = {
    "options": ["secid", "date", "optionid", "exdate", "cp_flag", "strike_price", "best_bid", "best_offer",
                "exercise_style", "am_settlement"],
    "forward": ["secid", "date", "expiration", "forwardprice", "amsettlement"],
    "zero": ["date", "days", "rate"],
}

DEFAULTS = {
    "currency": "USD",
    "strike_divisor": 1000.0,                      # VERIFICATO (WRDS; manuale p. 19)
    "prices_per_contract": False,                  # supportato dal manuale (mid usato direttamente in Black-Scholes, p. 35)
    "expected_contract_size": 100.0,               # VERIFICATO: contratto standard 100 (manuale p. 20)
    "date_formats": ["%Y-%m-%d", "%Y%m%d", "%d%b%Y"],
    "timezone": "America/New_York",
    "quote_time": "15:59",                         # VERIFICATO: quotazioni delle 15:59 ET dal 30/7/2009 (manuale p. 19)
    "am_expiry_time": "09:30",                     # NON VERIFICATO l'orario numerico ("market open", manuale p. 20)
    "pm_expiry_time": "16:00",                     # NON VERIFICATO l'orario numerico ("market close", manuale p. 20)
    "saturday_expiry": "previous_friday",          # NON VERIFICATO (convenzione storica): previous_friday | keep | reject
    "early_close": {},                             # {"AAAA-MM-GG": "HH:MM"} chiusure anticipate (fonte: calendario NYSE)
    "forward_source": "forward_table",             # forward_table | forward_table_then_option_table | option_table
    "forward_mismatch_rel_tol": 1e-4,
    "delimiter": None,
    "settlement": {"options_fields": ["am_settlement"],      # VERIFICATO: AMSettlement (manuale pp. 20, 22)
                   "forward_fields": ["amsettlement"],
                   "am_codes": ["1"], "pm_codes": ["0"],
                   "report_only_fields": ["am_set_flag"]},   # NON documentato: solo tabulato, mai usato
    "exercise": {"european_codes": ["E"], "american_codes": ["A"]},   # VERIFICATO (manuale p. 17); '?' -> sconosciuto
    "zero_curve": {"rate_unit": "verify",          # verify | percent | decimal  (unità NON dichiarata dal manuale)
                   "expected_rate_range_decimal": [0.01, 0.10],   # usato da 'verify' e come controllo di plausibilità
                   "day_count_basis": 365.0,       # VERIFICATO: Actual/365 (manuale p. 33)
                   "interpolation": "linear_rate", # VERIFICATO: lineare tra i due nodi più vicini (manuale p. 33)
                   "short_end": "flat",
                   "long_end": "forbid",
                   "rate_bounds": [-0.05, 0.25]},
    "sample": {"enabled": False, "secids": [], "date_from": None, "date_to": None, "dte_min": None, "dte_max": None,
               "settlement": None, "roots": []},
    "strict": {"enabled": False,
               "max_unknown_settlement_share": 0.0,
               "min_symbol_verified_share": 0.99,
               "min_forward_match_share": 0.95,
               "max_above_upper_share": 0.005,
               "sigma_median_range": [0.03, 1.5],
               "max_median_abs_om_iv_diff": 0.02,
               "max_control_abs_diff": 1e-8},
    "controls": {"solvers": []},
    "columns": {t: {f: f for f in fs} for t, fs in TABLE_FIELDS.items()},
}

MISSING = {"", "na", "nan", ".", "none", "null", "nat"}
OM_IV_SENTINEL = -99.99                            # VERIFICATO (manuale p. 39)


class OptionMetricsSchemaError(ValueError):
    """Colonne obbligatorie mancanti o configurazione non valida: errore esplicito, mai un default silenzioso."""


class ConventionCheckFailed(RuntimeError):
    """Una convenzione non può essere convalidata sui dati: elaborazione interrotta, nessuna IV esportata."""

    def __init__(self, message, report):
        super().__init__(message)
        self.report = report


def _deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        out[k] = _deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def om_config(cfg):
    """Configurazione OptionMetrics effettiva: DEFAULTS sovrascritti da cfg['optionmetrics'] e validati."""
    c = _deep_merge(DEFAULTS, (cfg or {}).get("optionmetrics", {}))
    zc = c["zero_curve"]
    if zc["rate_unit"] not in ("verify", "percent", "decimal"):
        raise OptionMetricsSchemaError(f"zero_curve.rate_unit: verify | percent | decimal, non {zc['rate_unit']!r}")
    rng = zc.get("expected_rate_range_decimal")
    if zc["rate_unit"] == "verify":
        if not (rng and len(rng) == 2 and 0 < rng[0] < rng[1] and rng[1] < 100 * rng[0]):
            raise OptionMetricsSchemaError(
                "rate_unit = 'verify' richiede expected_rate_range_decimal [lo, hi] con 0 < lo < hi < 100*lo "
                "(le due letture, percentuale e decimale, devono essere disgiunte)")
    if zc["interpolation"] != "linear_rate":
        raise OptionMetricsSchemaError("zero_curve.interpolation: è implementata solo 'linear_rate' (manuale p. 33)")
    if zc["short_end"] not in ("flat", "forbid") or zc["long_end"] not in ("flat", "forbid"):
        raise OptionMetricsSchemaError("zero_curve.short_end/long_end: 'flat' o 'forbid'")
    if not (zc["day_count_basis"] > 0):
        raise OptionMetricsSchemaError("zero_curve.day_count_basis deve essere positivo")
    if c["saturday_expiry"] not in ("previous_friday", "keep", "reject"):
        raise OptionMetricsSchemaError("saturday_expiry: previous_friday | keep | reject")
    if c["forward_source"] not in ("forward_table", "forward_table_then_option_table", "option_table"):
        raise OptionMetricsSchemaError("forward_source: forward_table | forward_table_then_option_table | option_table")
    if not (c["strike_divisor"] > 0):
        raise OptionMetricsSchemaError("strike_divisor deve essere positivo")
    s = c["sample"]
    if s["enabled"]:
        if s["settlement"] not in (None, "AM", "PM"):
            raise OptionMetricsSchemaError("sample.settlement: 'AM', 'PM' o assente")
        for k in ("date_from", "date_to"):
            if s[k]:
                date.fromisoformat(s[k])
    for sv in c["controls"]["solvers"]:
        from t1_system.engine.api import SOLVERS
        if sv not in SOLVERS:
            raise OptionMetricsSchemaError(f"controls.solvers: solver sconosciuto {sv!r}")
    ZoneInfo(c["timezone"])
    for k in ("quote_time", "am_expiry_time", "pm_expiry_time"):
        _clock(c[k])
    for d_, t_ in c["early_close"].items():
        date.fromisoformat(d_)
        _clock(t_)
    return c


# ------------------------------------------------------------------ parsing elementare
def _clock(s):
    h, m = str(s).split(":")
    return time(int(h), int(m))


def _blank(v):
    return v is None or str(v).strip().lower() in MISSING


def _num(v):
    if _blank(v):
        return None
    x = float(str(v).strip())
    return x if math.isfinite(x) else None


def _code(v):
    """Codice normalizzato: maiuscolo, '1.0' -> '1'. None se mancante."""
    if _blank(v):
        return None
    s = str(v).strip().upper()
    try:
        f = float(s)
        if f.is_integer():
            return str(int(f))
    except ValueError:
        pass
    return s


def parse_date(v, formats):
    if _blank(v):
        raise ValueError("data mancante")
    s = str(v).strip()
    if len(s) > 10 and s[10] in "T ":
        s = s[:10]
    for f in formats:
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            continue
    raise ValueError(f"data non riconosciuta: {s!r} (formati: {formats})")


def parse_settlement(values, scfg):
    """values: [(campo, codice grezzo)]. -> ('AM'|'PM'|None, flag|None, dettaglio)."""
    am, pm = set(scfg["am_codes"]), set(scfg["pm_codes"])
    seen, unknown = set(), []
    for name, raw in values:
        c = _code(raw)
        if c is None:
            continue
        if c in am:
            seen.add("AM")
        elif c in pm:
            seen.add("PM")
        else:
            unknown.append(f"{name}={c}")
    if unknown:
        return None, "SETTLEMENT_UNKNOWN", "codice non documentato: " + ",".join(unknown)
    if not seen:
        return None, "SETTLEMENT_UNKNOWN", "nessun campo di regolamento valorizzato"
    if len(seen) > 1:
        return None, "SETTLEMENT_CONFLICT", ",".join(f"{n}={_code(r)}" for n, r in values if _code(r) is not None)
    return seen.pop(), None, ""


def parse_exercise(raw, ecfg):
    c = _code(raw)
    if c is None:
        return None
    if c in ecfg["european_codes"]:
        return "european"
    if c in ecfg["american_codes"]:
        return "american"
    return None


_OSI = re.compile(r"^([A-Z][A-Z0-9]{0,5}?)(\d{6})([CP])(\d{1,9})$")


def parse_symbol(sym):
    """Simbolo in formato OSI (radice, AAMMGG, C/P, strike x 1000), con o senza spazi. -> dict o None.

    Il formato esatto del campo `symbol` WRDS non è documentato: il risultato è usato SOLO se coincide con exdate,
    cp_flag e strike_price della stessa riga (verify_root)."""
    if _blank(sym):
        return None
    s = str(sym).strip().upper()
    parts = s.split()
    if len(parts) == 2:
        root, rest = parts
        m = re.match(r"^(\d{6})([CP])(\d{1,9})$", rest)
        if not (m and re.match(r"^[A-Z][A-Z0-9]{0,5}$", root)):
            return None
        yymmdd, cp, k = m.groups()
    elif len(parts) == 1:
        m = _OSI.match(s)
        if not m:
            return None
        root, yymmdd, cp, k = m.groups()
    else:
        return None
    try:
        d = date(2000 + int(yymmdd[:2]), int(yymmdd[2:4]), int(yymmdd[4:]))
    except ValueError:
        return None
    return {"root": root, "date": d, "cp": cp, "strike_code": int(k)}


def verify_root(sym, exdate, cp, strike_price):
    """-> (radice | None, motivo). La radice è accettata solo se il simbolo concorda con la riga."""
    p = parse_symbol(sym)
    if p is None:
        return None, "symbol_unparsed"
    if p["date"] != exdate:
        return None, "symbol_date_mismatch"
    if p["cp"] != cp:
        return None, "symbol_cp_mismatch"
    if strike_price is None or p["strike_code"] != int(round(strike_price)):
        return None, "symbol_strike_mismatch"
    return p["root"], "ok"


# ------------------------------------------------------------------ lettura tabelle
def read_table(path, kind, c):
    """-> (righe come dict canonico, mappatura usata, colonne opzionali assenti). Intestazioni case-insensitive."""
    import pandas as pd
    path = Path(path)
    suf = "".join(path.suffixes).lower()
    if suf.endswith(".parquet"):
        df = pd.read_parquet(path)
        df = df.astype(object).where(df.notna(), None)
    else:
        sep = c["delimiter"] or ("\t" if any(suf.endswith(s) for s in (".txt", ".tsv", ".txt.gz", ".tsv.gz")) else ",")
        df = pd.read_csv(path, dtype=str, keep_default_na=False, sep=sep)
    header = {str(h).strip().lower(): h for h in df.columns}
    cols = c["columns"][kind]
    mapping, absent = {}, []
    for canon in TABLE_FIELDS[kind]:
        want = str(cols.get(canon, canon)).strip().lower()
        if want in header:
            mapping[canon] = header[want]
        else:
            absent.append(canon)
    missing_req = [f for f in REQUIRED_FIELDS[kind] if f not in mapping]
    if missing_req:
        raise OptionMetricsSchemaError(
            f"{path.name} ({kind}): colonne obbligatorie assenti {missing_req} "
            f"(cercate come {[cols.get(f, f) for f in missing_req]}; intestazioni trovate: {list(df.columns)})")
    rows = [{canon: r.get(col) for canon, col in mapping.items()} for r in df.to_dict("records")]
    return rows, mapping, absent


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------ curva zero
def resolve_rate_unit(raw_rates, zc):
    """Unità di `rate`. 'percent'/'decimal' esplicite sono controllate contro l'intervallo atteso (se dato);
    'verify' sceglie l'unica lettura compatibile con l'intervallo atteso. -> (unità, evidenza) o ConventionCheckFailed."""
    unit, rng = zc["rate_unit"], zc.get("expected_rate_range_decimal")
    vals = [r for r in raw_rates if r is not None]
    if not vals:
        raise ConventionCheckFailed("curva zero vuota", {"check": "rate_unit", "n_rates": 0})
    med = median(vals)
    ev = {"median_raw_rate": med, "n_rates": len(vals), "expected_rate_range_decimal": rng, "declared": unit}
    if not rng:
        return unit, dict(ev, method="dichiarata, senza intervallo atteso: NON convalidata")
    as_pct = rng[0] <= med / 100 <= rng[1]
    as_dec = rng[0] <= med <= rng[1]
    ev.update(percent_reading_ok=as_pct, decimal_reading_ok=as_dec)
    if unit == "verify":
        if as_pct != as_dec:
            u = "percent" if as_pct else "decimal"
            return u, dict(ev, method="determinata dai dati: unica lettura nell'intervallo atteso", resolved=u)
        raise ConventionCheckFailed(
            f"unità di rate non determinabile: mediana grezza {med:g}, letture compatibili percent={as_pct}, "
            f"decimal={as_dec} con l'intervallo atteso {rng}", dict(ev, check="rate_unit"))
    ok = as_pct if unit == "percent" else as_dec
    if not ok:
        raise ConventionCheckFailed(
            f"rate_unit = {unit!r} incompatibile con i dati: mediana grezza {med:g} fuori dall'intervallo atteso {rng}",
            dict(ev, check="rate_unit"))
    return unit, dict(ev, method="dichiarata e compatibile con l'intervallo atteso", resolved=unit)


class ZeroCurves:
    """Curve zero per data di osservazione. Tasso continuo r(t), t in giorni, interpolazione lineare (manuale p. 33).

    Validazione per data: days interi positivi; tassi finiti; nodi duplicati solo se coerenti; tasso convertito in
    rate_bounds. Una data non valida rende CURVE_INVALID tutte le opzioni di quella data.
    """

    def __init__(self, rows, c, parse_errors):
        zc = c["zero_curve"]
        self.zc = zc
        parsed = []
        for i, r in enumerate(rows, start=2):
            try:
                d = parse_date(r.get("date"), c["date_formats"])
                days, rate = _num(r.get("days")), _num(r.get("rate"))
                if days is None or rate is None:
                    raise ValueError("days o rate mancanti/non finiti")
                parsed.append((d, days, rate))
            except ValueError as e:
                parse_errors.append({"table": "zero", "line": i, "error": str(e)})
        self.unit, self.unit_evidence = resolve_rate_unit([p[2] for p in parsed], zc)
        scale = 0.01 if self.unit == "percent" else 1.0
        raw = defaultdict(dict)
        self.invalid = {}
        for d, days, rate in parsed:
            if d in self.invalid:
                continue
            if not (days > 0 and float(days).is_integer()):
                self.invalid[d] = f"days non intero positivo: {days}"
                continue
            rr = rate * scale
            lo, hi = zc["rate_bounds"]
            if not (lo <= rr <= hi):
                self.invalid[d] = f"tasso {rate} ({self.unit}) -> {rr:.6g} fuori da [{lo}, {hi}]"
                continue
            prev = raw[d].get(int(days))
            if prev is not None and abs(prev - rr) > 1e-15:
                self.invalid[d] = f"nodo duplicato days={int(days)} con tassi diversi"
                continue
            raw[d][int(days)] = rr
        self.curves = {d: sorted(v.items()) for d, v in raw.items() if d not in self.invalid}

    def rate(self, d, t_days):
        """-> (r decimale | None, flag | None)."""
        if d in self.invalid:
            return None, "CURVE_INVALID"
        cv = self.curves.get(d)
        if not cv:
            return None, "CURVE_MISSING_DATE"
        ts = [t for t, _ in cv]
        rs = [r for _, r in cv]
        if t_days < ts[0]:
            return (rs[0], "CURVE_EXTRAPOLATED_SHORT") if self.zc["short_end"] == "flat" else (None, "CURVE_OUT_OF_RANGE")
        if t_days > ts[-1]:
            return (rs[-1], "CURVE_EXTRAPOLATED_LONG") if self.zc["long_end"] == "flat" else (None, "CURVE_OUT_OF_RANGE")
        for j in range(1, len(ts)):
            if t_days <= ts[j]:
                w = (t_days - ts[j - 1]) / (ts[j] - ts[j - 1])
                return rs[j - 1] + w * (rs[j] - rs[j - 1]), None
        return rs[-1], None

    def report(self):
        allr = [r for cv in self.curves.values() for _, r in cv]
        alld = [t for cv in self.curves.values() for t, _ in cv]
        return dict(rate_unit_declared=self.zc["rate_unit"], rate_unit_used=self.unit, rate_unit_evidence=self.unit_evidence,
                    n_dates_valid=len(self.curves), n_dates_invalid=len(self.invalid),
                    invalid=[{"date": d.isoformat(), "reason": r} for d, r in sorted(self.invalid.items())],
                    rate_decimal_min=min(allr) if allr else None, rate_decimal_max=max(allr) if allr else None,
                    days_min=min(alld) if alld else None, days_max=max(alld) if alld else None)


# ------------------------------------------------------------------ forward
class ForwardIndex:
    """Forward per chiave (secid, date, expiration, regolamento). Righe con regolamento non documentato o in conflitto
    non indicizzate (contate): un'opzione non può mai prenderne il forward."""

    def __init__(self, rows, c, parse_errors):
        self.idx = defaultdict(list)
        self.n_rows = len(rows)
        self.n_unusable_settlement = 0
        self.report_only = Counter()
        for i, r in enumerate(rows, start=2):
            try:
                d = parse_date(r.get("date"), c["date_formats"])
                ex = parse_date(r.get("expiration"), c["date_formats"])
                fv = _num(r.get("forwardprice"))
                secid = _code(r.get("secid"))
                if secid is None:
                    raise ValueError("secid mancante")
            except ValueError as e:
                parse_errors.append({"table": "forward", "line": i, "error": str(e)})
                continue
            st, flag, _ = parse_settlement([(f, r.get(f)) for f in c["settlement"]["forward_fields"] if f in r],
                                           c["settlement"])
            for f in c["settlement"].get("report_only_fields", []):
                if f in r:
                    self.report_only[f"{f}={_code(r.get(f))}|settlement={st}"] += 1
            if flag:
                self.n_unusable_settlement += 1
                continue
            attrs = {"exercise_style": parse_exercise(r.get("exercise_style"), c["exercise"]) if "exercise_style" in r else None,
                     "exercise_raw": _code(r.get("exercise_style")),
                     "div_convention": _code(r.get("div_convention")), "index_flag": _code(r.get("index_flag")),
                     "ticker": None if _blank(r.get("ticker")) else str(r.get("ticker")).strip()}
            self.idx[(secid, d, ex, st)].append((fv, attrs))

    def get(self, key):
        rows = self.idx.get(key)
        if not rows:
            return None, None, "FORWARD_NOT_MATCHED"
        vals = [v for v, _ in rows]
        if any(v is None for v in vals):
            return None, rows[0][1], "FORWARD_NOT_MATCHED"
        if any(abs(v - vals[0]) > 1e-12 * max(1.0, abs(vals[0])) for v in vals):
            return None, rows[0][1], "FORWARD_AMBIGUOUS"
        return vals[0], rows[0][1], None

    def report(self):
        return dict(n_rows=self.n_rows, n_keys=len(self.idx), n_rows_unusable_settlement=self.n_unusable_settlement,
                    n_keys_ambiguous=sum(1 for k in self.idx if self.get(k)[2] == "FORWARD_AMBIGUOUS"),
                    report_only_crosstab=dict(self.report_only))


# ------------------------------------------------------------------ controlli di convenzione
HINTS = {
    "rate_unit": "Unità di `rate` della curva zero non determinabile o incompatibile: guarda median_raw_rate nel rapporto. "
                 "Se la mediana è circa 4 i tassi sono in percentuale, se è circa 0.04 sono decimali; se è diversa, "
                 "controlla di aver scaricato la tabella Zero Coupon Yield Curve per lo stesso periodo.",
    "C1_rate_unit": "Vedi 'rate_unit'.",
    "C2_settlement_codes": "Ci sono codici am_settlement diversi da 0/1 o vuoti tra le opzioni del SECID e del periodo: "
                           "controlla che il campo am_settlement sia stato incluso nell'estrazione Option Prices.",
    "C3_forward_settlement_codes": "La tabella Forward Price ha codici amsettlement diversi da 0/1 o vuoti: controlla "
                                   "che il campo amsettlement sia incluso.",
    "C4_symbol_root": "Il campo symbol non ha il formato atteso (radice, AAMMGG, C/P, strike x 1000) oppure non concorda "
                      "con exdate/cp_flag/strike_price: la radice SPXW non è verificabile. Annota il formato (senza "
                      "condividere righe) e aggiorna parse_symbol.",
    "C5_cboe_consistency": "La codifica di am_settlement è incoerente con le specifiche Cboe (SPXW = PM, SPX mensili = AM): "
                           "non usare i risultati; controlla il significato del campo nella documentazione WRDS.",
    "C6_sample_nonempty": "Nessuna opzione nel campione: controlla SECID 108105, il periodo 2025-08-01..2025-08-29 e che "
                          "l'estrazione contenga le SPXW.",
    "C7_european": "Nel campione ci sono opzioni con exercise_style diverso da E.",
    "C8_index_flag": "index_flag diverso da 1 per il sottostante: il SECID potrebbe non essere l'indice SPX.",
    "C9_curve_coverage": "La curva zero manca per alcune date di osservazione o non arriva a 90 giorni: riscarica la "
                         "tabella Zero Coupon Yield Curve per tutto il periodo e tutte le scadenze (days).",
    "C10_forward_match": "Troppe opzioni senza forward PM corrispondente: controlla che la tabella Forward Price copra "
                         "lo stesso SECID e periodo, con il campo amsettlement.",
    "P1_prices_per_unit": "Molte quotazioni sopra il limite di non arbitraggio: i prezzi potrebbero essere per contratto "
                          "(x100) o le colonne bid/offer scambiate.",
    "P2_sigma_plausible": "La mediana delle volatilità implicite non è plausibile: controlla unità di prezzi e tassi.",
    "P3_om_iv_agreement": "Le IV differiscono sistematicamente da impl_volatility di OptionMetrics: controlla convenzioni "
                          "di tempo, tasso e forward prima di usare i risultati.",
    "P4_control_brent": "Il solver di controllo Brent non concorda con production: segnalalo (problema numerico).",
    "P4_control_thiophene_core": "ThiopheneIV-core non concorda con production oltre la soglia: segnalalo.",
}


def _check(cid, desc, ok, value, threshold, source):
    return {"id": cid, "description": desc, "status": "pass" if ok else "FAIL", "value": value, "threshold": threshold,
            "source": source}


# ------------------------------------------------------------------ adapter
class OptionMetricsAdapter:
    """Tre file WRDS -> list[OptionQuote] (forward e sconto già risolti; pipeline con forward_mode='given').

    Con `sample.enabled` le righe fuori campione sono escluse e CONTATE per motivo (report['sample_exclusions']).
    Con `strict.enabled` i controlli di convenzione falliti sollevano ConventionCheckFailed.
    """
    name = SOURCE

    def __init__(self, options_path, forward_path, zero_path, cfg=None):
        self.paths = {"options": Path(options_path), "forward": Path(forward_path), "zero": Path(zero_path)}
        self.c = om_config(cfg)
        self.parse_errors = []
        self.report = {}
        self.checks = []

    def _time(self, d, clock):
        return datetime.combine(d, _clock(clock), tzinfo=ZoneInfo(self.c["timezone"])).astimezone(timezone.utc)

    def _sample_reason(self, rec):
        s = self.c["sample"]
        if s["secids"] and rec["secid"] not in {str(x) for x in s["secids"]}:
            return "secid"
        if s["date_from"] and rec["obs_date"] < s["date_from"]:
            return "date"
        if s["date_to"] and rec["obs_date"] > s["date_to"]:
            return "date"
        if s["settlement"] and rec["settlement_ampm"] != s["settlement"]:
            return "settlement_not_" + s["settlement"] if rec["settlement_ampm"] else "settlement_unknown"
        if s["roots"] and rec["root"] not in s["roots"]:
            return "root_not_in_sample" if rec["root"] else "root_unverified"
        if s["dte_min"] is not None and rec["dte"] < s["dte_min"]:
            return "dte_below_min"
        if s["dte_max"] is not None and rec["dte"] > s["dte_max"]:
            return "dte_above_max"
        return None

    def fetch(self, **query):
        c = self.c
        tabs = {k: read_table(p, k, c) for k, p in self.paths.items()}
        try:
            curves = ZeroCurves(tabs["zero"][0], c, self.parse_errors)
        except ConventionCheckFailed as e:
            e.report = {"stage": "zero_curve", **e.report}
            raise
        fwd = ForwardIndex(tabs["forward"][0], c, self.parse_errors)
        basis = c["zero_curve"]["day_count_basis"]
        sample_on = c["sample"]["enabled"]
        out, excl = [], Counter()
        cand = Counter()                     # statistiche sui candidati (secid e date nel campione)
        crosstab, root_settle, report_only = Counter(), Counter(), Counter()
        for i, r in enumerate(tabs["options"][0], start=2):
            try:
                q = self._quote(r, curves, fwd, basis)
            except (ValueError, TypeError) as e:
                self.parse_errors.append({"table": "options", "line": i, "error": f"{type(e).__name__}: {e}"})
                continue
            rec = q.extra["record"]
            for f in c["settlement"].get("report_only_fields", []):
                if f in r:
                    report_only[f"{f}={_code(r.get(f))}|settlement={rec['settlement_ampm']}"] += 1
            reason = self._sample_reason(rec) if sample_on else None
            if reason in ("secid", "date"):
                excl[reason] += 1
                continue
            cand["n"] += 1
            cand["settlement_" + (rec["settlement_ampm"] or "unresolved")] += 1
            cand["symbol_" + rec["root_check"]] += 1
            if rec["root"]:
                root_settle[f"{rec['root']}|{rec['settlement_ampm']}|ind={rec['expiry_indicator'] or 'blank'}"] += 1
            if reason:
                excl[reason] += 1
                continue
            crosstab["exercise=" + str(q.exercise_style)] += 1
            crosstab["index_flag=" + str(rec["index_flag"])] += 1
            crosstab["div_convention=" + str(rec["div_convention"])] += 1
            crosstab["forward=" + ("matched" if q.forward is not None else "missing")] += 1
            out.append(q)
        self.report = dict(
            source=SOURCE, manual=MANUAL,
            files={k: {"name": p.name, "sha256": file_sha256(p), "rows": len(tabs[k][0])} for k, p in self.paths.items()},
            column_mapping={k: tabs[k][1] for k in tabs}, optional_columns_absent={k: tabs[k][2] for k in tabs},
            zero_curve=curves.report(), forward=fwd.report(), n_quotes=len(out), n_parse_errors=len(self.parse_errors),
            sample=c["sample"], sample_exclusions=dict(excl), candidates=dict(cand),
            root_settlement_crosstab=dict(root_settle), sample_crosstab=dict(crosstab),
            report_only_crosstab_options=dict(report_only),
            conventions={k: c[k] for k in ("currency", "strike_divisor", "timezone", "quote_time", "am_expiry_time",
                                           "pm_expiry_time", "early_close", "saturday_expiry", "forward_source")}
            | {"zero_curve": c["zero_curve"], "settlement": c["settlement"], "exercise": c["exercise"]},
            semantics_status="vedi docs/T1_OPTIONMETRICS.md §3: convenzioni verificate (manuale, Cboe) e non verificate",
        )
        self.checks = self._pre_checks(curves, fwd, out, cand, root_settle, crosstab)
        self.report["checks_pre"] = self.checks
        if c["strict"]["enabled"] and any(ch["status"] == "FAIL" for ch in self.checks):
            failed = [ch["id"] for ch in self.checks if ch["status"] == "FAIL"]
            raise ConventionCheckFailed(f"controlli di convenzione falliti: {failed}", self._failure_report())
        return out

    def _failure_report(self):
        keep = ("source", "manual", "files", "column_mapping", "optional_columns_absent", "zero_curve", "forward",
                "n_quotes", "n_parse_errors", "sample", "sample_exclusions", "candidates", "root_settlement_crosstab",
                "sample_crosstab", "report_only_crosstab_options", "checks_pre")
        return {k: self.report[k] for k in keep if k in self.report}

    def _pre_checks(self, curves, fwd, out, cand, root_settle, crosstab):
        st = self.c["strict"]
        n = cand.get("n", 0)
        ch = []
        ev = curves.unit_evidence
        ch.append(_check("C1_rate_unit", "unità di rate determinata o confermata contro l'intervallo atteso",
                         "resolved" in ev, ev.get("resolved"), ev.get("expected_rate_range_decimal"),
                         "manuale p. 23 (tasso continuo; unità non dichiarata)"))
        unk = (cand.get("settlement_unresolved", 0) / n) if n else 0.0
        ch.append(_check("C2_settlement_codes", "codici AMSettlement delle opzioni candidate solo 0/1 (documentati)",
                         n > 0 and unk <= st["max_unknown_settlement_share"], unk, st["max_unknown_settlement_share"],
                         "manuale p. 20"))
        ch.append(_check("C3_forward_settlement_codes", "codici AMSettlement della tabella Forward Price solo 0/1",
                         fwd.n_unusable_settlement == 0, fwd.n_unusable_settlement, 0, "manuale p. 22"))
        ver = (cand.get("symbol_ok", 0) / n) if n else 0.0
        need_root = bool(self.c["sample"]["roots"]) and self.c["sample"]["enabled"]
        ch.append(_check("C4_symbol_root", "radice del contratto verificata dal simbolo (data, C/P, strike coerenti)",
                         (not need_root) or ver >= st["min_symbol_verified_share"], ver, st["min_symbol_verified_share"],
                         "formato del simbolo non documentato: controllo incrociato con exdate/cp_flag/strike_price"))
        bad_spxw = sum(v for k, v in root_settle.items() if k.startswith("SPXW|AM"))
        bad_spx = sum(v for k, v in root_settle.items() if k.startswith("SPX|PM|ind=blank"))
        ch.append(_check("C5_cboe_consistency", "SPXW decodificate PM; SPX mensili (indicatore vuoto) decodificate AM",
                         bad_spxw == 0 and bad_spx == 0, {"SPXW_as_AM": bad_spxw, "SPX_monthly_as_PM": bad_spx}, 0,
                         "specifiche Cboe SPX/SPXW; manuale p. 20"))
        ns = len(out)
        ch.append(_check("C6_sample_nonempty", "campione non vuoto", ns > 0, ns, ">0", "configurazione"))
        non_eu = sum(v for k, v in crosstab.items() if k.startswith("exercise=") and k != "exercise=european")
        ch.append(_check("C7_european", "tutte le opzioni del campione europee (Exercise Style = E)", non_eu == 0, non_eu,
                         0, "manuale p. 17; specifiche Cboe"))
        non_idx = sum(v for k, v in crosstab.items() if k.startswith("index_flag=") and k not in ("index_flag=1", "index_flag=None"))
        ch.append(_check("C8_index_flag", "index_flag = 1 per il sottostante del campione", non_idx == 0, non_idx, 0,
                         "manuale p. 6"))
        dates = {q.extra["record"]["obs_date"] for q in out}
        no_curve = sorted(d for d in dates if date.fromisoformat(d) not in curves.curves)
        dmax = self.c["sample"]["dte_max"]
        short_curve = sorted(d for d in dates if date.fromisoformat(d) in curves.curves and dmax is not None
                             and curves.curves[date.fromisoformat(d)][-1][0] < dmax + 1)
        ch.append(_check("C9_curve_coverage", "curva zero valida per ogni data del campione e fino a dte_max",
                         not no_curve and not short_curve, {"dates_without_curve": no_curve,
                                                            "dates_curve_too_short": short_curve}, [], "manuale p. 23"))
        fm = (crosstab.get("forward=matched", 0) / ns) if ns else 0.0
        ch.append(_check("C10_forward_match", "quota di opzioni del campione con forward abbinato (chiave completa)",
                         fm >= st["min_forward_match_share"], fm, st["min_forward_match_share"], "manuale p. 22"))
        return ch

    def _quote(self, r, curves, fwd, basis):
        c = self.c
        flags = []
        secid = _code(r.get("secid"))
        if secid is None:
            raise ValueError("secid mancante")
        obs = parse_date(r.get("date"), c["date_formats"])
        exd = parse_date(r.get("exdate"), c["date_formats"])
        strike_raw = _num(r.get("strike_price"))
        strike = strike_raw / c["strike_divisor"] if strike_raw is not None else None
        bid, ask = _num(r.get("best_bid")), _num(r.get("best_offer"))
        csize = _num(r.get("contract_size"))
        if c["prices_per_contract"]:
            if not (csize and csize > 0):
                raise ValueError("prices_per_contract=true ma contract_size mancante")
            bid = bid / csize if bid is not None else None
            ask = ask / csize if ask is not None else None
        if csize is not None and c["expected_contract_size"] and csize != c["expected_contract_size"]:
            flags.append("NONSTANDARD_CONTRACT_SIZE")
        cp = _code(r.get("cp_flag"))
        opt_type = {"C": "call", "P": "put"}.get(cp, (cp or "").lower())
        style = parse_exercise(r.get("exercise_style"), c["exercise"])
        st, sflag, sdet = parse_settlement([(f, r.get(f)) for f in c["settlement"]["options_fields"] if f in r],
                                           c["settlement"])
        if sflag:
            flags.append(sflag)
        root, root_check = verify_root(r.get("symbol"), exd, cp, strike_raw)
        ex_eff = exd
        if exd.weekday() == 5:
            rule = c["saturday_expiry"]
            if rule == "previous_friday":
                ex_eff = exd - timedelta(days=1)
                flags.append("SATURDAY_EXPIRY_ADJUSTED")
            elif rule == "keep":
                flags.append("SATURDAY_EXPIRY_KEPT")
            else:
                flags.append("SATURDAY_EXPIRY_REJECTED")
        early = c["early_close"]
        if obs.isoformat() in early:
            flags.append("EARLY_CLOSE_OBSERVATION")        # orario di rilevazione OM in quel giorno non documentato
        qt = self._time(obs, c["quote_time"])
        pm_clock = c["pm_expiry_time"]
        if st == "PM" and ex_eff.isoformat() in early:
            pm_clock = early[ex_eff.isoformat()]
            flags.append("EARLY_CLOSE_EXPIRY")
        ex = self._time(ex_eff, c["am_expiry_time"] if st == "AM" else pm_clock)
        T = (ex - qt).total_seconds() / (365.0 * 24 * 3600)
        F, fattrs, fflag = (None, None, "FORWARD_NOT_MATCHED") if st is None else fwd.get((secid, obs, exd, st))
        f_opt = _num(r.get("forward_price"))
        src = c["forward_source"]
        forward, fsource = None, None
        if src == "option_table":
            forward, fsource = f_opt, "option_table"
        elif fflag is None:
            forward, fsource = F, "forward_table"
        elif fflag == "FORWARD_AMBIGUOUS":
            flags.append(fflag)
        elif src == "forward_table_then_option_table" and f_opt is not None and st is not None:
            forward, fsource = f_opt, "option_table"
            flags.append("FORWARD_FROM_OPTION_TABLE")
        else:
            flags.append(fflag)
        if fflag is None and f_opt is not None and F is not None and abs(f_opt - F) > c["forward_mismatch_rel_tol"] * abs(F):
            flags.append("FORWARD_MISMATCH_OPTION_TABLE")
        if fattrs:
            if fattrs["exercise_raw"] is not None and fattrs["exercise_style"] != style:
                flags.append("EXERCISE_CONFLICT")
            for k in ("div_convention", "index_flag"):
                if fattrs[k] is not None and k in r and _code(r.get(k)) is not None and _code(r.get(k)) != fattrs[k]:
                    flags.append("FORWARD_ATTRIBUTE_MISMATCH")
                    break
        D, rate = None, None
        if T > 0:
            rate, cflag = curves.rate(obs, T * basis)
            if cflag:
                flags.append(cflag)
            if rate is not None:
                D = math.exp(-rate * T)
        om_iv = _num(r.get("impl_volatility"))
        if om_iv is not None and (om_iv <= 0 or abs(om_iv - OM_IV_SENTINEL) < 1e-9):
            om_iv = None
        if om_iv is None:
            flags.append("OM_IV_MISSING")
        record = dict(secid=secid, optionid=_code(r.get("optionid")),
                      symbol=None if _blank(r.get("symbol")) else str(r.get("symbol")).strip(),
                      root=root, root_check=root_check, obs_date=obs.isoformat(), exdate=exd.isoformat(),
                      dte=(exd - obs).days, settlement_ampm=st, settlement_detail=sdet or None,
                      forward_source_om=fsource, forward_option_table=f_opt, zero_rate=rate, om_impl_volatility=om_iv,
                      volume=_num(r.get("volume")), open_interest=_num(r.get("open_interest")), contract_size=csize,
                      index_flag=_code(r.get("index_flag")), expiry_indicator=_code(r.get("expiry_indicator")),
                      div_convention=_code(r.get("div_convention")), strike_price_raw=strike_raw)
        return OptionQuote(instrument_id=str(record["optionid"]), underlying=f"secid:{secid}", quote_time=qt, expiry=ex,
                           option_type=opt_type, strike=strike, currency=c["currency"], exercise_style=style,
                           bid=bid, ask=ask, forward=forward, discount_factor=D, contract_multiplier=1.0,
                           source=SOURCE, extra={"adapter_flags": flags, "record": record})


def annotate(records):
    """Confronto diagnostico con l'IV di OptionMetrics (convenzioni OM proprie: differenze piccole attese)."""
    for rec in records:
        s, o = rec.get("sigma_mid"), rec.get("om_impl_volatility")
        rec["om_iv_diff_mid"] = (s - o) if (s is not None and o is not None) else None
    return records


def run_controls(records, solvers):
    """Controlli numerici: stessa quotazione media invertita con altri solver (es. brent, thiophene_core)."""
    from t1_system.engine.api import implied_volatility
    summary = {}
    for sv in solvers:
        diffs, n_fail = [], 0
        for rec in records:
            if rec.get("status_mid") != "OK" or rec.get("sigma_mid") is None:
                continue
            r = implied_volatility(rec["option_type"], rec["price_mid"], rec["forward"], rec["strike"], rec["T"],
                                   rec["discount_factor"], solver=sv)
            ok = math.isfinite(r.sigma)
            rec[f"sigma_mid_{sv}"] = r.sigma if ok else None
            rec[f"status_mid_{sv}"] = r.status
            if ok:
                diffs.append(abs(r.sigma - rec["sigma_mid"]))
            else:
                n_fail += 1
        diffs.sort()
        summary[sv] = dict(n=len(diffs), n_not_finite=n_fail, max_abs_diff=diffs[-1] if diffs else None,
                           p99_abs_diff=diffs[int(0.99 * (len(diffs) - 1))] if diffs else None)
    return summary


def post_checks(records, controls, c):
    st = c["strict"]
    sel = [r for r in records if r.get("selected") and not r.get("blocking")]
    n = len(sel)
    above = sum(1 for r in records if r.get("selected") and "ABOVE_UPPER_BOUND" in (r.get("flags") or ""))
    sig = [r["sigma_mid"] for r in sel if r.get("sigma_mid") is not None]
    dif = [abs(r["om_iv_diff_mid"]) for r in sel if r.get("om_iv_diff_mid") is not None]
    ch = [
        _check("P1_prices_per_unit", "quota di quotazioni selezionate sopra il limite di non arbitraggio "
               "(prezzi per contratto o unità errate)", n > 0 and above / max(1, n + above) <= st["max_above_upper_share"],
               above / max(1, n + above), st["max_above_upper_share"], "manuale p. 35 (mid in Black-Scholes)"),
        _check("P2_sigma_plausible", "mediana di sigma_mid nell'intervallo plausibile",
               bool(sig) and st["sigma_median_range"][0] <= median(sig) <= st["sigma_median_range"][1],
               median(sig) if sig else None, st["sigma_median_range"], "controllo di plausibilità"),
        _check("P3_om_iv_agreement", "mediana di |sigma_mid - impl_volatility OM| (convenzioni di T, tasso, forward)",
               bool(dif) and median(dif) <= st["max_median_abs_om_iv_diff"], median(dif) if dif else None,
               st["max_median_abs_om_iv_diff"], "manuale p. 35 (OM inverte la stessa formula sul mid)"),
    ]
    for sv, s in controls.items():
        ch.append(_check(f"P4_control_{sv}", f"accordo del solver di controllo {sv} con production (max |diff|)",
                         s["n"] > 0 and s["max_abs_diff"] <= st["max_control_abs_diff"], s["max_abs_diff"],
                         st["max_control_abs_diff"], "controllo numerico"))
    return ch


def process(options_path, forward_path, zero_path, cfg, out_dir=None):
    """Adapter + pipeline + controlli + (facoltativo) esportazione. -> (records, manifest).

    In modalità strict, se un controllo fallisce: nessuna esportazione delle IV, solo
    `<out_dir>/t1_iv_optionmetrics_CHECKS_FAILED.json` (aggregati) e ConventionCheckFailed."""
    import json
    from t1_system.market.pipeline import export, run
    if cfg.get("forward_mode", "given") != "given":
        raise OptionMetricsSchemaError("con OptionMetrics forward_mode deve essere 'given' (forward e sconto dall'adapter)")
    ad = OptionMetricsAdapter(options_path, forward_path, zero_path, cfg)

    def fail(e):
        if out_dir is not None:
            Path(out_dir).mkdir(parents=True, exist_ok=True)
            (Path(out_dir) / "t1_iv_optionmetrics_CHECKS_FAILED.json").write_text(
                json.dumps({"error": str(e), **e.report}, indent=1, default=str), encoding="utf-8")
        raise e

    try:
        quotes = ad.fetch()
    except ConventionCheckFailed as e:
        fail(e)
    records, manifest = run(quotes, cfg)
    annotate(records)
    controls = run_controls(records, ad.c["controls"]["solvers"])
    checks_post = post_checks(records, controls, ad.c)
    manifest["optionmetrics"] = dict(ad.report, controls=controls, checks_post=checks_post)
    manifest["parse_errors"] = ad.parse_errors
    if ad.c["strict"]["enabled"] and any(ch["status"] == "FAIL" for ch in checks_post):
        rep = dict(ad._failure_report(), controls=controls, checks_post=checks_post,
                   flag_counts=manifest.get("flag_counts"))
        fail(ConventionCheckFailed(f"controlli a valle falliti: {[c_['id'] for c_ in checks_post if c_['status'] == 'FAIL']}", rep))
    if out_dir is not None:
        export(records, manifest, out_dir, stem="t1_iv_optionmetrics")
    return records, manifest
