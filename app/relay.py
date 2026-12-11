"""The core relay.

This is where the interesting work lives. Right now it does the naive thing:
forward every event straight to downstream, once, with no idempotency, no retries,
and no dead-letter handling. That is deliberately not good enough.

Your job is to make `handle()` reliable per the README. The method signatures here are
only a starting point — restructure freely (add a queue, workers, storage, whatever you
think is right). The simulators in `sim/` don't care how you do it, only that events end
up delivered-at-most-once and that failures are handled.
"""
from __future__ import annotations

import httpx

from app.models import WebhookEvent

DOWNSTREAM_URL = "http://127.0.0.1:9000/consume"


class Relay:
    def __init__(self, downstream_url: str = DOWNSTREAM_URL) -> None:
        self.downstream_url = downstream_url
        # TODO: you'll likely want state here — seen event ids, a queue, a DLQ, metrics…

    async def handle(self, event: WebhookEvent) -> None:
        """Called for every inbound webhook. Make this reliable.

        Naive implementation below — forwards once, no dedupe, no retry, no DLQ.
        """
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(self.downstream_url, json=event.model_dump())

    # TODO: idempotency — has this event_id already been delivered?
    # TODO: retry/backoff — downstream returns 5xx or times out.
    # TODO: dead-letter — give up after N attempts (or malformed) without losing the event.
    # TODO: backpressure — a burst shouldn't overwhelm downstream or drop events.

    def stats(self) -> dict:
        """Observability hook — wire this to whatever you track so /stats is useful."""
        return {"note": "not implemented — make me answer 'what happened to event X?'"}
