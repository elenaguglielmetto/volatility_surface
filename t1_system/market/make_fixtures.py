"""Genera le fixture CSV della pipeline (sintetiche, etichettate; NON sono dati di mercato reali).

    python -m t1_system.market.make_fixtures
Scrive t1_system/market/fixtures/{synthetic_chain.csv, adverse_chain.csv, malformed.csv}.
"""
import csv
from pathlib import Path

from t1_system.market.adapters import SyntheticChainAdapter

OUT = Path(__file__).resolve().parent / "fixtures"
COLS = ["instrument_id", "underlying", "quote_time", "expiry", "option_type", "strike", "currency", "exercise_style",
        "bid", "ask", "mid", "forward", "spot", "rate", "dividend_yield", "discount_factor", "contract_multiplier",
        "settlement", "scenario", "sigma_true"]


def write(path, quotes):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        for q in sorted(quotes, key=lambda q: q.instrument_id):
            row = {c: getattr(q, c, None) for c in COLS if hasattr(q, c)}
            row["quote_time"] = q.quote_time.isoformat()
            row["expiry"] = q.expiry.isoformat()
            row["scenario"] = q.extra.get("scenario", "")
            row["sigma_true"] = q.extra.get("sigma_true", "")
            w.writerow({k: ("" if v is None else v) for k, v in row.items()})


def main():
    OUT.mkdir(exist_ok=True)
    write(OUT / "synthetic_chain.csv", SyntheticChainAdapter(adverse=False).fetch())
    write(OUT / "adverse_chain.csv", [q for q in SyntheticChainAdapter(adverse=True).fetch()
                                      if q.extra.get("scenario") != "regular"])
    (OUT / "malformed.csv").write_text(
        ",".join(COLS) + "\n"
        "BAD-1,SYNTH,not-a-date,2026-12-16T15:00:00+00:00,call,100,EUR,european,1,1.1,,,100,0.03,0,,1,,malformed_time,\n"
        "BAD-2,SYNTH,2026-11-16T15:00:00,2026-12-16T15:00:00,call,abc,EUR,european,1,1.1,,,100,0.03,0,,1,,malformed_strike,\n"
        "OK-1,SYNTH,2026-11-16T15:00:00,2026-12-16T15:00:00,call,100,EUR,european,2.5,2.6,,,100,0.03,0,,1,,naive_time,\n",
        encoding="utf-8")
    print("fixture scritte in", OUT)


if __name__ == "__main__":
    main()
