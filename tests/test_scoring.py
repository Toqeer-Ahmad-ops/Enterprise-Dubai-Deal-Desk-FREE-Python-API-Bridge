import pytest  # Import pytest for parametrized boundary tests

from app.models import LeadScoreRequest  # Import the validated request model
from app.scoring import budget_points, location_points, score_band, score_lead, timeline_points  # Import scoring functions under test

def make_request(**overrides: object) -> LeadScoreRequest:  # Build a valid Hot request with optional overrides
    payload: dict[str, object] = {  # Start the default Hot payload
        "business_id": "demo-biz",  # Set the business identifier
        "external_ref": "ORD-9001",  # Set the external reference
        "budget_aed": 2_000_000,  # Set a 2M AED budget
        "location": "Dubai Marina",  # Set a prime location
        "bedrooms": 2,  # Set two bedrooms
        "timeline_days": 7,  # Set a seven day timeline
        "source": "whatsapp",  # Set WhatsApp source
    }  # End the default Hot payload
    payload.update(overrides)  # Apply test-specific field overrides
    return LeadScoreRequest(**payload)  # Validate and return the request model

def test_hot_lead_scores_93() -> None:  # Test the locked Hot example
    result = score_lead(make_request())  # Score the default Hot request
    assert result.score == 93  # Hot example must score 25 plus 30 plus 15 plus 15 plus 8
    assert result.band == "Hot"  # Hot example must be in the Hot band
    assert result.needs_human is False  # Known prime location must not need human review
    assert result.breakdown == {"location": 25, "budget": 30, "bedrooms": 15, "timeline": 15, "source": 8}  # Breakdown must match the rubric
    assert result.reasons == ("location_prime", "budget_2m_plus", "bedrooms_2", "timeline_7_days_or_less", "source_whatsapp")  # Reasons must stay in rubric order

def test_warm_lead_scores_59() -> None:  # Test the locked Warm example
    request = make_request(location="JVC", budget_aed=1_000_000, bedrooms=1, timeline_days=90, source="web")  # Build the Warm request
    result = score_lead(request)  # Score the Warm request
    assert result.score == 59  # Warm example must score 15 plus 20 plus 10 plus 8 plus 6
    assert result.band == "Warm"  # Warm example must be in the Warm band
    assert result.needs_human is False  # Known location must not need human review

def test_cold_unknown_location_needs_human() -> None:  # Test unknown location human review
    request = make_request(location="Unknown Area", budget_aed=400_000, bedrooms=0, timeline_days=365, source="other")  # Build the Cold request
    result = score_lead(request)  # Score the Cold request
    assert result.score == 20  # Cold example must score 5 plus 5 plus 6 plus 1 plus 3
    assert result.band == "Cold"  # Cold example must be in the Cold band
    assert result.needs_human is True  # Unknown location must need human review
    assert result.reasons[0] == "location_unknown"  # First reason must explain unknown location

@pytest.mark.parametrize("score,expected_band", [(39, "Cold"), (40, "Warm"), (41, "Warm"), (69, "Warm"), (70, "Hot"), (71, "Hot")])  # Run all band boundary cases
def test_score_band_boundaries(score: int, expected_band: str) -> None:  # Test Hot and Warm thresholds
    assert score_band(score) == expected_band  # Each boundary score must map to the locked band

def test_budget_boundary_at_two_million() -> None:  # Test the top budget threshold
    assert budget_points(1_999_999) == (25, "budget_1_5m_plus")  # Just below 2M stays in the 1.5M tier
    assert budget_points(2_000_000) == (30, "budget_2m_plus")  # Exactly 2M enters the top tier

@pytest.mark.parametrize("location", ["Dubai Marina", "Business-Bay", "JBR Walk"])  # Run prime alias normalization cases
def test_location_normalization_prime_aliases(location: str) -> None:  # Test prime location matching
    assert location_points(location) == (25, "location_prime", False)  # Each prime alias must score 25 without human review

def test_timeline_boundary_at_seven_days() -> None:  # Test the urgent timeline threshold
    assert timeline_points(7) == (15, "timeline_7_days_or_less")  # Exactly seven days gets full timeline points
    assert timeline_points(8) == (12, "timeline_30_days_or_less")  # Eight days drops to the thirty day tier