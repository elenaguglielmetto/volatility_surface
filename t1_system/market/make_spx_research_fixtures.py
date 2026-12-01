"""Fixture SINTETICHE per la configurazione di ricerca SPX agosto 2025 (configs/spx_aug2025_research.toml).

    python -m t1_system.market.make_spx_research_fixtures

Scrive t1_system/market/fixtures/optionmetrics_spx_aug2025/ con le colonne esatte delle esportazioni WRDS e un file
truth.csv (solo test). NESSUN DATO REALE: livelli, prezzi, forward e curva sono inventati; SECID 108105 è usato solo
come identificativo. Il formato del simbolo ('SPXW 250808C6350000') è un'ipotesi sintetica: l'adapter accetta la radice
solo se il simbolo concorda con exdate, cp_flag e strike_price.

Contenuto: osservazioni 2025-08-01 e 2025-08-29 (primo e ultimo giorno del campione), più 2025-07-31 e 2025-09-02
(fuori periodo) e un SECID diverso. Per ogni osservazione catene SPXW PM ai bordi della finestra 7-90 giorni (6, 7, 90,
91 giorni) e interne, catene SPX AM mensili sulla stessa exdate delle SPXW PM del terzo venerdì, scadenze dopo il
cambio d'ora del 2/11/2025. Lo scenario atteso di ogni riga è derivato dalle stesse regole del campione.
"""
import csv
import math
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from t1_system.market.adapters import SyntheticChainAdapter
from t1_system.market.optionmetrics import TABLE_FIELDS

OUT = Path(__file__).resolve().parent / "fixtures" / "optionmetrics_spx_aug2025"
NY = ZoneInfo("America/New_York")
SECID, SPOT, DIV = "108105", 6350.0, 0.013
NODES = [1, 7, 14, 30, 60, 91, 182, 365]
PCT = [4.40, 4.38, 4.36, 4.33, 4.28, 4.20, 4.05, 3.90]      # percentuale, plausibile con fed funds 4.25-4.50%
_price = SyntheticChainAdapter()._price
RELS = [0.85, 0.90, 0.95, 0.975, 1.0, 1.025, 1.05, 1.10]
SAMPLE = dict(date_from=date(2025, 8, 1), date_to=date(2025, 8, 29), dte_min=7, dte_max=90)


def smile(K, F):
    k = math.log(K / F)
    return max(0.06, 0.15 - 0.45 * k + 1.2 * k * k)


def instant(d, hh, mm):
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=NY).astimezone(timezone.utc)


def rate_at(t):
    if t <= NODES[0]:
        return PCT[0] / 100
    for j in range(1, len(NODES)):
        if t <= NODES[j]:
            w = (t - NODES[j - 1]) / (NODES[j] - NODES[j - 1])
            return (PCT[j - 1] + w * (PCT[j] - PCT[j - 1])) / 100
    raise ValueError


def market(obs, exd, am):
    T = ((instant(exd, 9, 30) if am else instant(exd, 16, 0)) - instant(obs, 15, 59)).total_seconds() / (365 * 24 * 3600)
    r = rate_at(T * 365)
    return T, math.exp(-r * T), round(SPOT * math.exp((r - DIV) * T), 6)


def expected_scenario(secid, obs, exd, root, am):
    """Stesso ordine di _sample_reason dell'adapter: secid, date, regolamento, radice, dte."""
    if secid != SECID:
        return "excluded:secid"
    if not (SAMPLE["date_from"] <= obs <= SAMPLE["date_to"]):
        return "excluded:date"
    if am:
        return "excluded:settlement_not_PM"
    if root != "SPXW":
        return "excluded:root_not_in_sample"
    dte = (exd - obs).days
    if dte < SAMPLE["dte_min"]:
        return "excluded:dte_below_min"
    if dte > SAMPLE["dte_max"]:
        return "excluded:dte_above_max"
    return "in_sample"


def build():
    opts, fwds, truth, zero = [], [], [], []
    for d in (date(2025, 7, 31), date(2025, 8, 1), date(2025, 8, 29), date(2025, 9, 2)):
        zero += [dict(date=d.isoformat(), days=str(n), rate=f"{p:.4f}") for n, p in zip(NODES, PCT)]
    oid = 60000000

    def chain(obs, exd, root, am, ind, secid=SECID):
        nonlocal oid
        T, D, F = market(obs, exd, am)
        fwds.append(dict(secid=secid, date=obs.isoformat(), expiration=exd.isoformat(), amsettlement="1" if am else "0",
                         forwardprice=repr(F), div_convention="I", exercise_style="E", am_set_flag="1" if am else "0",
                         ticker="SPX", index_flag="1"))
        scenario = expected_scenario(secid, obs, exd, root, am)
        for rel in RELS:
            K = round(SPOT * rel / 5) * 5.0
            sig = smile(K, F)
            for cp in ("C", "P"):
                mid = _price("call" if cp == "C" else "put", F, K, T, sig, D)
                oid += 1
                kc = int(round(K * 1000))
                opts.append(dict(secid=secid, date=obs.isoformat(), optionid=str(oid),
                                 symbol=f"{root} {exd:%y%m%d}{cp}{kc}", exdate=exd.isoformat(), cp_flag=cp,
                                 strike_price=str(kc), best_bid=repr(mid * 0.99), best_offer=repr(mid * 1.01),
                                 volume="25", open_interest="1000", impl_volatility=repr(sig), exercise_style="E",
                                 index_flag="1", am_set_flag="1" if am else "0", am_settlement="1" if am else "0",
                                 forward_price=repr(F), contract_size="100", expiry_indicator=ind, div_convention="I"))
                truth.append(dict(optionid=str(oid), scenario=scenario, sigma_true=repr(sig), forward=repr(F),
                                  dte=str((exd - obs).days)))

    a1, a29 = date(2025, 8, 1), date(2025, 8, 29)
    # primo giorno del campione (venerdì 1/8/2025)
    chain(a1, date(2025, 8, 7), "SPXW", False, "d")        # 6 giorni: escluso
    chain(a1, date(2025, 8, 8), "SPXW", False, "w")        # 7 giorni: incluso (estremo)
    chain(a1, date(2025, 8, 15), "SPXW", False, "")        # terzo venerdì, PM
    chain(a1, date(2025, 8, 15), "SPX", True, "")          # terzo venerdì, AM: escluso (stessa exdate)
    chain(a1, date(2025, 8, 29), "SPXW", False, "m")
    chain(a1, date(2025, 9, 19), "SPXW", False, "")
    chain(a1, date(2025, 9, 19), "SPX", True, "")
    chain(a1, date(2025, 10, 30), "SPXW", False, "d")      # 90 giorni: incluso (estremo)
    chain(a1, date(2025, 10, 31), "SPXW", False, "m")      # 91 giorni: escluso
    # ultimo giorno del campione (venerdì 29/8/2025)
    chain(a29, date(2025, 9, 5), "SPXW", False, "w")       # 7 giorni
    chain(a29, date(2025, 9, 19), "SPXW", False, "")
    chain(a29, date(2025, 9, 19), "SPX", True, "")
    chain(a29, date(2025, 10, 31), "SPXW", False, "m")
    chain(a29, date(2025, 11, 21), "SPXW", False, "")      # dopo il cambio d'ora (EST)
    chain(a29, date(2025, 11, 26), "SPXW", False, "d")     # 89 giorni, EST
    chain(a29, date(2025, 12, 19), "SPXW", False, "")      # 112 giorni: escluso
    # fuori periodo e altro sottostante
    chain(date(2025, 7, 31), date(2025, 8, 29), "SPXW", False, "m")
    chain(date(2025, 9, 2), date(2025, 9, 19), "SPXW", False, "")
    chain(a1, date(2025, 8, 29), "SPXW", False, "m", secid="990001")
    return opts, fwds, zero, truth


def write(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    opts, fwds, zero, truth = build()
    write(OUT / "option_prices.csv", opts, TABLE_FIELDS["options"])
    write(OUT / "forward_price.csv", fwds, TABLE_FIELDS["forward"])
    write(OUT / "zero_curve.csv", zero, TABLE_FIELDS["zero"])
    write(OUT / "truth.csv", truth, ["optionid", "scenario", "sigma_true", "forward", "dte"])
    (OUT / "README.md").write_text(
        "# Fixture SINTETICHE: configurazione di ricerca SPX agosto 2025\n\nNessun dato reale. Generate da "
        "`t1_system/market/make_spx_research_fixtures.py`. Le tre tabelle hanno le colonne esatte delle esportazioni "
        "WRDS; `truth.csv` serve solo ai test. Livelli, prezzi, forward e curva sono inventati; il formato del simbolo è "
        "un'ipotesi sintetica (vedi docs/T1_OPTIONMETRICS.md).\n", encoding="utf-8")
    print(f"scritte {len(opts)} opzioni, {len(fwds)} forward, {len(zero)} nodi in {OUT}")


if __name__ == "__main__":
    main()
