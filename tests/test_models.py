import pytest  # Import pytest for exception assertions

from pydantic import ValidationError  # Import the Pydantic validation exception

from app.models import LeadScoreRequest  # Import the request contract under test

def valid_payload() -> dict[str, object]:  # Build one valid request payload for reuse
    return {  # Start the valid payload dictionary
        "business_id": " demo-biz ",  # Include spaces to prove string trimming
        "external_ref": " ORD-9001 ",  # Include spaces to prove string trimming
        "budget_aed": 2_000_000,  # Set a two million AED budget
        "location": " Dubai Marina ",  # Include spaces to prove string trimming
        "bedrooms": 2,  # Set a two bedroom request
        "timeline_days": 7,  # Set a seven day buying timeline
        "source": "whatsapp",  # Set a locked lead source
    }  # End the valid payload dictionary

def test_request_defaults_and_derived_idempotency_key() -> None:  # Test defaults, trimming, and key derivation
    request = LeadScoreRequest(**valid_payload())  # Validate the payload without language or key
    assert request.business_id == "demo-biz"  # Business identifier must be trimmed
    assert request.external_ref == "ORD-9001"  # External reference must be trimmed
    assert request.location == "Dubai Marina"  # Location must be trimmed
    assert request.language == "en"  # Language must default to English
    assert request.idempotency_key == "demo-biz:ORD-9001"  # Key must use the locked derived format

def test_request_preserves_explicit_language_and_key() -> None:  # Test explicit Arabic and caller key
    payload = valid_payload()  # Start from the valid payload
    payload["language"] = "ar"  # Set Arabic explicitly
    payload["idempotency_key"] = "custom-key-123"  # Set a caller supplied key
    request = LeadScoreRequest(**payload)  # Validate the explicit payload
    assert request.language == "ar"  # Arabic must be preserved
    assert request.idempotency_key == "custom-key-123"  # Caller key must be preserved

def test_request_rejects_missing_business_id() -> None:  # Test business identifier is required
    payload = valid_payload()  # Start from the valid payload
    del payload["business_id"]  # Remove the required business identifier
    with pytest.raises(ValidationError):  # Expect Pydantic to reject the payload
        LeadScoreRequest(**payload)  # Validate the incomplete payload

def test_request_rejects_missing_external_ref() -> None:  # Test external reference is required
    payload = valid_payload()  # Start from the valid payload
    del payload["external_ref"]  # Remove the required external reference
    with pytest.raises(ValidationError):  # Expect Pydantic to reject the payload
        LeadScoreRequest(**payload)  # Validate the incomplete payload

def test_request_rejects_invalid_language() -> None:  # Test only en and ar are allowed
    payload = valid_payload()  # Start from the valid payload
    payload["language"] = "fr"  # Set an unsupported language
    with pytest.raises(ValidationError):  # Expect Pydantic to reject the payload
        LeadScoreRequest(**payload)  # Validate the unsupported language payload

def test_request_rejects_zero_budget() -> None:  # Test budget must be positive
    payload = valid_payload()  # Start from the valid payload
    payload["budget_aed"] = 0  # Set an invalid zero budget
    with pytest.raises(ValidationError):  # Expect Pydantic to reject the payload
        LeadScoreRequest(**payload)  # Validate the zero budget payload

def test_request_rejects_old_message_field() -> None:  # Test the old message field is not accepted
    payload = valid_payload()  # Start from the valid payload
    payload["message"] = "new lead Marina"  # Add the old unstructured message field
    with pytest.raises(ValidationError):  # Expect Pydantic to reject the extra field
        LeadScoreRequest(**payload)  # Validate the payload with an extra field