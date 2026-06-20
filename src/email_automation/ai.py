from __future__ import annotations

from pathlib import Path
from urllib import request
import json
import os

from .config import load_dotenv


def draft_reply(reply: dict[str, str], env_path: Path = Path(".env")) -> str:
    load_dotenv(env_path)
    api_url = os.getenv("AUTO_REPLY_API_URL", "").strip()
    api_key = os.getenv("AUTO_REPLY_API_KEY", "").strip()
    model = os.getenv("AUTO_REPLY_MODEL", "gpt-4.1-mini").strip()
    body = (reply.get("body") or reply.get("body_preview") or "").strip()
    name = reply.get("name") or reply.get("email") or "there"

    if not api_url or not api_key:
        return f"Hi {name},\n\nThanks for your reply. I will follow up with the right details shortly.\n\nBest,"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Write a concise, polite email reply. Do not invent facts."},
            {"role": "user", "content": f"Incoming reply from {name}:\n{body}"},
        ],
        "temperature": 0.2,
    }
    req = request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"].strip()
