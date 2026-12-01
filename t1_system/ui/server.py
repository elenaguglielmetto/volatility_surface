"""Server locale dell'interfaccia T1: solo libreria standard, ascolta SOLO su 127.0.0.1.

Funzioni (le stesse del Terminale, senza scrivere comandi):
  /api/iv        volatilità implicita di una quotazione  (= `t1.py iv`)
  /api/ask       passaggi dei paper per una domanda       (= `t1.py ask --backend offline`), con calcolo facoltativo
  /api/doctor    controllo dell'ambiente                  (= `t1.py doctor --no-backends`)
  /api/wrds      run completo sui dati WRDS               (= `t1.py optionmetrics` + `t1.py om-report`
                                                             + controllo della versione nel manifest)

Licenza WRDS/OptionMetrics: i comandi `optionmetrics` e `om-report` stampano SOLO aggregati; l'interfaccia mostra
soltanto quell'output e, dal manifest, la versione del motore e i conteggi degli stati MICRO. Nessuna quotazione
né IV individuale viene letta o mostrata. Tutto resta sul computer locale.
"""
import datetime
import json
import math
import re
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

HOST = "127.0.0.1"
PORT = 8770
STATIC = Path(__file__).resolve().parent / "static"
PY = sys.executable
T1 = str(ROOT / "t1.py")
_RUN_LOCK = threading.Lock()          # un solo run WRDS alla volta


def _clean(obj):
    """JSON sicuro: nan/inf -> None."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {str(k): _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if obj is None or isinstance(obj, (str, int, bool)):
        return obj
    return str(obj)


# ---------------------------------------------------------------- funzioni

def do_iv(p):
    from t1_system.engine.api import SOLVERS, implied_volatility
    solver = p.get("solver") or "production"
    if solver not in SOLVERS:
        return {"error": f"Metodo sconosciuto: {solver}"}
    try:
        num = lambda v: float(str(v).strip().replace(",", "."))      # accetta anche la virgola decimale
        args = [num(p[k]) for k in ("price", "forward", "strike", "maturity")]
        disc = num(p.get("discount") or 1.0)
    except (KeyError, TypeError, ValueError):
        return {"error": "Inserisci numeri validi in tutte le caselle (usa il punto per i decimali, es. 2.5)."}
    r = implied_volatility(p.get("option_type", "call"), *args, disc, solver=solver)
    return {"result": r.to_dict()}


_HEADER = re.compile(r"^\[(P\d{4})\] (.*)$")


def _split_passages(evidence):
    out, cur = [], None
    for line in (evidence or "").splitlines():
        m = _HEADER.match(line)
        if m:
            cur = {"id": m.group(1), "header": m.group(2), "text": ""}
            out.append(cur)
        elif cur is not None:
            cur["text"] += line + "\n"
    for c in out:
        c["text"] = c["text"].strip()
    return out


def do_ask(p):
    from t1_system.assistant import backends as B
    from t1_system.assistant.orchestrator import ask
    q = (p.get("question") or "").strip()
    if not q:
        return {"error": "Scrivi una domanda."}
    arch = p.get("architecture") or "rag"
    if arch not in ("rag", "kag", "cag"):
        return {"error": "Architettura non valida."}
    out = ask(q, architecture=arch, backend=B.OfflineEvidenceBackend())
    res = {"architecture": arch, "meta": out.get("evidence_meta"), "note": out.get("note", "")}
    if arch == "cag":
        res["full_text_chars"] = len(out.get("evidence") or "")
        res["passages"] = []
    else:
        res["passages"] = _split_passages(out.get("evidence"))
    if p.get("with_quote"):
        res["iv"] = do_iv(p)
    return res


def do_doctor(_p):
    r = subprocess.run([PY, T1, "doctor", "--no-backends"], cwd=ROOT, capture_output=True, text=True, timeout=300)
    try:
        return {"result": json.loads(r.stdout)}
    except ValueError:
        return {"error": (r.stderr or r.stdout)[-3000:]}


def _manifest_summary(results_dir):
    """Dal manifest SOLO: versione del motore, data di creazione e conteggi degli stati MICRO."""
    m = json.loads((results_dir / "t1_iv_optionmetrics_manifest.json").read_text())
    micro = {side: sum(v for k, v in (cnt or {}).items() if "MICRO" in str(k))
             for side, cnt in (m.get("status_counts") or {}).items()}
    return {"engine_version": m.get("engine_version"), "created_utc": m.get("created_utc"), "micro_counts": micro}


def do_wrds(p):
    paths = {k: Path(str(p.get(k) or "")).expanduser() for k in ("options", "forward", "zero")}
    missing = [f"{k}: {v}" for k, v in paths.items() if not v.is_file()]
    if missing:
        return {"error": "File non trovati:\n" + "\n".join(missing)}
    config = ROOT / "t1_system/configs/spx_aug2025_research.toml"
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    out = Path(str(p.get("out") or f"~/Desktop/WRDS_T1_results_{stamp}")).expanduser()
    rep = Path(str(p.get("report") or f"~/Desktop/WRDS_T1_report_{stamp}")).expanduser()
    if out.exists() and any(out.iterdir()):
        return {"error": f"La cartella dei risultati esiste già e non è vuota: {out}. Scegline un'altra."}
    if not _RUN_LOCK.acquire(blocking=False):
        return {"error": "C'è già un run in corso: aspetta che finisca."}
    try:
        steps = {}
        r1 = subprocess.run([PY, T1, "optionmetrics", "--config", str(config), "--options", str(paths["options"]),
                             "--forward", str(paths["forward"]), "--zero", str(paths["zero"]), "--out", str(out)],
                            cwd=ROOT, capture_output=True, text=True, timeout=3600)
        steps["optionmetrics"] = _parse_cmd(r1)
        if r1.returncode != 0:
            return {"steps": steps, "error": "Il comando optionmetrics si è fermato (vedi sotto)."}
        r2 = subprocess.run([PY, T1, "om-report", "--results", str(out), "--out", str(rep),
                             "--reference-sample", "0", "--timing-sample", "20000"],
                            cwd=ROOT, capture_output=True, text=True, timeout=7200)
        steps["om_report"] = _parse_cmd(r2)
        if r2.returncode != 0:
            return {"steps": steps, "error": "Il comando om-report si è fermato (vedi sotto)."}
        steps["version_check"] = _manifest_summary(out)
        return {"steps": steps, "results_dir": str(out), "report_dir": str(rep)}
    finally:
        _RUN_LOCK.release()


def _parse_cmd(r):
    try:
        return {"returncode": r.returncode, "json": json.loads(r.stdout)}
    except ValueError:
        return {"returncode": r.returncode, "text": ((r.stdout or "") + "\n" + (r.stderr or ""))[-4000:]}


ROUTES = {"/api/iv": do_iv, "/api/ask": do_ask, "/api/doctor": do_doctor, "/api/wrds": do_wrds}


# ---------------------------------------------------------------- server

class Handler(BaseHTTPRequestHandler):
    server_version = "T1UI/1.0"

    def log_message(self, fmt, *args):        # niente log di richieste nel Terminale
        pass

    def _send(self, code, body, ctype):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _same_origin(self):
        """Blocca richieste provenienti da altri siti aperti nel browser (protezione CSRF)."""
        origin = self.headers.get("Origin")
        host = self.headers.get("Host", "")
        ok_hosts = {f"{HOST}:{self.server.server_address[1]}", f"localhost:{self.server.server_address[1]}"}
        if host not in ok_hosts:
            return False
        return origin is None or origin in {f"http://{h}" for h in ok_hosts}

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, (STATIC / "index.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
        self._send(404, "Non trovato", "text/plain; charset=utf-8")

    def do_POST(self):
        if not self._same_origin():
            return self._send(403, json.dumps({"error": "Richiesta non consentita"}), "application/json")
        fn = ROUTES.get(self.path)
        if fn is None:
            return self._send(404, json.dumps({"error": "Non trovato"}), "application/json")
        try:
            n = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(n) or b"{}")
            res = fn(payload)
        except Exception as e:  # noqa: BLE001
            res = {"error": f"{type(e).__name__}: {e}"}
        self._send(200, json.dumps(_clean(res), ensure_ascii=False), "application/json; charset=utf-8")


def make_server(port=PORT):
    return ThreadingHTTPServer((HOST, port), Handler)


def main(open_browser=True):
    try:
        srv = make_server()
    except OSError:
        url = f"http://{HOST}:{PORT}/"
        print(f"L'interfaccia sembra già aperta: {url}")
        if open_browser:
            webbrowser.open(url)
        return 0
    url = f"http://{HOST}:{srv.server_address[1]}/"
    print(f"Interfaccia T1 attiva: {url}\nLascia aperta questa finestra; per chiudere l'interfaccia premi ctrl+C "
          "o chiudi la finestra.")
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
