from app.messages import build_messages  # Import the bilingual message builder
from app.models import LeadScoreRequest, LeadScoreResponse  # Import request and response contracts
from app.scoring import score_lead  # Import the deterministic scoring function
from fastapi import FastAPI  # Import the FastAPI application class

API_VERSION = "1.0.0"  # Single API version reused by health and scoring responses
SERVICE_NAME = "lead-scoring-api"  # Stable service name returned by the health endpoint

app = FastAPI(title="Lead Scoring API", version=API_VERSION)  # Create the FastAPI application object

@app.get("/health")  # Register the health check endpoint
def health() -> dict[str, str]:  # Return service health as JSON
    return {"status": "ok", "service": SERVICE_NAME, "version": API_VERSION}  # Return status, service, and version

@app.post("/v1/leads/score", response_model=LeadScoreResponse)  # Register the versioned scoring endpoint
def score_lead_endpoint(request: LeadScoreRequest) -> LeadScoreResponse:  # Accept only a validated scoring request
    result = score_lead(request)  # Run the deterministic scoring engine
    message_en, message_ar = build_messages(request, result)  # Build both language messages
    return LeadScoreResponse(  # Start the locked response model
        business_id=request.business_id,  # Echo the business identifier
        external_ref=request.external_ref,  # Echo the external reference
        idempotency_key=request.idempotency_key or f"{request.business_id}:{request.external_ref}",  # Echo the explicit or derived key
        score=result.score,  # Return the deterministic total score
        band=result.band,  # Return Hot, Warm, or Cold
        reasons=list(result.reasons),  # Convert ordered reason codes to a JSON list
        message_en=message_en,  # Return the English message
        message_ar=message_ar,  # Return the Arabic message
        needs_human=result.needs_human,  # Return the human review flag
        version=API_VERSION,  # Return the locked API version
    )  # End the locked response model