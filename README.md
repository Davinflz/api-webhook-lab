# API & Webhook Lab

A small learning project to understand how APIs and webhooks work from a **technical support** point of view: how to call an API, read its status codes, and how a provider sends events to my server and how I verify them.

Built with Python (Flask + requests). I wrote it to practice the concepts behind messaging platforms such as the WhatsApp Business Platform, where support engineers debug failed calls and missing webhooks every day.

## Concepts in one minute

| Concept | What it is | In this project |
|---|---|---|
| **API call** | I ask the provider for data or send data (request → response) | `api_client.py` |
| **Webhook** | The provider calls *my* URL when an event happens | `webhook_receiver.py` |
| **Status code** | 2xx ok · 4xx my request is wrong · 5xx provider problem | `explain_status()` |
| **Signature (HMAC)** | Proof that the webhook really comes from the provider and was not altered | `valid_signature()` |
| **Verification handshake** | The provider first checks I own the URL (`hub.challenge`) | `GET /webhook` |

## Setup

```bash
pip install -r requirements.txt
```

## 1. Call an API (GET and POST)

```bash
python api_client.py get 1
python api_client.py post "My title" "My body"
```

Same calls with **cURL**:

```bash
curl -i https://jsonplaceholder.typicode.com/posts/1
curl -i -X POST https://jsonplaceholder.typicode.com/posts \
  -H "Content-Type: application/json" \
  -d '{"title":"My title","body":"My body","userId":1}'
```

In **Postman**: new request → GET `https://jsonplaceholder.typicode.com/posts/1` → Send. Then POST with body *raw → JSON*. Compare the status codes: `200` for GET, `201` for a created resource.

## 2. Receive a webhook

Terminal 1:

```bash
python webhook_receiver.py
```

Terminal 2:

```bash
python send_test_webhook.py        # valid signature -> 200, event saved in events.log
python send_test_webhook.py bad    # wrong signature -> 401, event rejected
curl "http://127.0.0.1:5001/webhook?hub.mode=subscribe&hub.verify_token=my-verify-token&hub.challenge=777"   # echoes 777
```

To receive real webhooks from the internet, expose the port with a tunnel (for example ngrok) and register that URL in the provider's dashboard.

## 3. Tests

```bash
pip install pytest
python -m pytest -q
```

Covers: verification ok / wrong token, valid event accepted, bad signature rejected, missing signature rejected.

## Support troubleshooting notes

| Symptom | Likely cause | First check |
|---|---|---|
| `401` on my API call | Missing or expired token | Authorization header, token validity |
| `404` | Wrong URL or ID | Endpoint path, API version |
| `429` | Rate limit | Wait, retry with backoff |
| `5xx` | Provider-side issue | Provider status page, escalate with request ID and timestamp |
| Webhook never arrives | URL not public, wrong URL, or handshake failed | Is the URL reachable from outside? Did verification return the challenge? |
| Webhook arrives but is rejected | Signature mismatch | Same secret on both sides? Using the raw body, not re-serialized JSON? |
| Provider retries the same event | My server was slow or returned non-2xx | Reply `200` fast and process heavy work separately |

## What I learned

- An API call is a request I make; a webhook is a request the provider makes to me.
- Status codes tell me whose side the problem is on before I read any logs.
- Webhooks must be verified (signature), answered quickly, and handled safely if the same event arrives twice.

## Next steps

- Store events in a database and avoid processing duplicates (idempotency).
- Add retry with exponential backoff to the API client.
- Test a real provider sandbox (for example WhatsApp Cloud API test numbers).
