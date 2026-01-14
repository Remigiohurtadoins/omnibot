"""
Pydantic Models for Type Safety and Validation

This module demonstrates OmniBot's use of Pydantic for:
- Runtime type validation
- Auto JSON serialization
- Self-documenting APIs
- IDE autocomplete support
"""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Enums for Type Safety
# ============================================================================

class ProcessingType(str, Enum):
    """Types of query processing."""

    FAQ = "FAQ"
    CONTEXT_QUESTION = "CONTEXT_QUESTION"
    DATA_QUESTION = "DATA_QUESTION"
    ERROR = "ERROR"


class KBStatus(str, Enum):
    """Knowledge base status states."""

    READY = "READY"
    NOT_READY = "NOT_READY"
    BUILDING = "BUILDING"
    ERROR = "ERROR"


# ============================================================================
# Request/Response Models
# ============================================================================

class HealthCheckResponse(BaseModel):
    """Health check endpoint response."""

    status: str = Field(..., description="Service health status")
    timestamp: float = Field(..., description="Current Unix timestamp")
    service: str = Field(..., description="Service name")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": 1735578000.0,
                "service": "OmniBot AI Assistant",
            }
        }


class KnowledgeBaseStatusResponse(BaseModel):
    """Knowledge base status with role-based messaging."""

    status: KBStatus = Field(..., description="Current KB status")
    is_ready: bool = Field(..., description="Whether KB is ready for queries")
    has_faqs: bool = Field(..., description="Whether FAQs are loaded")
    has_embeddings: bool = Field(..., description="Whether embeddings exist")
    faq_count: int = Field(0, description="Number of FAQ categories")
    embedding_count: int = Field(0, description="Number of document embeddings")
    message_admin: str = Field(..., description="Message for admin users")
    message_user: str = Field(..., description="Message for regular users")

    @field_validator("status", mode="before")
    @classmethod
    def validate_status(cls, v: Any) -> KBStatus:
        """Ensure status is valid enum."""
        if isinstance(v, KBStatus):
            return v
        if isinstance(v, str):
            return KBStatus(v)
        raise ValueError(f"Invalid status: {v}")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "READY",
                "is_ready": True,
                "has_faqs": True,
                "has_embeddings": True,
                "faq_count": 10,
                "embedding_count": 156,
                "message_admin": "Knowledge base ready. 10 FAQs, 156 embeddings.",
                "message_user": "Assistant is ready to help you!",
            }
        }


# ============================================================================
# Domain Models
# ============================================================================

class FAQItem(BaseModel):
    """Represents a single FAQ item."""

    question: str = Field(..., min_length=1, description="FAQ question")
    answer: str = Field(..., min_length=1, description="FAQ answer")
    patterns: list[str] = Field(
        default_factory=list, description="Regex patterns for matching"
    )
    category: str = Field(..., description="FAQ category")
    confidence: float = Field(1.0, ge=0.0, le=1.0, description="Match confidence")

    @field_validator("patterns")
    @classmethod
    def validate_patterns(cls, v: list[str]) -> list[str]:
        """Ensure patterns list is not empty."""
        if not v:
            raise ValueError("Patterns list cannot be empty")
        return v

    class Config:
        frozen = True  # Immutable after creation


class FAQMatchResult(BaseModel):
    """Result of FAQ pattern matching."""

    matched: bool = Field(..., description="Whether FAQ matched")
    message_type: str = Field(..., description="Type of FAQ (greeting, help, etc.)")
    response: str = Field(..., description="FAQ response text")
    faq_category: str | None = Field(None, description="FAQ category if matched")
    matched_pattern: str | None = Field(None, description="Regex pattern that matched")
    confidence: float = Field(1.0, ge=0.0, le=1.0, description="Match confidence")


class ContextMatchingResponse(BaseModel):
    """Result of RAG context matching."""

    status: str = Field(..., description="MATCH or NO_MATCH")
    predicted_context: str | None = Field(None, description="Predicted category")
    matched_chunk_text: str | None = Field(None, description="Retrieved context text")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Similarity score")
    threshold_used: float = Field(..., description="Threshold for matching")

    @field_validator("confidence")
    @classmethod
    def round_confidence(cls, v: float) -> float:
        """Round confidence to 4 decimal places."""
        return round(v, 4)


# ============================================================================
# Metrics Models
# ============================================================================

class MessageMetrics(BaseModel):
    """Comprehensive message processing metrics."""

    message_id: str = Field(..., description="Unique message identifier")
    firebase_uid: str = Field(..., description="Firebase user ID")
    query: str = Field(..., description="User query text")
    response: str = Field(..., description="Assistant response")
    processing_type: ProcessingType = Field(..., description="Type of processing")
    response_time_ms: float = Field(..., ge=0, description="Response time in milliseconds")
    query_cost: float = Field(0.0, ge=0, description="Cost of this query in USD")
    session_cost: float = Field(0.0, ge=0, description="Cumulative session cost in USD")
    prediction: str | None = Field(None, description="Predicted context or function")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("query_cost", "session_cost")
    @classmethod
    def round_cost(cls, v: float) -> float:
        """Round cost to 4 decimal places."""
        return round(v, 4)

    @field_validator("response_time_ms")
    @classmethod
    def round_response_time(cls, v: float) -> float:
        """Round response time to 2 decimal places."""
        return round(v, 2)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for database insertion."""
        return {
            "message_id": self.message_id,
            "firebase_uid": self.firebase_uid,
            "query": self.query,
            "response": self.response,
            "processing_type": self.processing_type.value,
            "response_time": self.response_time_ms,
            "query_cost": self.query_cost,
            "session_cost": self.session_cost,
            "prediction": self.prediction,
            "created_at": self.created_at,
        }

    class Config:
        json_schema_extra = {
            "example": {
                "message_id": "msg_abc123",
                "firebase_uid": "user_xyz789",
                "query": "What gaming products do you have?",
                "response": "We offer PlayStation 5, Xbox Series X, and Nintendo Switch...",
                "processing_type": "CONTEXT_QUESTION",
                "response_time_ms": 2340.56,
                "query_cost": 0.0004,
                "session_cost": 0.0012,
                "prediction": "gaming",
                "created_at": "2025-12-30T10:30:00Z",
            }
        }


# ============================================================================
# JWT Models
# ============================================================================

class DecodedFirebaseToken(BaseModel):
    """Decoded Firebase ID token with custom claims."""

    uid: str = Field(..., description="Firebase user ID")
    email: str = Field(default="unknown", description="User email")
    exp: int = Field(..., description="Expiration timestamp")
    iat: int | None = Field(None, description="Issued at timestamp")
    iss: str | None = Field(None, description="Issuer")
    aud: str | None = Field(None, description="Audience")

    # Custom claims (set by backend)
    tenant: str = Field(..., description="Tenant identifier")
    role: str = Field(default="user", description="User role (admin/user)")

    @field_validator("exp")
    @classmethod
    def validate_not_expired(cls, v: int) -> int:
        """Validate token hasn't expired (for extra safety)."""
        import time

        if v < time.time():
            raise ValueError("Token has expired")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "uid": "o6sNx62vmrNNel1Up4qfzXJhnyn1",
                "email": "user.supermart@supermart.com.ec",
                "exp": 1735624652,
                "iat": 1735621052,
                "iss": "https://securetoken.google.com/omnibotamri",
                "aud": "omnibotamri",
                "tenant": "supermart",
                "role": "user",
            }
        }


# ============================================================================
# GraphQL Types (Strawberry Compatible)
# ============================================================================

class QueryChunkGQL(BaseModel):
    """Intermediate streaming chunk during query processing."""

    content: str = Field(..., description="Chunk content")
    type: str = Field(..., description="Chunk type (status update, progress, etc.)")

    class Config:
        json_schema_extra = {
            "example": {
                "content": "Searching knowledge base...",
                "type": "status",
            }
        }


class FinalQueryChunkGQL(BaseModel):
    """Final response chunk with complete answer and metrics."""

    content: str = Field(..., description="Final response text")
    type: str = Field(default="final", description="Always 'final'")
    sessionCost: float | None = Field(None, description="Session cost in USD")
    totalCost: float | None = Field(None, description="Total cost in USD")
    context: dict[str, Any] | None = Field(
        None, description="Additional context (category, matched_chunk, etc.)"
    )

    @field_validator("sessionCost", "totalCost")
    @classmethod
    def round_costs(cls, v: float | None) -> float | None:
        """Round costs to 4 decimal places."""
        return round(v, 4) if v is not None else None


# ============================================================================
# Benefits of Pydantic
# ============================================================================

"""
WHY PYDANTIC?

1. **Runtime Validation:**
   - Catches type errors before they cause bugs
   - Validates data from external sources (APIs, databases, JSON)
   - Custom validators for business logic

2. **Auto Serialization:**
   - .dict() / .model_dump() for dicts
   - .json() / .model_dump_json() for JSON
   - .parse_obj() / .model_validate() for parsing

3. **IDE Support:**
   - Full autocomplete in VS Code/PyCharm
   - Type hints improve developer experience
   - Refactoring is safer

4. **Self-Documenting:**
   - Field descriptions become API docs
   - JSON schema generation
   - OpenAPI/Swagger integration

5. **Immutability:**
   - frozen=True prevents accidental mutation
   - Thread-safe data structures

EXAMPLE:

    # Without Pydantic (dangerous)
    def process_message(data: dict) -> dict:
        user_id = data["user_id"]  # KeyError if missing!
        cost = data["cost"]  # Could be string, not float!
        return {"status": "ok"}

    # With Pydantic (safe)
    def process_message(data: MessageMetrics) -> HealthCheckResponse:
        user_id = data.firebase_uid  # Guaranteed to exist
        cost = data.query_cost  # Guaranteed to be float
        return HealthCheckResponse(
            status="healthy",
            timestamp=time.time(),
            service="OmniBot"
        )  # Validated at creation
"""


# ============================================================================
# Usage Example
# ============================================================================

def example_usage():
    """Demonstrate Pydantic validation."""

    # Valid data
    metrics = MessageMetrics(
        message_id="msg_123",
        firebase_uid="user_456",
        query="Hello",
        response="Hi there!",
        processing_type=ProcessingType.FAQ,
        response_time_ms=123.45,
        query_cost=0.0,
        session_cost=0.0,
    )

    print(f"✅ Valid: {metrics.message_id}")
    print(f"   Cost rounded: ${metrics.query_cost:.4f}")
    print(f"   Time rounded: {metrics.response_time_ms:.2f}ms")

    # Invalid data (will raise ValidationError)
    try:
        invalid = MessageMetrics(
            message_id="",  # ❌ Required, can't be empty
            firebase_uid="user",
            query="test",
            response="test",
            processing_type="INVALID_TYPE",  # ❌ Not in enum
            response_time_ms=-100,  # ❌ Must be >= 0
            query_cost="not a number",  # ❌ Must be float
            session_cost=0.0,
        )
    except Exception as e:
        print(f"❌ Validation error: {e}")
