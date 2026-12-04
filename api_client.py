"""Small API client: GET and POST against a REST API, with status-code handling.

Default API: JSONPlaceholder (free, no key). Change BASE_URL to try another one.
Usage:
    python api_client.py get 1
    python api_client.py post "My title" "My body"
"""
import json
import sys

import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 10  # seconds: never call an API without a timeout


def explain_status(code: int) -> str:
    """Translate an HTTP status code into what a support engineer would say."""
    if 200 <= code < 300:
        return "Success."
    if code == 400:
        return "Bad request: the data we sent is malformed or missing a field."
    if code in (401, 403):
        return "Auth problem: missing/invalid token (401) or no permission (403)."
    if code == 404:
        return "Not found: wrong URL or the resource does not exist."
    if code == 429:
        return "Rate limited: too many requests, wait and retry."
    if 500 <= code < 600:
        return "Server error: the problem is on the provider's side, escalate."
    return "Unexpected status, check the provider's documentation."


def request_json(method: str, path: str, **kwargs):
    url = f"{BASE_URL}{path}"
    try:
        response = requests.request(method, url, timeout=TIMEOUT, **kwargs)
    except requests.exceptions.Timeout:
        print(f"[ERROR] Timeout calling {url}")
        return None
    except requests.exceptions.ConnectionError:
        print(f"[ERROR] Could not connect to {url} (DNS, network or firewall?)")
        return None

    print(f"{method} {url} -> {response.status_code}  ({explain_status(response.status_code)})")
    try:
        return response.json()
    except ValueError:
        print("[WARN] Response is not valid JSON:", response.text[:200])
        return None


def get_post(post_id: int):
    return request_json("GET", f"/posts/{post_id}")


def create_post(title: str, body: str):
    payload = {"title": title, "body": body, "userId": 1}
    return request_json("POST", "/posts", json=payload)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "get":
        data = get_post(int(sys.argv[2]))
    elif len(sys.argv) >= 4 and sys.argv[1] == "post":
        data = create_post(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
        sys.exit(1)
    if data is not None:
        print(json.dumps(data, indent=2, ensure_ascii=False))
