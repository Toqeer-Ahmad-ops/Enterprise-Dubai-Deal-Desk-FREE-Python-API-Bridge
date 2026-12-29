import pytest  # Import pytest for parametrized cases

from app.scoring import location_points  # Import the location matcher under test

PRIME = (25, "location_prime", False)  # Expected result for a prime area
KNOWN = (15, "location_known", False)  # Expected result for a known area
UNKNOWN = (5, "location_unknown", True)  # Expected result that goes to a human

@pytest.mark.parametrize("location,expected", [  # Each pair is one input and its expected result
    ("Not Dubai Marina", UNKNOWN),  # Extra words must not match
    ("Marina Mall Abu Dhabi", UNKNOWN),  # A different place containing "marina"
    ("Downtown Sharjah", UNKNOWN),  # A different emirate without a comma
    ("Downtown, Sharjah", UNKNOWN),  # A different emirate with a comma
    ("Palmera, Arabian Ranches", KNOWN),  # "palm" inside "Palmera" must not match
    ("Dubai Marina, Dubai", PRIME),  # A trailing city name is ignored
    ("دبي مارينا", PRIME),  # Arabic prime area
    ("المرابع العربية، دبي", KNOWN),  # Arabic known area with Arabic comma and city
])  # End of cases
def test_location_matching(location: str, expected: tuple[int, str, bool]) -> None:  # Run one case
    assert location_points(location) == expected  # Points, reason and human flag must all match