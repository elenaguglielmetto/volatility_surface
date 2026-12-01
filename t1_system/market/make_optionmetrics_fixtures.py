"""Genera fixture COMPLETAMENTE SINTETICHE nel formato delle esportazioni WRDS OptionMetrics IvyDB US.

    python -m t1_system.market.make_optionmetrics_fixtures

Scrive t1_system/market/fixtures/optionmetrics/:
  option_prices.csv   colonne esattamente come la tabella Option Prices (nomi verificati in WRDS)
  forward_price.csv   colonne esattamente come la tabella Forward Price
  zero_curve.csv      colonne esattamente come la tabella Zero Coupon Yield Curve
  truth.csv           SOLO per i test (non è un'esportazione WRDS): sigma vera, scenario e flag attesi per optionid

NESSUN DATO REALE: secid fittizio (990001), ticker 'SYNTHIDX', prezzi da uno smile parametrico noto. Le convenzioni
usate per generare i prezzi (orari, curva, AM/PM) sono quelle di configs/optionmetrics_default.toml, ricalcolate qui
in modo indipendente dall'adapter: il test end-to-end verifica che l'adapter le applichi davvero.
"""
import csv
import math
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from t1_system.market.adapters import SyntheticChainAdapter
from t1_system.market.optionmetrics import TABLE_FIELDS

OUT = Path(__file__).resolve().parent / "fixtures" / "optionmetrics"
NY = ZoneInfo("America/New_York")
SECID, TICKER, SPOT, DIV = "990001", "SYNTHIDX", 5000.0, 0.015
D1, D2, D3 = date(2026, 3, 2), date(2026, 3, 3), date(2026, 3, 4)   # curva valida / non valida / assente
CURVE_DAYS = [7, 14, 30, 60, 91, 182, 365, 730]
CURVE_PCT = [3.90, 3.95, 4.00, 4.05, 4.10, 4.15, 4.20, 4.25]          # percentuale, capitalizzazione continua
_price = SyntheticChainAdapter()._price                               # Black via Jäckel (t1_lbr), già validato


def smile(K, F):
    k = math.log(K / F)
    return max(0.05, 0.20 - 0.30 * k + 0.80 * k * k)


def instant(d, hh, mm):
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=NY).astimezone(timezone.utc)


def rate_at(t_days):
    if t_days <= CURVE_DAYS[0]:
        return CURVE_PCT[0] / 100
    for j in range(1, len(CURVE_DAYS)):
        if t_days <= CURVE_DAYS[j]:
            w = (t_days - CURVE_DAYS[j - 1]) / (CURVE_DAYS[j] - CURVE_DAYS[j - 1])
            return (CURVE_PCT[j - 1] + w * (CURVE_PCT[j] - CURVE_PCT[j - 1])) / 100
    raise ValueError("oltre la curva")


def market(obs, exd_eff, am):
    """T (ACT/365F tra istanti NY), D dalla curva, F = S exp((r - q) T) arrotondato a 1e-6 come in un'esportazione."""
    T = (instant(exd_eff, 9, 30) if am else instant(exd_eff, 16, 0)) - instant(obs, 15, 59)   # quotazioni 15:59 ET
    T = T.total_seconds() / (365 * 24 * 3600)
    r = rate_at(T * 365)
    return T, math.exp(-r * T), round(SPOT * math.exp((r - DIV) * T), 6)


def opt_row(oid, obs, exd, cp, K, bid, ask, am=True, **over):
    row = dict(secid=SECID, date=obs.isoformat(), optionid=str(oid), symbol=f"{TICKER} {exd:%y%m%d}{cp}{K:g}",
               exdate=exd.isoformat(), cp_flag=cp, strike_price=str(int(round(K * 1000))), best_bid=repr(bid),
               best_offer=repr(ask), volume="10", open_interest="100", impl_volatility="", exercise_style="E",
               index_flag="1", am_set_flag="1" if am else "0", am_settlement="1" if am else "0", forward_price="",
               contract_size="100", expiry_indicator="" if am else "w", div_convention="I")
    row.update(over)
    return row


def fwd_row(obs, exd, F, am=True, **over):
    row = dict(secid=SECID, date=obs.isoformat(), expiration=exd.isoformat(), amsettlement="1" if am else "0",
               forwardprice=repr(F), div_convention="I", exercise_style="E", am_set_flag="1" if am else "0",
               ticker=TICKER, index_flag="1")
    row.update(over)
    return row


def build():
    opts, fwds, truth = [], [], []
    zero = [dict(date=D1.isoformat(), days=str(d), rate=f"{r:.4f}") for d, r in zip(CURVE_DAYS, CURVE_PCT)]
    zero += [dict(date=D2.isoformat(), days=str(d), rate=f"{r:.4f}") for d, r in zip(CURVE_DAYS, CURVE_PCT)]
    zero.append(dict(date=D2.isoformat(), days="7", rate="4.5000"))     # nodo duplicato con tasso diverso -> D2 non valida
    oid = 100000

    def chain(obs, exd, am, rels, exd_eff=None, scenario="regular", extra_flags=()):
        nonlocal oid
        T, D, F = market(obs, exd_eff or exd, am)
        fwds.append(fwd_row(obs, exd, F, am))
        for rel in rels:
            K = round(SPOT * rel, 2)
            sig = smile(K, F)
            for cp in ("C", "P"):
                mid = _price("call" if cp == "C" else "put", F, K, T, sig, D)
                oid += 1
                opts.append(opt_row(oid, obs, exd, cp, K, mid * 0.99, mid * 1.01, am, forward_price=repr(F),
                                    impl_volatility=repr(sig)))
                truth.append(dict(optionid=str(oid), scenario=scenario, sigma_true=repr(sig),
                                  expected_flags=";".join(extra_flags)))
        return T, D, F

    rels = [0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.2]
    chain(D1, date(2026, 3, 20), True, rels)                            # mensile AM
    chain(D1, date(2026, 3, 20), False, rels)                           # settimanale PM, stessa exdate: forward diverso
    chain(D1, date(2026, 3, 6), False, [0.97, 1.0, 1.03], extra_flags=("CURVE_EXTRAPOLATED_SHORT",))  # 4 giorni < 7
    T3, D3_, F3 = chain(D1, date(2026, 6, 19), True, rels)              # trimestrale AM
    chain(D1, date(2026, 3, 21), True, [0.95, 1.0, 1.05], exd_eff=date(2026, 3, 20), scenario="saturday_expiry",
          extra_flags=("SATURDAY_EXPIRY_ADJUSTED",))                    # exdate di sabato (convenzione storica)

    # ---- casi avversi (strike distinti per non interferire con la selezione OTM)
    def adv(scenario, flags, obs=D1, exd=date(2026, 6, 19), cp="C", K=5000.0, bid=50.0, ask=51.0, am=True, **over):
        nonlocal oid
        oid += 1
        over = {"forward_price": repr(F3), "impl_volatility": "0.2", **over}
        opts.append(opt_row(900000 + oid, obs, exd, cp, K, bid, ask, am, **over))
        truth.append(dict(optionid=str(900000 + oid), scenario=scenario, sigma_true="", expected_flags=";".join(flags)))

    sig_k = smile(5015.0, F3)
    p_ok = _price("call", F3, 5015.0, T3, sig_k, D3_)
    adv("american", ["MODEL_INCOMPATIBLE", "EXERCISE_CONFLICT"], K=5065.0, exercise_style="A")
    adv("exercise_missing", ["MODEL_INCOMPATIBLE"], K=5075.0, exercise_style="")
    # am_set_flag non è documentato nel manuale: non entra nel regolamento (solo tabulato nel manifest)
    adv("am_set_flag_disagrees", [], K=5085.0, am_settlement="1", am_set_flag="0")
    adv("settlement_missing", ["SETTLEMENT_UNKNOWN", "FORWARD_NOT_MATCHED"], K=5095.0, am_settlement="", am_set_flag="")
    adv("settlement_code_unknown", ["SETTLEMENT_UNKNOWN"], K=5105.0, am_settlement="X", am_set_flag="X")
    # AM sull'exdate 2026-03-13: nella tabella forward c'è solo il PM -> mai combinati
    _, _, F13pm = market(D1, date(2026, 3, 13), False)
    fwds.append(fwd_row(D1, date(2026, 3, 13), F13pm, am=False))
    adv("am_option_only_pm_forward", ["FORWARD_NOT_MATCHED", "NO_FORWARD"], exd=date(2026, 3, 13), K=5000.0,
        bid=30.0, ask=31.0)
    # stessa chiave forward due volte con valori diversi
    fwds.append(fwd_row(D1, date(2026, 4, 17), 5010.0))
    fwds.append(fwd_row(D1, date(2026, 4, 17), 5011.0))
    adv("forward_ambiguous", ["FORWARD_AMBIGUOUS", "NO_FORWARD"], exd=date(2026, 4, 17), K=5000.0, bid=60.0, ask=61.0)
    adv("crossed", ["CROSSED_QUOTE"], K=5025.0, bid=52.0, ask=50.0)
    adv("zero_bid", ["ZERO_BID"], K=7000.0, bid=0.0, ask=0.05)
    adv("curve_invalid_date", ["CURVE_INVALID", "NO_DISCOUNT"], obs=D2)
    adv("curve_missing_date", ["CURVE_MISSING_DATE", "NO_DISCOUNT"], obs=D3)
    adv("expired", ["EXPIRED"], exd=date(2026, 2, 27))
    adv("forward_mismatch_option_table", ["FORWARD_MISMATCH_OPTION_TABLE"], K=5015.0, bid=p_ok * 0.99,
        ask=p_ok * 1.01, forward_price=repr(F3 * 1.01))
    adv("below_intrinsic", ["BELOW_INTRINSIC"], K=2500.0, bid=1000.0, ask=1001.0)
    adv("nonstandard_contract_size", ["NONSTANDARD_CONTRACT_SIZE"], cp="P", K=4985.0, contract_size="50")
    adv("om_iv_sentinel", ["OM_IV_MISSING"], K=5045.0, impl_volatility="-99.99")
    adv("invalid_cp_flag", ["INVALID_OPTION_TYPE"], cp="X", K=5055.0)
    adv("strike_missing", ["MISSING_FIELD"], K=5135.0, strike_price="")
    adv("div_convention_mismatch", ["FORWARD_ATTRIBUTE_MISMATCH"], K=5115.0, div_convention="Z")
    fwds.append(fwd_row(D1, date(2028, 12, 15), 5300.0))               # scadenza oltre l'ultimo nodo (730 giorni)
    adv("beyond_curve", ["CURVE_OUT_OF_RANGE", "NO_DISCOUNT"], exd=date(2028, 12, 15), K=5125.0, bid=600.0, ask=610.0)
    adv("bad_date", [], K=5145.0, exdate="2026-13-45")                 # -> parse_errors (riga non convertibile)
    return opts, fwds, zero, truth


def write(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    assert date(2028, 12, 15).weekday() != 5 and date(2026, 3, 21).weekday() == 5
    opts, fwds, zero, truth = build()
    write(OUT / "option_prices.csv", opts, TABLE_FIELDS["options"])
    write(OUT / "forward_price.csv", fwds, TABLE_FIELDS["forward"])
    write(OUT / "zero_curve.csv", zero, TABLE_FIELDS["zero"])
    write(OUT / "truth.csv", truth, ["optionid", "scenario", "sigma_true", "expected_flags"])
    (OUT / "README.md").write_text(
        "# Fixture OptionMetrics SINTETICHE\n\nNessun dato reale. Generate da `t1_system/market/make_optionmetrics_fixtures.py`.\n"
        "Le prime tre tabelle hanno esattamente le colonne delle esportazioni WRDS (Option Prices, Forward Price, Zero Coupon\n"
        "Yield Curve); `truth.csv` serve solo ai test (sigma vera, scenario, flag attesi). secid 990001 e ticker SYNTHIDX\n"
        "sono fittizi. I valori dei campi con semantica non verificata (codici AM/PM, div_convention, expiry_indicator,\n"
        "index_flag, unità dei tassi) seguono le ipotesi DA CONFERMARE di `configs/optionmetrics_default.toml`.\n",
        encoding="utf-8")
    print(f"scritte {len(opts)} opzioni, {len(fwds)} forward, {len(zero)} nodi di curva in {OUT}")


if __name__ == "__main__":
    main()
