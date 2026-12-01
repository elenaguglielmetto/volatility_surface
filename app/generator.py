"""Generate answers by running Claude Code in non-interactive mode.

Claude Code is started as a separate program for each question:
  - with ALL tools disabled, so it can only read what we send it;
  - with our own instructions replacing its default ones;
  - in an empty working folder, without saving the session;
  - with a clean environment, so it uses the user's own Claude sign-in
    (made once with `claude auth login`) and nothing inherited from elsewhere.
"""

import glob
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

BUNDLED_PATTERN = os.path.expanduser(
    "~/Library/Application Support/Claude/claude-code/*/*/claude.app/Contents/MacOS/claude")
TIMEOUT_SECONDS = 240

# A neutral folder so Claude Code finds no project files, CLAUDE.md or memory.
WORKDIR = Path(tempfile.gettempdir()) / "ai_derivatives_generator"


class GenerationError(Exception):
    pass


def _version_key(path):
    version = Path(path).parts[-6]  # .../claude-code/<version>/<build>/claude.app/...
    return tuple(int(x) if x.isdigit() else 0 for x in version.split("."))


def find_claude():
    """Return the path of the Claude Code program to use, or None."""
    override = os.environ.get("CLAUDE_CLI_PATH")
    if override:
        return override
    bundled = sorted(glob.glob(BUNDLED_PATTERN), key=_version_key)
    if bundled:
        return bundled[-1]
    return shutil.which("claude")


def clean_environment():
    """Drop inherited Claude/Anthropic settings so only the user's own sign-in is used."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("CLAUDE", "ANTHROPIC"))}
    env.setdefault("HOME", os.path.expanduser("~"))
    env.setdefault("LANG", "en_US.UTF-8")
    return env


def generate(system_prompt, user_message, model=None):
    """Send the prompt to Claude Code and return a dict with the answer and run details."""
    claude = find_claude()
    if not claude:
        raise GenerationError("Claude Code was not found on this computer.")
    WORKDIR.mkdir(exist_ok=True)
    cmd = [claude, "-p",
           "--output-format", "json",
           "--tools", "",
           "--system-prompt", system_prompt,
           "--no-session-persistence",
           "--strict-mcp-config",
           "--disable-slash-commands",
           "--setting-sources", "",
           "--permission-mode", "dontAsk"]
    if model:
        cmd += ["--model", model]
    try:
        proc = subprocess.run(cmd, input=user_message, capture_output=True, text=True,
                              cwd=WORKDIR, env=clean_environment(), timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        raise GenerationError(f"No answer within {TIMEOUT_SECONDS} seconds.")
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise GenerationError((proc.stderr or proc.stdout or "No output from Claude Code.").strip())
    text = data.get("result", "")
    if data.get("is_error"):
        if "not logged in" in text.lower() or "/login" in text:
            raise GenerationError(
                "Claude Code is not signed in. In your Terminal, from the project folder, run "
                "'claude auth login' once, then ask again.")
        raise GenerationError(text or "Claude Code reported an error.")
    usage = data.get("usage", {})
    return {
        "answer": text,
        "model": ", ".join(data.get("modelUsage", {}).keys()) or "unknown",
        "duration_s": round(data.get("duration_ms", 0) / 1000, 1),
        "claude_code": claude,
        # Token counts as reported by Claude Code; the dollar figure is its
        # API-equivalent estimate (on a subscription nothing is billed per call).
        "usage": {
            "input_tokens": usage.get("input_tokens", 0)
            + usage.get("cache_creation_input_tokens", 0)
            + usage.get("cache_read_input_tokens", 0),
            "output_tokens": usage.get("output_tokens", 0),
            "thinking_tokens": usage.get("output_tokens_details", {}).get("thinking_tokens", 0),
            "api_equivalent_usd": data.get("total_cost_usd"),
        },
    }
