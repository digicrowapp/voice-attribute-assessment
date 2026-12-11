"""A downstream consumer that is deliberately flaky.

Run it on :9000. Your relay forwards events here. It will:
  - occasionally return 503 or time out (you must retry),
  - record every event it *successfully* accepts so you can check for duplicates.

Inspect what it received at GET /received.
"""
from __future__ import annotations

import asyncio
import random

from fastapi import FastAPI, Request, Response

app = FastAPI(title="Downstream")

# event_id -> number of times we accepted it. A correct relay keeps every count at 1.
received: dict[str, int] = {}
FAIL_RATE = 0.25  # fraction of requests that fail transiently


@app.post("/consume")
async def consume(request: Request):
    body = await request.json()
    roll = random.random()
    if roll < FAIL_RATE / 2:
        return Response(status_code=503)  # transient failure
    if roll < FAIL_RATE:
        await asyncio.sleep(10)  # timeout-inducing hang
        return Response(status_code=504)
    eid = str(body.get("event_id"))
    received[eid] = received.get(eid, 0) + 1
    return {"ok": True}


@app.get("/received")
async def get_received() -> dict:
    dupes = {k: v for k, v in received.items() if v > 1}
    return {"unique": len(received), "total_deliveries": sum(received.values()), "duplicates": dupes}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=9000)
