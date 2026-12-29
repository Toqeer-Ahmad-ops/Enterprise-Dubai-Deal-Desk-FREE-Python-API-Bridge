# Day 16 Python API Bridge: Deterministic Lead Scoring API

Python 3.13 | FastAPI | Pydantic | Docker | pytest

A stateless FastAPI service that scores Dubai real estate leads with deterministic rules. No LLM decides the score. Same input gives same score, same band, same reason codes, and bilingual English and Arabic messages.

## Why this exists

Day 14 and Day 15 proved a multi-agent supervisor, Finance RAG, MCP, reliability hardening, and eval gates inside n8n. Day 16 moves one deterministic decision outside n8n into a testable Python API, so scoring can be versioned, unit tested, containerized, and explained node by node in interviews.

Day 17 is the integration step. Day 16 does not write to a CRM, database, WhatsApp, or Telegram.

## Architecture

```text
Client or n8n HTTP node
        |
        v
POST /v1/leads/score
        |
        v
Pydantic strict request contract
        |
        v
Deterministic scoring rules
        |
        v
score + band + reasons + message_en + message_ar + needs_human + version
```

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Service health, name, and version |
| POST | `/v1/leads/score` | Score one structured lead |

## Request contract

| Field | Rule |
| --- | --- |
| `business_id` | Required string |
| `external_ref` | Required string |
| `language` | Optional, default `en`, only `en` or `ar` |
| `budget_aed` | Required number, validated by Pydantic |
| `location` | Required string |
| `bedrooms` | Required integer, studio is `0` |
| `timeline_days` | Required integer |
| `source` | Required, one of `whatsapp`, `web`, `referral`, `walk_in`, `other` |
| `idempotency_key` | Optional, derived as `business_id:external_ref` when omitted |

Invalid language, wrong types, missing required fields, and extra fields return HTTP 422 before scoring runs.

## Scoring rubric: Branch B

Branch B is a new structured rubric, not a copy of the old n8n message stub.

| Category | Max points |
| --- | ---: |
| Location | 25 |
| Budget | 30 |
| Bedrooms | 20 |
| Timeline | 15 |
| Source | 10 |

| Band | Score |
| --- | ---: |
| Hot | 70 or more |
| Warm | 40 to 69 |
| Cold | Below 40 |

`needs_human` is `true` only for unknown location. Exact bucket logic lives in `app/scoring.py` and is locked by pytest.

Locked proof cases:

| Case | Score | Band | needs_human |
| --- | ---: | --- | --- |
| Dubai Marina, AED 2,000,000, 2 bed, 7 days, WhatsApp | 93 | Hot | false |
| JVC, AED 1,000,000, 1 bed, 90 days, web | 59 | Warm | false |
| Unknown Area, AED 400,000, studio, 365 days, other | 20 | Cold | true |

## Branch B delta table

Old n8n stub scored message signals: location mention 25, budget mention 30, intent 20, detail length 10, urgency 15. Branch B scores structured fields. Tier agreement is reported honestly as n/N.

| Case | Old score | Old band | API score | API band | Agree |
| --- | ---: | --- | ---: | --- | --- |
| hot_locked | 100 | Hot | 93 | Hot | true |
| warm_locked | 85 | Hot | 59 | Warm | false |
| cold_unknown | 40 | Warm | 20 | Cold | false |
| no_signal | 0 | Cold | 20 | Cold | true |
| prime_urgent | 70 | Hot | 73 | Hot | true |
| known_only | 35 | Cold | 30 | Cold | true |
| unknown_rich_urgent | 75 | Hot | 71 | Hot | true |
| family_referral | 65 | Warm | 80 | Hot | false |

Tier agreement: **5/8**.

Delta explanation: the old stub over-scored mere mentions and intent, and under-scored structured value such as AED 1,500,000, 3 bedrooms, 30 day timeline, and referral source. Branch B is stricter and explainable.

Reproduce it while the Docker container is running:

```powershell
.\scripts\delta-proof.ps1 -BaseUrl http://127.0.0.1:8001
```

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a second PowerShell window:

```powershell
.\scripts\powershell-proof.ps1 -BaseUrl http://127.0.0.1:8000
```

## Run with Docker

```powershell
docker build -t day16-lead-scoring-api:1.0.0 .
docker run -d --name day16-api-test -p 127.0.0.1:8001:8000 day16-lead-scoring-api:1.0.0
.\scripts\powershell-proof.ps1 -BaseUrl http://127.0.0.1:8001
.\scripts\delta-proof.ps1 -BaseUrl http://127.0.0.1:8001
docker logs day16-api-test
docker stop day16-api-test
docker rm day16-api-test
```

Docker proof is isolated: image `day16-lead-scoring-api:1.0.0`, container `day16-api-test`, host `127.0.0.1:8001` to container `8000`. The existing n8n container is not modified.

Note: `docker.io/library/day16-lead-scoring-api:1.0.0` in build output is Docker default naming for a local image. It does not mean the image was pushed.

## Example payload

```json
{
  "business_id": "demo-biz",
  "external_ref": "ORD-9001",
  "budget_aed": 2000000,
  "location": "Dubai Marina",
  "bedrooms": 2,
  "timeline_days": 7,
  "source": "whatsapp"
}
```

Example response fields: `score`, `band`, `reasons`, `needs_human`, `message_en`, `message_ar`, `version`, and echoed `idempotency_key`.

## Tests and proof

- pytest suite: 27 passed at the Phase 5 gate
- PowerShell proof: health, Hot, Warm, Cold, invalid language 422
- Docker proof: same PowerShell proof against `127.0.0.1:8001`
- Delta proof: tier agreement 5/8 against the old n8n message stub
- Arabic proof: pytest verifies Arabic strings, PowerShell proof verifies Arabic codepoints after UTF-8 decoding

Windows PowerShell 5.1 note: `Invoke-RestMethod` can decode UTF-8 Arabic JSON as mojibake when no charset is present. The proof scripts read raw response bytes and decode UTF-8 explicitly.

## Limitations

- Stateless API: it does not remember previous requests
- It does **not** prevent duplicates by itself
- `idempotency_key` is derived and echoed on Day 16, not enforced with storage
- No authentication, database write, CRM write, WhatsApp send, or Telegram send
- Location handling is rule based, unknown locations set `needs_human: true`
- Docker proof is local only, not a cloud deployment

## Next step

Day 17: integrate this API with the existing automation stack, enforce idempotency with stored keys, and route Hot, Warm, Cold, and `needs_human` outcomes into CRM and notification workflows.