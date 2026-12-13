import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional



# Below is a minimal and custom .env loader function
# However, python standard env loader can be used 
def custom_load_dotenv() -> None:
    """Minimal .env loader (no extra packages required)."""
    for candidate in (Path.cwd() / ".env", Path(__file__).resolve().parent.parent / ".env"):
        if candidate.exists():
            for raw in candidate.read_text().splitlines():
                line = raw.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            break


def test_oxylabs_search(query: str, max_results: int = 4, location: str = "EU") -> dict:
    custom_load_dotenv()
    api_key = os.environ.get("OXYLABS_KEY") or os.environ.get("OXYLABS_API_KEY")
    if not api_key:
        raise ValueError("Missing OXYLABS_KEY (or OXYLABS_API_KEY) in environment or .env.")

    url = "https://webapi.oxylabs.io/v1/search"
    payload = {
        "query": query,
        "max_results": max_results,
        "location": location,
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Oxylabs API error {e.code}: {error_body}") from e

    
def test_oxylabs_scrape(
    url_to_scrape: str,
    extract_prompt: Optional[str] = None,
    run_js: bool = True,
) -> dict:
    custom_load_dotenv()
    api_key = os.environ.get("OXYLABS_KEY") or os.environ.get("OXYLABS_API_KEY")
    if not api_key:
        raise ValueError("Missing OXYLABS_KEY (or OXYLABS_API_KEY) in environment or .env.")

    endpoint = "https://webapi.oxylabs.io/v1/scrape"
    payload = {
        "url": url_to_scrape,
        "output": ["markdown"],
        "run_js": run_js,
    }

    if extract_prompt:
        payload["output"].append("json")
        payload["json"] = {"prompt": extract_prompt}

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Oxylabs API error {e.code}: {error_body}") from e