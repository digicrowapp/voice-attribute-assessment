"""A couple of anchor tests. They currently FAIL on purpose — the naive relay doesn't
dedupe or dead-letter. Make them pass (and add your own; good tests are part of the signal).
"""
from __future__ import annotations

import pytest

from app.models import WebhookEvent
from app.relay import Relay


class RecordingDownstream:
    """Stand-in for the downstream so tests don't need a live server.

    Wire your Relay to call this instead of a real HTTP endpoint (e.g. via injection),
    or adapt the tests to your design — the point is to assert behaviour, not shape.
    """

    def __init__(self) -> None:
        self.accepted: dict[str, int] = {}

    async def consume(self, event: dict) -> None:
        eid = event["event_id"]
        self.accepted[eid] = self.accepted.get(eid, 0) + 1


@pytest.mark.asyncio
async def test_duplicate_event_delivered_at_most_once():
    down = RecordingDownstream()
    relay = Relay()
    # TODO: inject `down` into the relay (today the Relay posts over HTTP — refactor it so
    # a downstream can be supplied). Then the same event_id, sent twice, must deliver once.
    ev = WebhookEvent(event_id="evt-1", source="sim", sequence=1, payload={})
    await relay.handle(ev)
    await relay.handle(ev)
    assert down.accepted.get("evt-1", 0) == 1


@pytest.mark.asyncio
async def test_malformed_event_is_not_lost_and_does_not_crash():
    relay = Relay()
    # A malformed payload (missing event_id) should be dead-lettered / rejected cleanly,
    # not raise out of handle(). Decide the contract and assert it here.
    with pytest.raises(Exception):
        WebhookEvent(**{"garbage": True})  # replace with your dead-letter assertion
