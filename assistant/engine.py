import time
import os
import requests

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
OLLAMA_TAGS_URL = "http://localhost:11434/api/tags"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

_model_cache = {}


def resolve_gemini_model(api_key: str):
    """Shared helper: ask Google which model this key can use for
    generateContent, filter out special-purpose variants (image, tts,
    preview, robotics, research, etc.) that aren't plain text chat models,
    and cache the pick per key."""
    if api_key in _model_cache:
        return _model_cache[api_key]
    try:
        response = requests.get(
            f"{GEMINI_BASE}/models",
            headers={"x-goog-api-key": api_key},
            timeout=15,
        )
        response.raise_for_status()
        models = response.json().get("models", [])
        candidates = [
            m["name"].removeprefix("models/")
            for m in models
            if "generateContent" in m.get("supportedGenerationMethods", [])
        ]
        if not candidates:
            return None

        skip_words = [
            "image", "tts", "preview", "robotics", "research", "computer-use",
            "antigravity", "lyria", "customtools", "omni", "banana", "exp",
        ]
        plain = [
            c for c in candidates
            if not any(w in c.lower() for w in skip_words)
        ]

        pool = plain or candidates
        preferred_order = ["gemini-3.5-flash", "gemini-3.6-flash"]
        model = next((p for p in preferred_order if p in pool), None)
        if not model:
            flash = [c for c in pool if "flash" in c.lower()]
            model = (flash or pool)[0]
        _model_cache[api_key] = model
        return model
    except requests.exceptions.RequestException:
        return None


def call_gemini(api_key: str, model: str, payload: dict, timeout: int = 30):
    """POST to Gemini's generateContent for a given model, with one
    automatic retry on 429/503 (transient overload/rate-limit) after a
    short pause. Returns the requests.Response (may still be an error)."""
    url = f"{GEMINI_BASE}/models/{model}:generateContent"
    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}

    response = requests.post(url, headers=headers, json=payload, timeout=timeout)
    if response.status_code in (429, 503):
        time.sleep(2)
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
    return response


class AIEngine:
    """Routes a message to either the offline backend (Ollama, running
    locally — no internet needed) or the online backend (Gemini free API).

    Instead of hardcoding a Gemini model name (which keeps breaking as
    Google renames/retires models), this asks Google's own ListModels
    endpoint which model actually works for this key, and caches the
    answer. Self-heals when Google changes things again.

    ask(message, mode) where mode is "auto" (try offline first, fall back
    to online), "offline", or "online".
    """

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self._offline_available = None  # cached after first check

    def ask(self, message: str, mode: str = "auto") -> str:
        if mode == "offline":
            return self._ask_offline(message)
        if mode == "online":
            return self._ask_online(message)
        if self._check_offline():
            return self._ask_offline(message)
        return self._ask_online(message)

    def _check_offline(self) -> bool:
        if self._offline_available is None:
            try:
                requests.get(OLLAMA_TAGS_URL, timeout=1.5)
                self._offline_available = True
            except requests.exceptions.RequestException:
                self._offline_available = False
        return self._offline_available

    def _ask_offline(self, message: str) -> str:
        try:
            response = requests.post(
                OLLAMA_GENERATE_URL,
                json={"model": OLLAMA_MODEL, "prompt": message, "stream": False},
                timeout=60,
            )
            response.raise_for_status()
            reply = response.json().get("response", "").strip()
            return reply or "⚠️ Ollama returned an empty response."
        except requests.exceptions.RequestException:
            return (
                "⚠️ Ollama isn't running locally. Install it from ollama.com "
                f"and run: ollama pull {OLLAMA_MODEL}"
            )

    def _ask_online(self, message: str) -> str:
        if not self.api_key:
            return "⚠️ GEMINI_API_KEY not found. Please add it to your .env file."

        model = resolve_gemini_model(self.api_key)
        if not model:
            return "⚠️ Couldn't find a usable Gemini model for this API key. Check the key is valid."

        payload = {"contents": [{"parts": [{"text": message}]}]}
        try:
            response = call_gemini(self.api_key, model, payload, timeout=30)
            if response.status_code == 404:
                _model_cache.pop(self.api_key, None)
                model = resolve_gemini_model(self.api_key)
                if model:
                    response = call_gemini(self.api_key, model, payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except requests.exceptions.RequestException as e:
            return f"⚠️ [model={model}] Network/API error: {e}"
        except (KeyError, IndexError):
            return f"⚠️ [model={model}] Unexpected response: {response.text[:300]}"