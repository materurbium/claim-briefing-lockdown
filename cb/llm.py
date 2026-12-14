"""Tiny OpenAI / Anthropic client using only the standard library.

Keys come from the environment: OPENAI_API_KEY or ANTHROPIC_API_KEY. No key is ever written to a file.
The model name is not hard-coded (names go stale). Pass --model or set BRIEFING_MODEL.
"""
import json
import os
import urllib.error
import urllib.request

OPENAI_URL = "https://api.openai.com/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"


class NoKeyError(RuntimeError):
    pass


def default_post(url, headers, body, timeout=300):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=dict(headers, **{"content-type": "application/json"}))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raise RuntimeError("HTTP %d from %s: %s" % (err.code, url, err.read().decode("utf-8", "replace")[:500]))


def available_provider(env=None):
    """'openai' or 'anthropic' depending on which key is set. BRIEFING_PROVIDER picks one if both are set."""
    env = os.environ if env is None else env
    has_o, has_a = bool(env.get("OPENAI_API_KEY", "").strip()), bool(env.get("ANTHROPIC_API_KEY", "").strip())
    wanted = env.get("BRIEFING_PROVIDER", "").strip().lower()
    if wanted in ("openai", "anthropic"):
        if (wanted == "openai" and has_o) or (wanted == "anthropic" and has_a):
            return wanted
        raise NoKeyError("BRIEFING_PROVIDER=%s but its key is not set" % wanted)
    if has_o:
        return "openai"
    if has_a:
        return "anthropic"
    return None


def make_completer(provider=None, model=None, env=None, post=default_post, max_tokens=2500):
    """Return complete(system, user) -> text for the chosen provider."""
    env = os.environ if env is None else env
    provider = provider or available_provider(env)
    if provider is None:
        raise NoKeyError("No API key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY in your environment.")
    model = model or env.get("BRIEFING_MODEL", "").strip()
    if not model:
        raise NoKeyError("No model name given. Use --model or set BRIEFING_MODEL.")
    if provider == "openai":
        key = env.get("OPENAI_API_KEY", "").strip()

        def complete(system, user):
            body = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            resp = post(OPENAI_URL, {"authorization": "Bearer " + key}, body)
            return resp["choices"][0]["message"]["content"] or ""
    elif provider == "anthropic":
        key = env.get("ANTHROPIC_API_KEY", "").strip()

        def complete(system, user):
            body = {"model": model, "max_tokens": max_tokens, "system": system,
                    "messages": [{"role": "user", "content": user}]}
            resp = post(ANTHROPIC_URL, {"x-api-key": key, "anthropic-version": "2023-06-01"}, body)
            return "".join(b.get("text", "") for b in resp["content"] if b.get("type") == "text")
    else:
        raise ValueError("unknown provider %r" % provider)
    complete.provider, complete.model = provider, model
    return complete
