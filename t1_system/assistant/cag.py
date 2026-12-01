"""CAG: contesto FISSO con l'intero testo stampato delle fonti T1, identico per tutte le domande.

Distinzione (docs/T1_AI_ARCHITECTURE.md):
  - full-context prompting: il contesto fisso è inviato a ogni richiesta. Implementato e usato nella valutazione.
  - cache-augmented generation (cache del provider): lo stesso prefisso è riusato dalla cache del provider
    (prompt caching). Richiede l'accesso al modello via API o CLI con i contatori di cache
    (cache_creation_input_tokens / cache_read_input_tokens). In questa sessione NON era disponibile (CLI non
    autenticata, nessuna API key): l'uso della cache NON è stato verificato. backends.AnthropicAPIBackend e
    backends.ClaudeCLIBackend riportano i contatori quando l'accesso esiste (verify_cache_usage).
Il contesto è costruito in ordine deterministico (fonte, file, righe) così che il prefisso sia byte-identico tra le
richieste (condizione necessaria per la cache).
"""
import hashlib
from pathlib import Path

from t1_system.assistant.rag import corpus

DATA = Path(__file__).resolve().parent / "data"


def build_context():
    parts = ["# CONTESTO FISSO (CAG): testo stampato completo delle fonti T1",
             "Fonti: LF2026 = F. Le Floc'h, Faster Monotone Implied Volatility Solver, arXiv:2605.22427 v3; "
             "CHS2024 = J. Choi, J. Huh, N. Su, Tighter 'uniform bounds for Black-Scholes implied volatility' and the "
             "applications to root-finding, arXiv:2302.08758 v2. Testo dal sorgente LaTeX; ogni blocco riporta la pagina "
             "del PDF (assegnata per corrispondenza testuale; 'ereditata' = pagina del blocco precedente).", ""]
    order = {"LF2026": 0, "CHS2024": 1}
    for c in sorted(corpus(), key=lambda c: (order[c["source"]], c["file"], c["lines"][0])):
        tag = "" if c["page_method"].startswith("corr") else " (pagina ereditata)"
        parts.append(f"=== [{c['id']}] {c['source']} · PDF p. {c['page']}{tag} · {c['section']} · {c['file']} righe "
                     f"{c['lines'][0]}-{c['lines'][1]} ===\n{c['text']}\n")
    text = "\n".join(parts)
    return text, hashlib.sha256(text.encode()).hexdigest()


def write_context(path=None):
    text, h = build_context()
    path = Path(path or DATA / "cag_context.md")
    path.write_text(text, encoding="utf-8")
    return path, h, len(text), len(text) // 4      # stima grezza dei token (4 caratteri/token)


if __name__ == "__main__":
    p, h, n, t = write_context()
    print(f"{p} sha256={h[:16]}… caratteri={n} token_stimati~{t}")
