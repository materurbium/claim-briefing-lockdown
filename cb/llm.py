"""Tiny OpenAI / Anthropic / Google Gemini client using only the standard library.

Keys come from the environment: OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY. No key is ever written to a file.
For Gemini the key goes in the x-goog-api-key header, never in the URL, so it cannot leak through a URL in an error message.
The model name is not hard-coded (names go stale). Pass --model or set BRIEFING_MODEL.
"""
import json
import os
import urllib.error
import urllib.request

OPENAI_URL = "https://api.openai.com/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
RETRY_STATUS = (429, 500, 502, 503, 504)


class ApiError(RuntimeError):
    """An HTTP error from a model service. Carries the status code. Never contains the key."""

    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class NoKeyError(RuntimeError):
    pass


def default_post(url, headers, body, timeout=300):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=dict(headers, **{"content-type": "application/json"}))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raise ApiError(err.code, "HTTP %d from %s: %s" % (err.code, url, err.read().decode("utf-8", "replace")[:500]))


def post_with_retries(post, url, headers, body, tries=6, base_delay=10, sleep=None, max_delay=120):
    """Call post(), and on a rate limit or server error wait and try again (polite backoff). Other errors are raised at once."""
    import time
    sleep = sleep or time.sleep
    for attempt in range(tries):
        try:
            return post(url, headers, body)
        except ApiError as err:
            if err.status not in RETRY_STATUS or attempt == tries - 1:
                raise
            delay = min(base_delay * (2 ** attempt), max_delay)
            print("model service said HTTP %d, waiting %d s and trying again (%d of %d)" % (err.status, delay, attempt + 1, tries - 1))
            sleep(delay)

def available_provider(env=None):
    """'openai', 'anthropic' or 'gemini' depending on which key is set. BRIEFING_PROVIDER picks one if several are set."""
    env = os.environ if env is None else env
    have = {p: bool(env.get(v, "").strip()) for p, v in
            (("openai", "OPENAI_API_KEY"), ("anthropic", "ANTHROPIC_API_KEY"), ("gemini", "GEMINI_API_KEY"))}
    wanted = env.get("BRIEFING_PROVIDER", "").strip().lower()
    if wanted in have:
        if have[wanted]:
            return wanted
        raise NoKeyError("BRIEFING_PROVIDER=%s but its key is not set" % wanted)
    for p in ("openai", "anthropic", "gemini"):
        if have[p]:
            return p
    return None


def make_completer(provider=None, model=None, env=None, post=default_post, max_tokens=2500):
    """Return complete(system, user) -> text for the chosen provider."""
    env = os.environ if env is None else env
    provider = provider or available_provider(env)
    if provider is None:
        raise NoKeyError("No API key found. Set OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY in your environment.")
    model = model or env.get("BRIEFING_MODEL", "").strip()
    if not model:
        raise NoKeyError("No model name given. Use --model or set BRIEFING_MODEL.")
    if provider == "openai":
        key = env.get("OPENAI_API_KEY", "").strip()

        def complete(system, user):
            body = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            resp = post(OPENAI_URL, {"authorization": "Bearer " + key}, body)
            return resp["choices"][0]["message"]["content"] or ""
    elif provider == "gemini":
        key = env.get("GEMINI_API_KEY", "").strip()

        def complete(system, user):
            body = {"systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"role": "user", "parts": [{"text": user}]}],
                    "generationConfig": {"maxOutputTokens": max(max_tokens, 32768)}}
            resp = post_with_retries(post, GEMINI_URL % model, {"x-goog-api-key": key}, body)
            candidates = resp.get("candidates") or []
            if not candidates:
                raise RuntimeError("Gemini returned no answer (blocked or empty): %s" % json.dumps(resp.get("promptFeedback", resp))[:300])
            parts = candidates[0].get("content", {}).get("parts", [])
            return "".join(p.get("text", "") for p in parts if "text" in p and not p.get("thought"))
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
