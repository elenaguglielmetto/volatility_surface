"""Test dell'interfaccia locale (t1_system/ui), aggiunta il 2026-11-22. Solo dati sintetici."""
import json
import threading
import urllib.error
import urllib.request

import pytest

from t1_system.ui import server as S


def test_iv_matches_engine_and_accepts_decimal_comma():
    r = S.do_iv({"option_type": "call", "price": "2,0", "forward": "100", "strike": "110", "maturity": "1"})
    assert r["result"]["status"] == "OK"
    assert abs(r["result"]["sigma"] - 0.13500142539127297) < 1e-15


def test_iv_rejects_bad_numbers_and_unknown_solver():
    assert "error" in S.do_iv({"price": "abc", "forward": "100", "strike": "110", "maturity": "1"})
    assert "error" in S.do_iv({"price": "2", "forward": "100", "strike": "110", "maturity": "1", "solver": "x"})


def test_ask_returns_passages_and_tool_result():
    r = S.do_ask({"question": "Which objective does ThiopheneIV use for c > 1/2?", "architecture": "rag",
                  "with_quote": True, "option_type": "call", "price": "2", "forward": "100", "strike": "110",
                  "maturity": "1"})
    assert r["passages"] and all(p["id"].startswith("P") for p in r["passages"])
    assert r["iv"]["result"]["status"] == "OK"
    assert "error" in S.do_ask({"question": "  "})


def test_wrds_reports_missing_files():
    r = S.do_wrds({"options": "/nonexistent/a.csv", "forward": "/nonexistent/b.csv", "zero": "/nonexistent/c.csv"})
    assert "File non trovati" in r["error"]


def test_wrds_run_on_synthetic_fixtures(tmp_path):
    fx = S.ROOT / "t1_system/market/fixtures/optionmetrics_spx_aug2025"
    r = S.do_wrds({"options": str(fx / "option_prices.csv"), "forward": str(fx / "forward_price.csv"),
                   "zero": str(fx / "zero_curve.csv"), "out": str(tmp_path / "res"), "report": str(tmp_path / "rep")})
    assert "error" not in r, r.get("error")
    assert r["steps"]["optionmetrics"]["json"]["status"] == "OK"
    assert r["steps"]["om_report"]["json"]["status"] == "OK"
    assert r["steps"]["version_check"]["engine_version"].startswith("t1_system")


@pytest.fixture()
def live_server():
    srv = S.make_server(port=0)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def _post(port, path, body, headers=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_server_serves_page_and_api(live_server):
    with urllib.request.urlopen(f"http://127.0.0.1:{live_server}/", timeout=10) as resp:
        assert resp.status == 200 and b"Volatilit" in resp.read()
    code, body = _post(live_server, "/api/iv", {"price": "2", "forward": "100", "strike": "110", "maturity": "1"})
    assert code == 200 and body["result"]["status"] == "OK"


def test_server_blocks_other_origins(live_server):
    code, body = _post(live_server, "/api/doctor", {}, {"Origin": "http://example.com"})
    assert code == 403
