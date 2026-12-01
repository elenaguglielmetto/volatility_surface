"""Punto d'ingresso unico di T1.

    python -m t1_system <comando> [opzioni]

Comandi:
  doctor     diagnosi dell'ambiente: dipendenze, file vendorizzati (impronte), corpus/grafo, backend del modello
  iv         volatilità implicita di UNA quotazione europea (motore di produzione, o --solver)
  batch      pipeline dati di mercato: CSV (--csv) o catena sintetica (--synthetic [--adverse]) -> esportazione
  optionmetrics  esportazioni WRDS OptionMetrics IvyDB US (--options, --forward, --zero) o fixture sintetiche
             (--synthetic [generic|spx_aug2025]) -> esportazione; stampa SOLO aggregati; codice 2 se un
             controllo di convenzione fallisce, 3 se gli input sono errati (docs/T1_OPTIONMETRICS.md)
  om-report  valutazione empirica finale dei risultati 'optionmetrics': accordo con OptionMetrics per gruppi,
             accuratezza contro mpmath, tempi dei solver; SOLO aggregati, risultati in sola lettura
  ask        domanda scientifica -> assistente (architettura di default: vedi DEFAULT_ARCHITECTURE) con prove,
             esecuzione reale dello strumento (--quote) e verifiche; backend: auto | cli | api | offline
  build      ricostruisce corpus, contesto CAG e grafo KAG dalle fonti
  bench      benchmark numerico (griglie LF2026 App. A.1 + stress test)
  selftest   esegue tutte le suite di test (t1_core, t1_baselines, t1_system)
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARCHITECTURE = "cag"        # scelta dalla valutazione arch_eval_v1 (2026-11-17): docs/T1_AI_ARCHITECTURE.md
PY = sys.executable


def _json(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False, default=lambda o: None if isinstance(o, float) and not math.isfinite(o) else str(o))


def cmd_doctor(a):
    import hashlib
    import importlib
    rep = {"python": sys.version.split()[0], "executable": PY, "packages": {}}
    for m in ("numpy", "scipy", "mpmath", "pandas", "pyarrow", "networkx", "pytest"):
        try:
            rep["packages"][m] = getattr(importlib.import_module(m), "__version__", "ok")
        except ImportError:
            rep["packages"][m] = "MANCANTE"
    arc = ROOT / "papers/code/LetsBeRational.7z"
    rep["lbr_r1520_archive_sha256_ok"] = arc.exists() and hashlib.sha256(arc.read_bytes()).hexdigest() == \
        "da2f6870b213e04ef35b4d309269ee5ce12be5830d9733e5f29542bf7b652470"
    src = ROOT / "third_party/LetsBeRational"   # copia GitHub: codice di Jäckel scaricato dall'utente
    sums = ROOT / "t1_lbr/LetsBeRational_r1520.sha256"
    rep["lbr_r1520_sources_sha256_ok"] = (src / "lets_be_rational.cpp").exists() and all(
        hashlib.sha256((src / f).read_bytes()).hexdigest() == h
        for h, f in (l.split(maxsplit=1) for l in sums.read_text().splitlines()))
    import t1_lbr
    rep["lbr_version"] = t1_lbr.VERSION
    data = ROOT / "t1_system/assistant/data"
    rep["assistant_data"] = {p: (data / p).exists() for p in ("corpus_chunks.json", "kag_graph.json", "cag_context.md")}
    from t1_system.engine.api import implied_volatility
    r = implied_volatility("call", 2.0, 100.0, 110.0, 1.0)
    rep["engine_smoke"] = {"status": r.status, "sigma": r.sigma}
    if not a.no_backends:
        from t1_system.assistant.backends import available_backends
        rep["model_backends"] = available_backends()
    print(_json(rep))


def cmd_iv(a):
    from t1_system.engine.api import implied_volatility
    r = implied_volatility(a.option_type, a.price, a.forward, a.strike, a.maturity, a.discount, solver=a.solver)
    print(_json(r.to_dict()))
    return 0 if r.status.startswith("OK") else 1


def cmd_batch(a):
    from t1_system.market.adapters import CSVAdapter, SyntheticChainAdapter
    from t1_system.market.pipeline import export, load_config, run
    cfg = load_config(a.config)
    if a.solver:
        cfg["solver"] = a.solver
    if a.csv:
        ad = CSVAdapter(a.csv, prices_per_contract=a.prices_per_contract)
    else:
        ad = SyntheticChainAdapter(adverse=a.adverse)
    recs, man = run(ad.fetch(), cfg)
    if getattr(ad, "parse_errors", None):
        man["parse_errors"] = ad.parse_errors
    out = export(recs, man, a.out)
    print(_json({"output_dir": str(out), "n_quotes": man["n_quotes"], "n_selected": man["n_selected"],
                 "n_blocking": man["n_blocking"], "status_mid": man["status_counts"].get("mid"),
                 "parse_errors": len(man.get("parse_errors", []))}))


def cmd_optionmetrics(a):
    """Codici di uscita: 0 OK; 2 controlli di convenzione falliti (nessuna IV esportata); 3 errore negli input.
    Stampa SOLO aggregati (mai righe di dati)."""
    from t1_system.market.optionmetrics import HINTS, ConventionCheckFailed, OptionMetricsSchemaError, process
    from t1_system.market.pipeline import load_config
    cfg = load_config(a.config or ROOT / "t1_system/configs/optionmetrics_default.toml")
    if a.solver:
        cfg["solver"] = a.solver
    if a.synthetic:
        fx = ROOT / "t1_system/market/fixtures" / {"generic": "optionmetrics", "spx_aug2025": "optionmetrics_spx_aug2025"}[a.synthetic]
        paths = (fx / "option_prices.csv", fx / "forward_price.csv", fx / "zero_curve.csv")
    else:
        if not (a.options and a.forward and a.zero):
            raise SystemExit("servono --options, --forward e --zero (oppure --synthetic)")
        paths = tuple(Path(x).expanduser() for x in (a.options, a.forward, a.zero))
    missing = [str(x) for x in paths if not Path(x).is_file()]
    if missing:
        print(_json({"status": "INPUT_ERROR", "message": "file non trovati", "missing_files": missing}))
        return 3
    try:
        recs, man = process(*paths, cfg, out_dir=Path(a.out).expanduser())
    except OptionMetricsSchemaError as e:
        print(_json({"status": "INPUT_ERROR", "message": str(e),
                     "hint": "controlla di aver selezionato tutti i campi indicati in docs/T1_OPTIONMETRICS.md §1"}))
        return 3
    except ConventionCheckFailed as e:
        rep = e.report
        checks = rep.get("checks_pre", []) + rep.get("checks_post", [])
        failed = [{"id": c["id"], "description": c["description"], "value": c["value"], "threshold": c["threshold"],
                   "hint": HINTS.get(c["id"], "")} for c in checks if c["status"] == "FAIL"]
        if not failed and rep.get("check"):
            failed = [{"id": rep["check"], "value": rep.get("median_raw_rate"),
                       "threshold": rep.get("expected_rate_range_decimal"), "hint": HINTS.get(rep["check"], "")}]
        print(_json({"status": "CHECKS_FAILED", "message": "elaborazione interrotta in modo sicuro: nessuna IV esportata",
                     "error": str(e), "failed_checks": failed,
                     "report_file": str(Path(a.out).expanduser().resolve() / "t1_iv_optionmetrics_CHECKS_FAILED.json")}))
        return 2
    om = man["optionmetrics"]
    print(_json({"status": "OK", "output_dir": str(Path(a.out).expanduser().resolve()),
                 "input_rows": {k: v["rows"] for k, v in om["files"].items()},
                 "sample_exclusions": om["sample_exclusions"], "n_quotes": man["n_quotes"],
                 "n_selected": man["n_selected"], "n_blocking": man["n_blocking"],
                 "n_ok_mid": sum(1 for r in recs if r.get("status_mid") == "OK"),
                 "status_mid": man["status_counts"].get("mid"), "flag_counts": man["flag_counts"],
                 "parse_errors": len(man["parse_errors"]), "rate_unit_used": om["zero_curve"]["rate_unit_used"],
                 "checks": {c["id"]: c["status"] for c in om["checks_pre"] + om["checks_post"]},
                 "controls": om["controls"]}))


def cmd_om_report(a):
    """Valutazione empirica finale (solo aggregati) dei risultati di 'optionmetrics'. Codici: 0 OK, 3 input errati."""
    from t1_system.market.om_report import ReportInputError, run_report
    try:
        rep, out = run_report(a.results, a.out, min_cell=a.min_cell, timing_sample=a.timing_sample,
                              reference_sample=a.reference_sample, seed=a.seed)
    except ReportInputError as e:
        print(_json({"status": "INPUT_ERROR", "message": str(e)}))
        return 3
    c = rep["C_om_agreement"]
    d = c["diff_sigma_mid_minus_om"]
    print(_json({"status": "OK", "report_dir": str(out), "files": ["om_report.md", "om_report.json"],
                 "n_ok_mid": rep["B_counts"]["n_ok_mid"], "n_with_om_iv": c["n_with_om_iv"],
                 "om_diff_median": d.get("median"), "om_abs_diff_p50_p90_p99": [d.get("abs_quantiles", {}).get(k) for k in ("p50", "p90", "p99")],
                 "share_om_inside_bid_ask": c["share_om_inside_bid_ask_interval"],
                 "accuracy_share_C1": {k: v["share_C1"] for k, v in rep["F_accuracy_vs_mpmath"]["by_solver"].items()},
                 "us_per_call": {k: round(v["us_per_call_best_of_3"], 2) for k, v in rep["G_timing"]["by_solver"].items()},
                 "privacy": rep["privacy"]}))


def _backend(name, arch):
    from t1_system.assistant import backends as B
    if name == "offline":
        return B.OfflineEvidenceBackend()
    if name in ("cli", "auto"):
        try:
            b = B.ClaudeCLIBackend()
            b.generate("Rispondi con OK.", "OK?")
            return b
        except Exception as e:  # noqa: BLE001
            if name == "cli":
                raise SystemExit(f"backend CLI non disponibile: {e}")
    if name in ("api", "auto"):
        try:
            from t1_system.assistant.cag import build_context
            return B.AnthropicAPIBackend(fixed_context=build_context()[0] if arch == "cag" else None)
        except Exception as e:  # noqa: BLE001
            if name == "api":
                raise SystemExit(f"backend API non disponibile: {e}")
    return B.OfflineEvidenceBackend()


def cmd_ask(a):
    from t1_system.assistant import tool
    from t1_system.assistant.orchestrator import ask
    arch = a.architecture or DEFAULT_ARCHITECTURE
    backend = _backend(a.backend, arch)
    out = ask(a.question, architecture=arch, backend=backend, kag_mode=a.kag_mode, tool_log=a.tool_log)
    if a.quote:
        ot, price, F, K, T, *rest = a.quote.split(",")
        rec = tool.execute({"tool": tool.TOOL_NAME, "args": dict(option_type=ot, price=price, forward=F, strike=K,
                                                                   maturity=T, discount=rest[0] if rest else 1.0)},
                           a.tool_log)
        out["tool_calls"].append(rec)
    if a.format == "json":
        print(_json(out))
        return
    print(f"# T1 — {arch.upper()} · backend {out['backend']}\n")
    if out.get("answer"):
        print(out["answer"])
        print("\n## Verifiche automatiche\n" + _json(out.get("checks")))
    else:
        print(out.get("note", ""))
        print("\n" + out.get("evidence", ""))
    for rec in out["tool_calls"]:
        r = rec["result"]
        print(f"\n## Strumento T1 (esecuzione reale {rec['execution_id']})\nargs: {rec['args']}\nstatus: {r['status']} · "
              f"sigma: {r['sigma']!r} · v: {r['v']!r} · path: {r['path']} · flags: {r['flags']} · "
              f"residuo: {r['residual']} · errore relativo stimato: {r['est_rel_iv_error']}")


def cmd_build(a):
    from t1_system.assistant import cag, corpus, kag
    corpus.main()
    print(cag.write_context())
    G = kag.build_graph()
    kag.save(G)
    print(_json(kag.stats(G)))


def cmd_bench(a):
    args = [PY, "-m", "t1_system.bench.run_bench", "--out", a.out] + (["--quick"] if a.quick else [])
    return subprocess.call(args, cwd=ROOT)


def cmd_selftest(a):
    return subprocess.call([PY, "-m", "pytest", "t1_core/tests", "t1_baselines/tests", "t1_system/tests", "-q",
                            "-p", "no:cacheprovider"] + (["-x"] if a.fail_fast else []), cwd=ROOT)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m t1_system", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("doctor")
    s.add_argument("--no-backends", action="store_true", help="non provare i backend del modello")
    s = sub.add_parser("iv")
    for n in ("option_type",):
        s.add_argument(n)
    for n in ("price", "forward", "strike", "maturity"):
        s.add_argument(n, type=float)
    s.add_argument("discount", type=float, nargs="?", default=1.0)
    s.add_argument("--solver", default="production")
    s = sub.add_parser("batch")
    s.add_argument("--csv")
    s.add_argument("--synthetic", action="store_true")
    s.add_argument("--adverse", action="store_true")
    s.add_argument("--prices-per-contract", action="store_true")
    s.add_argument("--config")
    s.add_argument("--solver")
    s.add_argument("--out", default="t1_outputs/batch")
    s = sub.add_parser("optionmetrics")
    s.add_argument("--options", help="esportazione WRDS Option Prices (.csv/.csv.gz/.txt/.parquet)")
    s.add_argument("--forward", help="esportazione WRDS Forward Price")
    s.add_argument("--zero", help="esportazione WRDS Zero Coupon Yield Curve")
    s.add_argument("--synthetic", nargs="?", const="generic", choices=["generic", "spx_aug2025"],
                   help="usa le fixture sintetiche (nessun dato reale): generic | spx_aug2025")
    s.add_argument("--config", help="default: t1_system/configs/optionmetrics_default.toml; ricerca: "
                                    "t1_system/configs/spx_aug2025_research.toml")
    s.add_argument("--solver")
    s.add_argument("--out", default="t1_outputs/optionmetrics")
    s = sub.add_parser("om-report", help="valutazione empirica (solo aggregati) dei risultati di 'optionmetrics'")
    s.add_argument("--results", required=True, help="cartella con t1_iv_optionmetrics.parquet/.csv e il manifest (sola lettura)")
    s.add_argument("--out", required=True, help="cartella del report (diversa da quella dei risultati)")
    s.add_argument("--min-cell", type=int, default=10, help="celle con meno osservazioni soppresse")
    s.add_argument("--timing-sample", type=int, default=20000, help="0 = tutte le opzioni")
    s.add_argument("--reference-sample", type=int, default=2000, help="campione per il confronto con mpmath; 0 = tutte")
    s.add_argument("--seed", type=int, default=20260817)
    s = sub.add_parser("ask")
    s.add_argument("question")
    s.add_argument("--architecture", choices=["rag", "kag", "cag"])
    s.add_argument("--kag-mode", default="paper", choices=["paper", "full"])
    s.add_argument("--backend", default="auto", choices=["auto", "cli", "api", "offline"])
    s.add_argument("--quote", help="option_type,price,forward,strike,maturity[,discount]: esecuzione reale dello strumento")
    s.add_argument("--tool-log", default=None)
    s.add_argument("--format", default="text", choices=["text", "json"])
    sub.add_parser("build")
    s = sub.add_parser("bench")
    s.add_argument("--quick", action="store_true")
    s.add_argument("--out", default="t1_system/bench/results/latest")
    s = sub.add_parser("selftest")
    s.add_argument("--fail-fast", action="store_true")
    a = ap.parse_args(argv)
    fn = {"doctor": cmd_doctor, "iv": cmd_iv, "batch": cmd_batch, "optionmetrics": cmd_optionmetrics, "om-report": cmd_om_report, "ask": cmd_ask, "build": cmd_build,
          "bench": cmd_bench, "selftest": cmd_selftest}[a.cmd]
    return fn(a) or 0


if __name__ == "__main__":
    sys.exit(main())
