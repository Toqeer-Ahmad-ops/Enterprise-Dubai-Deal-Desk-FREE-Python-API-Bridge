from fastapi.testclient import TestClient  # Import the in-process API test client

from app.main import app  # Import the FastAPI application under test

client = TestClient(app)  # Create one test client for this module

def valid_payload() -> dict[str, object]:  # Build one valid Hot API payload
    return {  # Start the valid Hot payload
        "business_id": "demo-biz",  # Set the business identifier
        "external_ref": "ORD-9001",  # Set the external reference
        "budget_aed": 2_000_000,  # Set a 2M AED budget
        "location": "Dubai Marina",  # Set a prime location
        "bedrooms": 2,  # Set two bedrooms
        "timeline_days": 7,  # Set a seven day timeline
        "source": "whatsapp",  # Set WhatsApp source
    }  # End the valid Hot payload

def test_score_endpoint_hot_response() -> None:  # Test the full Hot endpoint response
    response = client.post("/v1/leads/score", json=valid_payload())  # Send the Hot payload to the endpoint
    assert response.status_code == 200  # Valid payload must return HTTP 200
    body = response.json()  # Decode the JSON response body
    assert set(body.keys()) == {"business_id", "external_ref", "idempotency_key", "score", "band", "reasons", "message_en", "message_ar", "needs_human", "version"}  # Response must contain only locked fields
    assert body["business_id"] == "demo-biz"  # Business identifier must be echoed
    assert body["external_ref"] == "ORD-9001"  # External reference must be echoed
    assert body["idempotency_key"] == "demo-biz:ORD-9001"  # Derived idempotency key must be echoed
    assert body["score"] == 93  # Hot payload must score 93
    assert body["band"] == "Hot"  # Hot payload must return Hot band
    assert body["reasons"] == ["location_prime", "budget_2m_plus", "bedrooms_2", "timeline_7_days_or_less", "source_whatsapp"]  # Reasons must match the rubric order
    assert "Dubai Marina" in body["message_en"]  # English message must include the location
    assert "شكرًا" in body["message_ar"]  # Arabic message must contain Arabic text
    assert body["needs_human"] is False  # Prime location must not need human review
    assert body["version"] == "1.0.0"  # API version must stay locked

def test_score_endpoint_unknown_location_needs_human() -> None:  # Test unknown location through the endpoint
    payload = valid_payload()  # Start from the valid payload
    payload.update({"language": "ar", "location": "Unknown Area", "budget_aed": 400_000, "bedrooms": 0, "timeline_days": 365, "source": "other"})  # Change the payload to the Cold unknown case
    response = client.post("/v1/leads/score", json=payload)  # Send the Cold unknown payload
    assert response.status_code == 200  # Valid Cold payload must return HTTP 200
    body = response.json()  # Decode the JSON response body
    assert body["score"] == 20  # Cold unknown payload must score 20
    assert body["band"] == "Cold"  # Cold unknown payload must return Cold band
    assert body["needs_human"] is True  # Unknown location must need human review
    assert "specialist will verify" in body["message_en"]  # English message must explain human verification
    assert "سيتحقق مختص" in body["message_ar"]  # Arabic message must explain human verification

def test_score_endpoint_rejects_invalid_language() -> None:  # Test unsupported language returns 422
    payload = valid_payload()  # Start from the valid payload
    payload["language"] = "fr"  # Set an unsupported language
    response = client.post("/v1/leads/score", json=payload)  # Send the invalid language payload
    assert response.status_code == 422  # Invalid language must return HTTP 422

def test_score_endpoint_rejects_missing_business_id() -> None:  # Test missing business identifier returns 422
    payload = valid_payload()  # Start from the valid payload
    del payload["business_id"]  # Remove the required business identifier
    response = client.post("/v1/leads/score", json=payload)  # Send the incomplete payload
    assert response.status_code == 422  # Missing business identifier must return HTTP 422

def test_score_endpoint_rejects_old_message_field() -> None:  # Test old message field returns 422
    payload = valid_payload()  # Start from the valid payload
    payload["message"] = "new lead Marina"  # Add the old unstructured message field
    response = client.post("/v1/leads/score", json=payload)  # Send the extra field payload
    assert response.status_code == 422  # Extra message field must return HTTP 422