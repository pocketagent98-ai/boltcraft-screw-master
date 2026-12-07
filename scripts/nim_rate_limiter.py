#!/usr/bin/env python3
"""
Strict 30 RPM Rate-Limited NVIDIA NIM Client + Gemini High-Limit Decision Client.
Never prints or logs API keys.
"""
import json
import os
import time
import urllib.error
import urllib.request

_LAST_NIM_CALL_TS = 0.0
MIN_NIM_GAP_SEC = 2.05  # Strict <= 30 RPM hard cap


def call_nvidia_nim(messages, model="meta/llama-3.3-70b-instruct", max_tokens=4096, temperature=0.3, max_retries=5):
    global _LAST_NIM_CALL_TS
    api_key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("NVIDIA_API_KEY is not set")

    url = "https://integrate.api.nvidia.com/v1/chat/completions"
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }).encode("utf-8")

    backoff = 4.0
    for attempt in range(1, max_retries + 1):
        now = time.monotonic()
        wait = MIN_NIM_GAP_SEC - (now - _LAST_NIM_CALL_TS)
        if wait > 0:
            time.sleep(wait)
        _LAST_NIM_CALL_TS = time.monotonic()

        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code == 429 or 500 <= e.code < 600:
                time.sleep(backoff)
                backoff = min(backoff * 2.0, 60.0)
                continue
            raise RuntimeError(f"NVIDIA NIM HTTP {e.code}") from None
        except Exception as e:
            if attempt == max_retries:
                raise RuntimeError(f"NVIDIA NIM failed after retries: {type(e).__name__}") from None
            time.sleep(backoff)
            backoff = min(backoff * 2.0, 60.0)
    raise RuntimeError("NVIDIA NIM exceeded max retries")


def call_gemini(prompt, model="gemini-2.5-flash", max_retries=4):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.25, "maxOutputTokens": 8192},
    }).encode("utf-8")

    backoff = 3.0
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            if e.code == 429 or 500 <= e.code < 600:
                time.sleep(backoff)
                backoff = min(backoff * 2.0, 45.0)
                continue
            raise RuntimeError(f"Gemini API HTTP {e.code}") from None
        except Exception as e:
            if attempt == max_retries:
                raise RuntimeError(f"Gemini API failed: {type(e).__name__}") from None
            time.sleep(backoff)
            backoff = min(backoff * 2.0, 45.0)
    raise RuntimeError("Gemini API exceeded max retries")
