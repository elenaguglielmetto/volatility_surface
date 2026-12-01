"""Pipeline dati di mercato -> volatilità implicite (batch), con flag diagnostici ed esportazioni riproducibili.

    from t1_system.market.pipeline import run, load_config
    records, manifest = run(adapter.fetch(), load_config())

Passi: validazione -> forward/sconto per (sottostante, scadenza) -> selezione (lati, solo OTM, filtri) ->
inversione con il motore (t1_system.engine.api, nessun calcolo numerico qui) -> record + manifest.
"""
import hashlib
import json
import math
import tomllib
from collections import Counter, defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from t1_system.engine.api import ENGINE_VERSION, implied_volatility
from t1_system.market import forward as FW
from t1_system.market.validation import FLAG_DOC, is_blocking, validate

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "configs" / "market_default.toml"


def load_config(path=None):
    with open(path or DEFAULT_CONFIG, "rb") as f:
        return tomllib.load(f)


def _finite(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def _side_prices(q):
    mid = q.mid if _finite(q.mid) else (0.5 * (q.bid + q.ask) if _finite(q.bid) and _finite(q.ask) and q.ask >= q.bid else None)
    return {"bid": q.bid if _finite(q.bid) else None, "ask": q.ask if _finite(q.ask) else None, "mid": mid}


def _quote_digest(quotes):
    canon = [{k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in asdict(q).items() if k != "extra"}
             for q in quotes]
    return hashlib.sha256(json.dumps(canon, sort_keys=True, default=str).encode()).hexdigest()


def run(quotes, cfg, as_of=None):
    quotes = list(quotes)
    # flag di validazione + flag emessi dall'adapter (es. OptionMetrics: regolamento AM/PM, curva zero, join forward)
    flags = {id(q): validate(q, cfg, q.extra.get("assumed_utc", False)) +
             [f for f in q.extra.get("adapter_flags", [])] for q in quotes}
    if cfg.get("stale_after_seconds") and as_of is not None:
        for q in quotes:
            if q.quote_time and (as_of - q.quote_time).total_seconds() > cfg["stale_after_seconds"]:
                flags[id(q)].append("STALE_QUOTE")
    # forward e sconto per gruppo (solo quotazioni senza errori strutturali)
    groups = defaultdict(list)
    for q in quotes:
        if not {"MISSING_FIELD", "EXPIRED", "NON_POSITIVE_STRIKE"} & set(flags[id(q)]):
            groups[(q.underlying, q.expiry, q.quote_time)].append(q)
    fwd = {}
    for key, g in groups.items():
        fwd[key] = FW.resolve(g, cfg.get("forward_mode", "auto"))
    # selezione OTM: per ogni strike con entrambe le gambe valide si tiene quella OTM
    selected = {}
    for key, g in groups.items():
        F = fwd[key][0]
        by_k = defaultdict(list)
        for q in g:
            by_k[q.strike].append(q)
        for k, legs in by_k.items():
            for q in legs:
                selected[id(q)] = True
            if cfg.get("otm_only", True) and F is not None and len(legs) >= 2:
                good = [q for q in legs if not is_blocking(flags[id(q)])]
                if len({q.option_type for q in good}) == 2:
                    otm_type = "call" if k >= F else "put"
                    for q in good:
                        if q.option_type != otm_type:
                            selected[id(q)] = False
    records = []
    for q in quotes:
        fl = list(flags[id(q)])
        key = (q.underlying, q.expiry, q.quote_time)
        F, D, finfo = fwd.get(key, (None, None, {}))
        rec = dict(instrument_id=q.instrument_id, underlying=q.underlying, option_type=q.option_type, strike=q.strike,
                   expiry=q.expiry.isoformat() if q.expiry else None,
                   quote_time=q.quote_time.isoformat() if q.quote_time else None,
                   T=q.T if (q.expiry and q.quote_time) else None, currency=q.currency,
                   exercise_style=q.exercise_style, forward=F, discount_factor=D,
                   forward_source=finfo.get("forward_source"), selected=bool(selected.get(id(q), False)),
                   source=q.source)
        for k_, v_ in q.extra.get("record", {}).items():   # campi informativi dell'adapter (mai sovrascrivono i core)
            rec.setdefault(k_, v_)
        if key in fwd:
            if F is None:
                fl.append("NO_FORWARD")
            elif not (F > 0 and math.isfinite(F)):
                fl.append("INVALID_FORWARD")
            if D is None:
                fl.append("NO_DISCOUNT")
            elif not (D > 0 and math.isfinite(D)):
                fl.append("INVALID_FORWARD")
        if not selected.get(id(q), False) and not is_blocking(fl):
            fl.append("NOT_SELECTED_ITM_LEG")
        prices = _side_prices(q)
        compute = (not is_blocking(fl)) and (selected.get(id(q), False) or cfg.get("compute_itm_legs", False))
        for side in cfg.get("sides", ["bid", "mid", "ask"]):
            p = prices.get(side)
            rec[f"price_{side}"] = p
            rec[f"sigma_{side}"] = None
            rec[f"status_{side}"] = None
            if not compute:
                rec[f"status_{side}"] = "NOT_COMPUTED"
                continue
            if p is None:
                rec[f"status_{side}"] = "NO_PRICE"
                continue
            if side == "bid" and p == 0:
                rec[f"sigma_{side}"], rec[f"status_{side}"] = 0.0, "ZERO_BID_LOWER_BOUND"   # IV denaro: limite 0
                continue
            r = implied_volatility(q.option_type, p, F, q.strike, q.T, D, solver=cfg.get("solver", "production"))
            rec[f"sigma_{side}"] = r.sigma if math.isfinite(r.sigma) else None
            rec[f"status_{side}"] = r.status
            for f_ in r.flags:
                if f_ not in fl:
                    fl.append(f_)
            if r.status in ("BELOW_INTRINSIC", "ABOVE_UPPER_BOUND") and r.status not in fl:
                fl.append(r.status)
            if side == "mid" or (side == cfg.get("sides", ["mid"])[0] and "mid" not in cfg.get("sides", [])):
                rec.update(x=r.x, c=r.c, residual=r.residual, kappa=r.kappa, est_rel_iv_error=r.est_rel_iv_error,
                           solver_path="+".join(r.path), itm_amplification=r.itm_amplification)
        if "sigma_bid" in rec and "sigma_ask" in rec and rec["sigma_bid"] is not None and rec["sigma_ask"] is not None:
            rec["iv_interval_width"] = rec["sigma_ask"] - rec["sigma_bid"]
        rec["flags"] = ";".join(fl)
        rec["blocking"] = is_blocking(fl)
        if "sigma_true" in q.extra:
            rec["sigma_true"] = q.extra["sigma_true"]
        if "scenario" in q.extra:
            rec["scenario"] = q.extra["scenario"]
        records.append(rec)
    manifest = dict(
        created_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), engine_version=ENGINE_VERSION,
        input_sha256=_quote_digest(quotes), n_quotes=len(quotes), config=cfg,
        config_sha256=hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest(),
        n_selected=sum(r["selected"] for r in records), n_blocking=sum(r["blocking"] for r in records),
        flag_counts=dict(Counter(f for r in records for f in r["flags"].split(";") if f)),
        status_counts={s: dict(Counter(r.get(f"status_{s}") for r in records)) for s in cfg.get("sides", [])},
        forward_info={f"{k[0]}|{k[1].isoformat()}": {"F": v[0], "D": v[1], **v[2]} for k, v in fwd.items()},
        flag_doc=FLAG_DOC,
    )
    return records, manifest


def export(records, manifest, out_dir, stem="t1_iv"):
    """CSV + JSON + Parquet dei record e manifest JSON (impronte di input, configurazione, motore)."""
    import pandas as pd
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(records)
    df.to_csv(out / f"{stem}.csv", index=False)
    df.to_parquet(out / f"{stem}.parquet", index=False)
    (out / f"{stem}.json").write_text(json.dumps(records, indent=1, default=str), encoding="utf-8")
    manifest = dict(manifest, outputs={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                       for p in (out / f"{stem}.csv", out / f"{stem}.json")})
    (out / f"{stem}_manifest.json").write_text(json.dumps(manifest, indent=1, default=str), encoding="utf-8")
    return out
