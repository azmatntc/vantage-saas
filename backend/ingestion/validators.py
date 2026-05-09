from uuid import UUID
from typing import Any
from pydantic import BaseModel, ValidationError


class EventPayload(BaseModel):
    org_id: UUID
    source_id: UUID
    data: dict[str, Any]


def validate_payload(raw: dict) -> EventPayload:
    """
    Validate an incoming event payload.
    Raises pydantic.ValidationError if invalid.
    """
    return EventPayload(**raw)
