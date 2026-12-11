"""Inbound webhook endpoint.

The upstream POSTs events to `/webhook`. We hand each one to the Relay. Note the upstream
sometimes sends malformed bodies that won't match `WebhookEvent` — decide what the right
behaviour is (reject? dead-letter? something else?) rather than letting it 500.
"""
from __future__ import annotations

from fastapi import FastAPI, Request

from app.models import WebhookEvent
from app.relay import Relay

app = FastAPI(title="Webhook Relay")
relay = Relay()


@app.get("/healthz")
async def healthz() -> dict:
    return {"ok": True}


@app.post("/webhook")
async def webhook(request: Request):
    # Deliberately permissive: parse the raw body yourself so you can decide how to treat
    # malformed payloads. (A stricter `event: WebhookEvent` signature would auto-422 them —
    # is that what you want here?)
    body = await request.json()
    event = WebhookEvent(**body)
    await relay.handle(event)
    return {"accepted": True}


@app.get("/stats")
async def stats() -> dict:
    return relay.stats()
