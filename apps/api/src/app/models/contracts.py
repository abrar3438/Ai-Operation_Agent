from __future__ import annotations

import uuid
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class RunStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ToolCallStatus(str, Enum):
    OK = "ok"
    ERROR = "error"
    SKIPPED = "skipped"
    WAITING_APPROVAL = "waiting_approval"


class ErrorCategory(str, Enum):
    VALIDATION_ERROR = "validation_error"  # Permanent: user input was bad
    NOT_FOUND = "not_found"  # Permanent: record does not exist
    TIMEOUT = "timeout"  # Transient: request hung
    PROVIDER_ERROR = "provider_error"  # Could be transient (5xx) or permanent (4xx)
    AUTHORIZATION_ERROR = "authorization_error"  # Permanent: keys/credentials bad
    INTERNAL_ERROR = "internal_error"  # Unexpected exception
    MAX_RETRIES_EXCEEDED = "max_retries_exceeded"  # Transient exhaustion
    INVALID_RESPONSE = "invalid_response"  # Permanent agent/model semantic mismatch
    RATE_LIMIT_ERROR = "rate_limit_error"  # Transient: slow down


class AgentRequest(BaseModel):
    request_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    user_request: str = Field(min_length=1, max_length=8000)
    thread_id: uuid.UUID | None = None


class ToolCallRequest(BaseModel):
    tool_name: str = Field(
        pattern=r"^(get_customer|get_order|search_database|search_documents|calculate|create_ticket|send_report)$"
    )
    arguments: dict[str, Any]
    idempotency_key: str = Field(min_length=8, max_length=128)


class ToolResult(BaseModel):
    tool_name: str
    status: ToolCallStatus
    result: dict[str, Any] | None = None
    error: str | None = None
    error_category: ErrorCategory | None = None
    duration_ms: int = 0
    retry_count: int = 0
