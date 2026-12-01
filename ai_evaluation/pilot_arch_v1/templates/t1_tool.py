"""Strumento T1 per l'agente valutato: volatilità implicita con ThiopheneIV-core (sola lettura).

Uso:
    python t1_tool.py OPTION_TYPE PRICE FORWARD STRIKE MATURITY [DISCOUNT]
Stampa il risultato in JSON. Ogni chiamata è registrata in tool_calls.jsonl (nella cartella di lavoro).
Documentazione: T1_TOOL_SPEC.md. Identico nelle due configurazioni del pilota.
"""
import datetime
import json
import math
import sys
from pathlib import Path

PROJECT = Path("__PROJECT_ROOT__")      # sostituito alla creazione dello spazio di lavoro
sys.path.insert(0, str(PROJECT))
from t1_core.api import implied_volatility  # noqa: E402


def main(argv):
    if len(argv) not in (6, 7):
        print(__doc__)
        return 2
    opt = argv[1]
    nums = [float(a) for a in argv[2:]]
    r = implied_volatility(opt, *nums)
    d = r.diagnostics
    out = {
        "outcome": r.outcome.value, "status": r.status, "sigma": r.sigma, "v": r.v, "message": r.message,
        "diagnostics": {k: getattr(d, k) for k in ("x", "c", "was_itm", "itm_amplification", "branch", "seed_source",
                                                    "seed_repaired", "n_accepted_steps", "guard", "v_last_accepted")},
        "iterates": list(d.iterates), "trace": list(r.trace), "deviations": list(r.deviations),
        "open_issues": list(r.open_issues),
    }
    text = json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: None)
    print(text)
    with open(Path.cwd() / "tool_calls.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"), "args": argv[1:],
                            "sigma_repr": repr(r.sigma), "outcome": out["outcome"], "status": out["status"]},
                           ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
