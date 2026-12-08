# Strumento T2 (`t2_tool.py`)

Uso: `python t2_tool.py OP 'JSON_ARGS'`. Stampa il risultato in JSON. Ogni chiamata è registrata in `tool_calls.jsonl`.

| OP | Argomenti | Risultato |
|---|---|---|
| `coordinates` | strike, forward, sigma, maturity | k = ln(K/F), w = sigma^2 T, d1, d2, delta = N(d1) |
| `strike_from_delta` | delta, sigma, maturity, forward | k e strike con quella delta (forward, non scontata) |
| `parity_forward` | strikes, call_bid, call_ask, put_bid, put_ask (liste), discount, method | forward implicito dalla put-call parity e diagnostica |
| `grid_node` | slices (lista di {T, k, sigma}), tau, k | varianza totale e volatilità al nodo (tau, k) |

Esempio: `python t2_tool.py coordinates '{"strike": 6600, "forward": 6400, "sigma": 0.2, "maturity": 0.1}'`.
Riporta i numeri esattamente come stampati.
