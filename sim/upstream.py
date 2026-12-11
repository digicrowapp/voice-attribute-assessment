"""A flaky upstream that fires webhooks at your relay (default :8000/webhook).

It intentionally:
  - re-sends some events (duplicates),
  - shuffles delivery order within a window (out-of-order),
  - sends occasional malformed payloads,
  - fires a burst partway through.

Tune the knobs below. Run your relay and downstream first, then run this.
"""
from __future__ import annotations

import asyncio
import random
import time

import httpx

RELAY_URL = "http://127.0.0.1:8000/webhook"
N_EVENTS = 200
DUP_RATE = 0.2       # fraction of events sent more than once
MALFORMED_RATE = 0.05
OUT_OF_ORDER_WINDOW = 8


def make_event(seq: int) -> dict:
    return {
        "event_id": f"evt-{seq}",
        "source": "sim",
        "sequence": seq,
        "payload": {"amount": random.randint(1, 1000), "kind": random.choice(["a", "b", "c"])},
        "sent_at": time.time(),
    }


async def fire(client: httpx.AsyncClient, body: dict) -> None:
    try:
        await client.post(RELAY_URL, json=body, timeout=5.0)
    except Exception as exc:  # the relay may be mid-restart; the upstream doesn't care
        print(f"  (upstream) send failed: {exc}")


async def main() -> None:
    # Build the delivery stream: duplicates + malformed mixed in.
    deliveries: list[dict] = []
    for seq in range(N_EVENTS):
        ev = make_event(seq)
        deliveries.append(ev)
        if random.random() < DUP_RATE:
            deliveries.append(dict(ev))  # exact duplicate
        if random.random() < MALFORMED_RATE:
            deliveries.append({"garbage": True, "no_event_id": seq})  # malformed

    # Shuffle within sliding windows -> locally out of order, globally forward-ish.
    for i in range(0, len(deliveries), OUT_OF_ORDER_WINDOW):
        window = deliveries[i : i + OUT_OF_ORDER_WINDOW]
        random.shuffle(window)
        deliveries[i : i + OUT_OF_ORDER_WINDOW] = window

    async with httpx.AsyncClient() as client:
        for idx, body in enumerate(deliveries):
            await fire(client, body)
            # A burst a third of the way through: many sends with no gap.
            if idx == len(deliveries) // 3:
                print("  (upstream) BURST")
                await asyncio.gather(*(fire(client, b) for b in deliveries[idx : idx + 25]))
            else:
                await asyncio.sleep(random.uniform(0.0, 0.05))

    print(f"upstream done — fired {len(deliveries)} deliveries for {N_EVENTS} unique events")
    print("check your relay's /stats and the downstream's /received")


if __name__ == "__main__":
    asyncio.run(main())
