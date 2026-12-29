from typing import Literal  # Import Literal for fixed allowed values

from pydantic import BaseModel, ConfigDict, Field, model_validator  # Import Pydantic model, config, field rules, and validator

Language = Literal["en", "ar"]  # Allow English or Arabic only
Source = Literal["referral", "walk_in", "whatsapp", "web", "other"]  # Allow only the locked lead sources
Band = Literal["Hot", "Warm", "Cold"]  # Allow only the locked score bands

class LeadScoreRequest(BaseModel):  # Define the validated scoring request contract
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)  # Reject unknown fields and trim strings

    business_id: str = Field(min_length=1, max_length=100)  # Require the business identifier with no demo default
    external_ref: str = Field(min_length=1, max_length=100)  # Require the external lead reference with no demo default
    language: Language = "en"  # Default language to English and allow only en or ar
    budget_aed: int = Field(gt=0, le=100_000_000)  # Require a positive AED budget within a sanity limit
    location: str = Field(min_length=1, max_length=100)  # Require the requested Dubai location
    bedrooms: int = Field(ge=0, le=20)  # Require bedrooms where 0 means studio
    timeline_days: int = Field(ge=0, le=3650)  # Require buying timeline in days within a sanity limit
    source: Source  # Require one locked lead source value
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=220)  # Allow an optional caller idempotency key

    @model_validator(mode="after")  # Run this validator after all fields pass validation
    def fill_idempotency_key(self) -> "LeadScoreRequest":  # Derive the key when the caller did not send one
        if self.idempotency_key is None:  # Check whether the caller omitted the key
            self.idempotency_key = f"{self.business_id}:{self.external_ref}"  # Build the locked business and reference format
        return self  # Return the validated request model

class LeadScoreResponse(BaseModel):  # Define the validated scoring response contract
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)  # Reject unknown fields and trim strings

    business_id: str = Field(min_length=1, max_length=100)  # Echo the business identifier
    external_ref: str = Field(min_length=1, max_length=100)  # Echo the external lead reference
    idempotency_key: str = Field(min_length=1, max_length=220)  # Echo the explicit or derived idempotency key
    score: int = Field(ge=0, le=100)  # Return the deterministic score from 0 to 100
    band: Band  # Return Hot, Warm, or Cold
    reasons: list[str] = Field(min_length=1)  # Return at least one scoring reason code
    message_en: str = Field(min_length=1)  # Return the English lead message
    message_ar: str = Field(min_length=1)  # Return the Arabic lead message
    needs_human: bool  # Return true only when human review is required
    version: str = Field(min_length=1)  # Return the API scoring version