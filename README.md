# ✅🐍 Day 16/30 Python API Bridge - Enterprise Dubai Deal Desk - FREE Stack

## FastAPI Intake + Deterministic Scoring Service

![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white) 
![FastAPI Intake API](https://img.shields.io/badge/FastAPI-Intake_API-009688?style=flat-square&logo=fastapi&logoColor=white) 
![Pydantic Validation](https://img.shields.io/badge/Pydantic-Validation-E92063?style=flat-square&logo=pydantic&logoColor=white) 
![Docker Healthy](https://img.shields.io/badge/Docker-Healthy-2496ED?style=flat-square&logo=docker&logoColor=white) 
![pytest 35 passed](https://img.shields.io/badge/pytest-35_passed-0A9EDC?style=flat-square&logo=pytest&logoColor=white) 
![Deterministic Scoring](https://img.shields.io/badge/Scoring-Deterministic-1F6FEB?style=flat-square) 
![EN AR Messages](https://img.shields.io/badge/Messages-EN%2FAR-7C3AED?style=flat-square) 
![FREE Stack](https://img.shields.io/badge/FREE-Stack-16A34A?style=flat-square) 
![Dubai UAE](https://img.shields.io/badge/Dubai-UAE-F59E0B?style=flat-square)

Bounded Python service that moves lead scoring out of the n8n supervisor into a testable API contract: Pydantic validation, deterministic Branch B scoring, bilingual EN/AR message, and human flag only for unknown location. No LLM. No database. No CRM write.

> Day 16/30 UAE AI Automation Sprint | Hot 93 | Warm 59 | Cold 20 | pytest 35 passed | Docker healthy | Tier agreement 5/8 disclosed

> Portfolio pilot. Not production deployed. Duplicate prevention stays in caller and database layer, documented in limitations.

## 📊 Proof Snapshot

| Proof | Result |
| --- | --- |
| Hot lead | Score 93, band `hot` |
| Warm lead | Score 59, band `warm` |
| Cold unknown location | Score 20, band `cold`, `needs_human=true` |
| Invalid language | HTTP 422 validation response |
| pytest | 35 passed |
| Docker | Healthy on `127.0.0.1:8001` to container `8000` |
| n8n parity delta | Tier agreement 5/8, disagreements explained |

<p align="center">
  <img src="screenshots/day16-proof-poster.png" alt="Day 16 Docker PowerShell proof and n8n parity delta table" width="640">
</p>

## Why this exists

[Day 14/15 Multi-Agent Supervisor](https://github.com/Toqeer-Ahmad-ops/Enterprise-Dubai-Deal-Desk-FREE-Multi-Agent-Supervisor) proved bounded routing, Finance RAG EN/AR, idempotent intake, CRM dispatch, and reliability hardening inside n8n. Scoring inside a workflow is hard to unit test, version, and reuse.

Day 16 moves lead scoring into a Python API bridge with a new structured rubric. n8n, CRM, or WhatsApp adapter can call the same contract, and pytest proves boundaries without LLM, database, secrets, or CRM write.

## Architecture

```mermaid
flowchart TD
    A[Client / n8n / CRM / WhatsApp adapter] --> B[POST /v1/leads/score]
    B --> C[Pydantic validation]
    C -->|Invalid| D[422 response]
    C -->|Valid| E[Deterministic Branch B scoring]
    E --> F[Band + score breakdown]
    F --> G[EN/AR message + needs_human flag]
    G --> H[JSON response only]
    H --> I[No database write]
    H --> J[No CRM write]
    H --> K[No LLM call]

    classDef primary fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#f8fafc;
    classDef success fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#ecfdf5;
    classDef alert fill:#7f1d1d,stroke:#ef4444,stroke-width:2px,color:#fef2f2;

    class A,B,C,E primary;
    class F,G,H,I,J,K success;
    class D alert;
```

API returns JSON only. Caller owns persistence, duplicate prevention, CRM dispatch, and follow-up.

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

Location matching uses the exact area name, in English or Arabic. In a comma separated address the last part counts, ignoring a trailing Dubai or UAE. Anything else scores as unknown and goes to human review. Substring matching was removed after it marked `Downtown Sharjah` as prime.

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
docker build -t day16-lead-scoring-api:1.0.1 .
docker run -d --name day16-api-test -p 127.0.0.1:8001:8000 day16-lead-scoring-api:1.0.1
.\scripts\powershell-proof.ps1 -BaseUrl http://127.0.0.1:8001
.\scripts\delta-proof.ps1 -BaseUrl http://127.0.0.1:8001
docker logs day16-api-test
docker stop day16-api-test
docker rm day16-api-test
```

Docker proof is isolated: image `day16-lead-scoring-api:1.0.1`, container `day16-api-test`, host `127.0.0.1:8001` to container `8000`. The existing n8n container is not modified.

Note: `docker.io/library/day16-lead-scoring-api:1.0.1` in build output is Docker default naming for a local image. It does not mean the image was pushed.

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

- pytest suite: 35 passed after the location matching fix (the proof poster shows the earlier 27)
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
---

## 👨‍💻 Author

Toqeer Ahmad

- GitHub: https://github.com/Toqeer-Ahmad-ops
- LinkedIn: https://www.linkedin.com/in/toqeer-ahmad-498800220

## 📄 License

All rights reserved. Portfolio review only. No reuse, copying, modification, redistribution, or derivative work without written permission. See `LICENSE.md`.

## 🔗 Related

- Day 14/15 Multi-Agent Supervisor: https://github.com/Toqeer-Ahmad-ops/Enterprise-Dubai-Deal-Desk-FREE-Multi-Agent-Supervisor
- UAE AI Sprint: https://github.com/Toqeer-Ahmad-ops/UAE-AI-Sprint
