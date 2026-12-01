"""Interfaccia VINCOLATA tra l'assistente e il motore numerico T1.

Il modello non calcola mai numeri: chiede l'esecuzione con una richiesta JSON validata
    {"tool": "t1_implied_volatility", "args": {"option_type": "call", "price": 2.0, "forward": 100, "strike": 110,
                                               "maturity": 1.0, "discount": 1.0, "solver": "production"}}
e riceve il risultato reale, con un id di esecuzione e l'impronta di argomenti+risultato. Ogni esecuzione è
registrata (log JSONL). verify.check_numbers controlla poi che i numeri riportati nella risposta provengano da
esecuzioni registrate.
"""
import datetime
import hashlib
import json
import math
from pathlib import Path

from t1_system.engine.api import ENGINE_VERSION, SOLVERS, implied_volatility

TOOL_NAME = "t1_implied_volatility"
SCHEMA = {
    "option_type": (str, True), "price": (float, True), "forward": (float, True), "strike": (float, True),
    "maturity": (float, True), "discount": (float, False), "solver": (str, False),
}


class ToolRequestError(ValueError):
    pass


def validate_request(req):
    if not isinstance(req, dict) or req.get("tool") != TOOL_NAME or not isinstance(req.get("args"), dict):
        raise ToolRequestError(f"richiesta non valida: serve {{'tool': '{TOOL_NAME}', 'args': {{...}}}}")
    args = req["args"]
    unknown = set(args) - set(SCHEMA)
    if unknown:
        raise ToolRequestError(f"argomenti sconosciuti: {sorted(unknown)}")
    clean = {}
    for k, (typ, required) in SCHEMA.items():
        if k not in args:
            if required:
                raise ToolRequestError(f"argomento mancante: {k}")
            continue
        v = args[k]
        if typ is float:
            if isinstance(v, bool) or not isinstance(v, (int, float, str)):
                raise ToolRequestError(f"{k} deve essere un numero")
            v = float(v)
        elif not isinstance(v, str):
            raise ToolRequestError(f"{k} deve essere una stringa")
        clean[k] = v
    if clean.get("solver", "production") not in SOLVERS:
        raise ToolRequestError(f"solver non ammesso: {clean['solver']}")
    return clean


def execute(req, log_path=None):
    a = validate_request(req)
    r = implied_volatility(a["option_type"], a["price"], a["forward"], a["strike"], a["maturity"],
                           a.get("discount", 1.0), solver=a.get("solver", "production"))
    result = r.to_dict()
    result = {k: (None if isinstance(v, float) and not math.isfinite(v) else v) for k, v in result.items()}
    payload = json.dumps({"args": a, "result": result}, sort_keys=True, default=str)
    rec = {"execution_id": hashlib.sha256(payload.encode()).hexdigest()[:16],
           "time": datetime.datetime.now().isoformat(timespec="seconds"), "engine_version": ENGINE_VERSION,
           "args": a, "result": result}
    if log_path:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, default=str) + "\n")
    return rec


def main():
    """CLI: t1_tool OPTION_TYPE PRICE FORWARD STRIKE MATURITY [DISCOUNT] [--solver S] [--log FILE]"""
    import argparse
    ap = argparse.ArgumentParser(description="Strumento T1 (esecuzione reale del motore)")
    ap.add_argument("option_type")
    ap.add_argument("price", type=float)
    ap.add_argument("forward", type=float)
    ap.add_argument("strike", type=float)
    ap.add_argument("maturity", type=float)
    ap.add_argument("discount", type=float, nargs="?", default=1.0)
    ap.add_argument("--solver", default="production")
    ap.add_argument("--log", default="tool_calls.jsonl")
    a = ap.parse_args()
    rec = execute({"tool": TOOL_NAME, "args": dict(option_type=a.option_type, price=a.price, forward=a.forward,
                                                   strike=a.strike, maturity=a.maturity, discount=a.discount,
                                                   solver=a.solver)}, Path(a.log))
    print(json.dumps(rec, indent=1, default=str))


if __name__ == "__main__":
    main()
