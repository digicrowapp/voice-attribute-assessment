"""The event shape flowing through the relay.

The upstream sends us an `event_id` (stable per logical event, but it may send the
same one multiple times), a `sequence` number (monotonic per source, but deliveries
can arrive out of order), and an arbitrary JSON `payload`.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class WebhookEvent(BaseModel):
    event_id: str = Field(..., description="Stable id for the logical event. May be re-delivered.")
    source: str = Field(..., description="Which upstream source this came from.")
    sequence: int = Field(..., description="Monotonic per source; deliveries may arrive out of order.")
    payload: dict[str, Any] = Field(default_factory=dict)
    # The upstream also sends a timestamp; it is NOT guaranteed to be trustworthy.
    sent_at: float | None = None
