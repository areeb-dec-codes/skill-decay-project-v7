import json
import os
import re
import sys
import urllib.request
import urllib.error
from ai_quiz import load_environment


PROMPT = "What is apple in latin, reply with 1 word"


def test_gemini_api():
    load_environment()  # Load the environment variables from the .env file

    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")

    model = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest").strip()
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", model):
        raise RuntimeError("Invalid GEMINI_MODEL value")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({
        "contents": [{"parts": [{"text": PROMPT}]}],
        "generationConfig": {"temperature": 0},
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": key,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini HTTP {exc.code}: {detail}") from None
    except urllib.error.URLError as e:
        raise RuntimeError(f"URL error: {e.reason}")

    parts = result["candidates"][0]["content"]["parts"]
    answer = "".join(part.get("text", "") for part in parts).strip()
    if not answer:
        raise RuntimeError("Gemini returned an empty response")

    print(answer)
    return answer


if __name__ == "__main__":
    try:
        test_gemini_api()
    except Exception as exc:
        print(f"Gemini API test failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
