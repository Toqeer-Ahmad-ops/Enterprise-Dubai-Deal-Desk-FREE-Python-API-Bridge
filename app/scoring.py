from dataclasses import dataclass  # Import dataclass for a small immutable result object

from app.models import Band, LeadScoreRequest  # Import the band type and validated request model

PRIME_LOCATION_ALIASES = (  # Start prime location aliases worth 25 points
    "marina", "dubai marina", "downtown", "downtown dubai",  # Prime aliases for Marina and Downtown
    "palm", "palm jumeirah", "jbr", "jumeirah beach residence",  # Prime aliases for Palm and JBR
    "business bay", "jbr walk",  # Prime aliases for Business Bay and JBR Walk
)  # End prime location aliases

KNOWN_LOCATION_ALIASES = (  # Start known location aliases worth 15 points
    "jvc", "jumeirah village circle", "jlt", "jumeirah lake towers",  # Known aliases for JVC and JLT
    "dubai hills", "dubai hills estate", "arabian ranches", "dubai south",  # Known aliases for Hills, Ranches, and South
    "al furjan", "motor city", "sports city", "damac hills",  # Known aliases for Furjan, Motor, Sports, and Damac
    "mudon", "town square",  # Known aliases for Mudon and Town Square
)  # End known location aliases

SOURCE_POINTS = {  # Start source points worth up to 10 points
    "referral": 10,  # Referral leads get full source points
    "walk_in": 10,  # Walk-in leads get full source points
    "whatsapp": 8,  # WhatsApp leads get eight source points
    "web": 6,  # Web leads get six source points
    "other": 3,  # Other sources get three source points
}  # End source points

@dataclass(frozen=True)  # Make the scoring result immutable after creation
class ScoreResult:  # Define the internal deterministic scoring result
    score: int  # Store the total score from 0 to 100
    band: Band  # Store Hot, Warm, or Cold
    reasons: tuple[str, ...]  # Store ordered scoring reason codes
    needs_human: bool  # Store whether human review is required
    breakdown: dict[str, int]  # Store points by scoring component

ARABIC_PRIME_ALIASES = (  # Start Arabic names for prime areas
    "دبي مارينا", "مرسى دبي", "وسط مدينة دبي", "نخلة جميرا",  # Marina, Downtown, and Palm
    "الخليج التجاري",  # Business Bay
)  # End Arabic prime names

ARABIC_KNOWN_ALIASES = (  # Start Arabic names for known areas
    "قرية جميرا الدائرية", "أبراج بحيرة جميرا", "دبي هيلز", "المرابع العربية",  # JVC, JLT, Hills, and Ranches
)  # End Arabic known names

def normalize_location(location: str) -> str:  # Normalize location text for matching
    cleaned = location.lower().replace("-", " ").replace("_", " ")  # Lowercase and replace separators with spaces
    return " ".join(cleaned.split())  # Collapse repeated spaces into one space

def area_name(location: str) -> str:  # Pick the area part of a comma separated address
    parts = [normalize_location(part) for part in location.replace("،", ",").split(",")]  # Split on English and Arabic commas
    parts = [part for part in parts if part]  # Drop empty parts
    while len(parts) > 1 and parts[-1] in ("dubai", "uae", "دبي"):  # Check for a trailing city or country
        parts.pop()  # Remove it so the area is last
    return parts[-1] if parts else ""  # Return the last part, or nothing

def location_points(location: str) -> tuple[int, str, bool]:  # Score location and return points, reason, human flag
    area = area_name(location)  # Extract the area once
    if area in PRIME_LOCATION_ALIASES + ARABIC_PRIME_ALIASES:  # Require an exact prime name
        return 25, "location_prime", False  # Prime location gets 25 and no human review
    if area in KNOWN_LOCATION_ALIASES + ARABIC_KNOWN_ALIASES:  # Require an exact known name
        return 15, "location_known", False  # Known location gets 15 and no human review
    return 5, "location_unknown", True  # Anything else gets 5 and needs human review

def budget_points(budget_aed: int) -> tuple[int, str]:  # Score budget amount and return points plus reason
    if budget_aed >= 2_000_000:  # Check the highest budget tier first
        return 30, "budget_2m_plus"  # Budget at or above 2M gets 30 points
    if budget_aed >= 1_500_000:  # Check the 1.5M budget tier
        return 25, "budget_1_5m_plus"  # Budget at or above 1.5M gets 25 points
    if budget_aed >= 1_000_000:  # Check the 1M budget tier
        return 20, "budget_1m_plus"  # Budget at or above 1M gets 20 points
    if budget_aed >= 750_000:  # Check the 750k budget tier
        return 15, "budget_750k_plus"  # Budget at or above 750k gets 15 points
    if budget_aed >= 500_000:  # Check the 500k budget tier
        return 10, "budget_500k_plus"  # Budget at or above 500k gets 10 points
    return 5, "budget_below_500k"  # Budget below 500k gets 5 points

def bedroom_points(bedrooms: int) -> tuple[int, str]:  # Score bedrooms and return points plus reason
    if bedrooms >= 4:  # Check four or more bedrooms first
        return 20, "bedrooms_4_plus"  # Four or more bedrooms get 20 points
    if bedrooms == 3:  # Check exactly three bedrooms
        return 18, "bedrooms_3"  # Three bedrooms get 18 points
    if bedrooms == 2:  # Check exactly two bedrooms
        return 15, "bedrooms_2"  # Two bedrooms get 15 points
    if bedrooms == 1:  # Check exactly one bedroom
        return 10, "bedrooms_1"  # One bedroom gets 10 points
    return 6, "bedrooms_studio"  # Studio gets 6 points

def timeline_points(timeline_days: int) -> tuple[int, str]:  # Score timeline and return points plus reason
    if timeline_days <= 7:  # Check the most urgent timeline first
        return 15, "timeline_7_days_or_less"  # Seven days or less gets 15 points
    if timeline_days <= 30:  # Check the thirty day timeline tier
        return 12, "timeline_30_days_or_less"  # Thirty days or less gets 12 points
    if timeline_days <= 90:  # Check the ninety day timeline tier
        return 8, "timeline_90_days_or_less"  # Ninety days or less gets 8 points
    if timeline_days <= 180:  # Check the one hundred eighty day tier
        return 4, "timeline_180_days_or_less"  # One hundred eighty days or less gets 4 points
    return 1, "timeline_over_180_days"  # Timeline above 180 days gets 1 point

def source_points(source: str) -> tuple[int, str]:  # Score lead source and return points plus reason
    return SOURCE_POINTS[source], f"source_{source}"  # Look up locked source points and build the reason code

def score_band(score: int) -> Band:  # Convert a numeric score into Hot, Warm, or Cold
    if score >= 70:  # Check the Hot threshold first
        return "Hot"  # Score at or above 70 is Hot
    if score >= 40:  # Check the Warm threshold second
        return "Warm"  # Score at or above 40 is Warm
    return "Cold"  # Score below 40 is Cold

def score_lead(request: LeadScoreRequest) -> ScoreResult:  # Score one validated lead request deterministically
    location_score, location_reason, needs_human = location_points(request.location)  # Score location and human flag
    budget_score, budget_reason = budget_points(request.budget_aed)  # Score budget amount
    bedroom_score, bedroom_reason = bedroom_points(request.bedrooms)  # Score bedroom count
    timeline_score, timeline_reason = timeline_points(request.timeline_days)  # Score buying timeline
    source_score, source_reason = source_points(request.source)  # Score lead source
    breakdown = {  # Start the component breakdown dictionary
        "location": location_score,  # Store location points
        "budget": budget_score,  # Store budget points
        "bedrooms": bedroom_score,  # Store bedroom points
        "timeline": timeline_score,  # Store timeline points
        "source": source_score,  # Store source points
    }  # End the component breakdown dictionary
    score = sum(breakdown.values())  # Add all component points into the total score
    reasons = (location_reason, budget_reason, bedroom_reason, timeline_reason, source_reason)  # Keep reasons in rubric order
    return ScoreResult(score=score, band=score_band(score), reasons=reasons, needs_human=needs_human, breakdown=breakdown)  # Return the immutable scoring result