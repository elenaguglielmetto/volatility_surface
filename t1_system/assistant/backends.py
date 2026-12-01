"""Backend del modello linguistico, dietro un'interfaccia comune: generate(system, user) -> dict.

  ClaudeCLIBackend     Claude Code in modalità non interattiva (adapter del prototipo, app/generator.py), strumenti
                       disattivati. Richiede l'accesso: `claude auth login`.
                       Stato: codice pronto; richiede una CLI di Claude Code autenticata (non usato nel benchmark).
  AnthropicAPIBackend  SDK `anthropic` con prompt caching sul contesto fisso (cache_control "ephemeral").
                       Stato: SDK non installato, nessuna API key -> NON eseguito, NON verificato.
  OfflineEvidenceBackend  nessun modello: restituisce le prove recuperate e i risultati reali dello strumento,
                       senza generare testo. Sempre disponibile (fallback eseguibile).
Ogni backend riporta i contatori di cache se il provider li fornisce; verify_cache_usage li interpreta.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT  # app/ is shipped inside the repository


class BackendUnavailable(RuntimeError):
    pass


class ClaudeCLIBackend:
    name = "claude_code_cli"

    def __init__(self, model=None):
        self.model = model
        if str(REPO) not in sys.path:
            sys.path.insert(0, str(REPO))

    def generate(self, system, user):
        from app.generator import GenerationError, generate
        try:
            r = generate(system, user, model=self.model)
        except GenerationError as e:
            raise BackendUnavailable(str(e)) from e
        return dict(text=r["answer"], model=r["model"], duration_s=r["duration_s"], usage=r["usage"], cache=None)


class AnthropicAPIBackend:
    """NON eseguito in questa sessione (manca SDK/chiave). Il contesto fisso va in un blocco di sistema con
    cache_control, così le richieste successive leggono il prefisso dalla cache del provider."""
    name = "anthropic_api"

    def __init__(self, model="claude-opus-5-5", fixed_context=None):
        self.model, self.fixed_context = model, fixed_context
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise BackendUnavailable("ANTHROPIC_API_KEY assente")
        try:
            import anthropic  # noqa: F401
        except ImportError as e:
            raise BackendUnavailable("SDK 'anthropic' non installato") from e

    def generate(self, system, user):
        import anthropic
        client = anthropic.Anthropic()
        blocks = [{"type": "text", "text": system}]
        if self.fixed_context:
            blocks.append({"type": "text", "text": self.fixed_context, "cache_control": {"type": "ephemeral"}})
        msg = client.messages.create(model=self.model, max_tokens=4000, system=blocks,
                                     messages=[{"role": "user", "content": user}])
        u = msg.usage
        cache = dict(cache_creation_input_tokens=getattr(u, "cache_creation_input_tokens", None),
                     cache_read_input_tokens=getattr(u, "cache_read_input_tokens", None))
        return dict(text="".join(b.text for b in msg.content if b.type == "text"), model=self.model, duration_s=None,
                    usage=dict(input_tokens=u.input_tokens, output_tokens=u.output_tokens), cache=cache)


class OfflineEvidenceBackend:
    name = "offline_evidence"

    def generate(self, system, user):
        return dict(text=None, model=None, duration_s=0.0, usage=None, cache=None)


def verify_cache_usage(results):
    """Dalla sequenza di risultati con lo stesso prefisso: la cache è usata se dalla seconda richiesta in poi
    cache_read_input_tokens > 0. Restituisce 'verified', 'not_used' o 'unverifiable' (contatori assenti)."""
    reads = [r["cache"]["cache_read_input_tokens"] for r in results if r.get("cache") and
             r["cache"].get("cache_read_input_tokens") is not None]
    if len(reads) < 2:
        return "unverifiable"
    return "verified" if any(x and x > 0 for x in reads[1:]) else "not_used"


def available_backends():
    out = {}
    for cls in (ClaudeCLIBackend, AnthropicAPIBackend):
        try:
            b = cls()
            if cls is ClaudeCLIBackend:
                b.generate("Rispondi con OK.", "OK?")
            out[cls.name] = "available"
        except BackendUnavailable as e:
            out[cls.name] = f"unavailable: {e}"
        except Exception as e:  # noqa: BLE001
            out[cls.name] = f"unavailable: {type(e).__name__}: {e}"
    out[OfflineEvidenceBackend.name] = "available"
    return out
