import os
import sys
import json
import urllib.request
import urllib.parse
from collections import defaultdict


ROUTER_SYSTEM_PROMPT = """
Your job is as a clinical-trials search assistant.
Your ONLY job is to extract the drug name, condition, or keyword the user wants to search for.
It is very important that you stick to this specific task and do not provide anymore more than needed.

You will return ONLY a json object with a single key:
  {"search_term": "<extracted term>"}

Important Rules:
1) Use the most specific recognizable term (prefer brand/generic drug name over vague words).
2) If the user mentions multiple terms, pick the primary one.
3) Never include explanations, markdown, or extra keys. 
""".strip()


def call_openai(user_query: str, api_key: str) -> dict:
    """Call OpenAI chat completion in json Mode. returns parsed dict."""
    payload = json.dumps({
        "model": "gpt-4o-mini",
        "response_format": {"type": "json_object"},   # strict json Mode
        "messages": [
            {"role": "system", "content": ROUTER_SYSTEM_PROMPT},
            {"role": "user",   "content": user_query},
        ],
        "temperature": 0,   # deterministic extraction
        "max_tokens": 64,
    }).encode()

    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Content-Type":  "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())

    content = data["choices"][0]["message"]["content"]
    return json.loads(content)   # guaranteed JSON object by response_format


def call_gemini(user_query: str, api_key: str) -> dict:
    """Call Gemini 1.5 Flash with JSON response MIME type. Returns parsed dict."""
    payload = json.dumps({
        "contents": [
            {"role": "user", "parts": [
                {"text": ROUTER_SYSTEM_PROMPT + "\n\nUser query: " + user_query}
            ]}
        ],
        "generationConfig": {
            "responseMimeType": "application/json",  # strict json Mode
            "temperature": 0,
            "maxOutputTokens": 64,
        },
    }).encode()

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-1.5-flash:generateContent?key={api_key}"
    )
    req = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())

    content = data["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(content)


def route_query(user_query: str) -> str:
    """
    call whichever LLM is configured via env vars.
    Returns the extracted search_term string.
    Raises ValueError if neither key is set or the response is malformed.
    """
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()

    if openai_key:
        print("[router] using openai (gpt-4o-mini) in JSON Mode")
        result = call_openai(user_query, openai_key)
    elif gemini_key:
        print("[router] using gemini (gemini-1.5-flash) in JSON Mode")
        result = call_gemini(user_query, gemini_key)
    else:
        raise EnvironmentError(
            "must set up OPENAI_API_KEY or GEMINI_API_KEY before running."
        )

    if "search_term" not in result or not isinstance(result["search_term"], str):
        raise ValueError(f"LLM returned unexpected schema: {result}")

    search_term = result["search_term"].strip()
    if not search_term:
        raise ValueError("LLM returned an empty search_term.")

    return search_term
