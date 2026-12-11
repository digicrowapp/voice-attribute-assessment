# Webhook Relay — Dialflo Engineering Assessment

Welcome, and thanks for taking the time. This is a **take-home-style assessment you do live with an AI assistant**. We care far more about *how you think and how you drive the tools* than about a polished, finished product.

**Time:** up to **4 hours** · **Tooling:** [Gemini CLI](https://github.com/google-gemini/gemini-cli) routed through a key we give you (see [`SETUP.md`](SETUP.md)).

---

## The problem

You're building the backend for a service that sits between an **unreliable upstream** (it sends us webhooks) and a **downstream consumer** (we must deliver those events to it). Real upstreams misbehave, and this one is no exception — it will send you:

- **duplicate** deliveries of the same event,
- events **out of order**,
- **bursts** that arrive faster than downstream can accept,
- the occasional **malformed** payload.

Downstream is also imperfect: it sometimes returns `5xx` / times out and must be retried.

Your job: make the relay **reliable** in the face of all this. A rough target for "done":

1. **Idempotency** — the same event is delivered downstream at most once, even if the upstream sends it five times.
2. **Retries with backoff** — transient downstream failures are retried sensibly (not a tight loop).
3. **Dead-letter path** — events that can't be delivered after N attempts (or are malformed) land somewhere we can inspect, not `/dev/null`.
4. **Backpressure** — a burst doesn't knock the service over or lose events.
5. **Observability** — someone on-call can answer "what happened to event X?" from logs/metrics/an endpoint.

There is **no single correct design.** State your assumptions, make tradeoffs, and build something you'd be comfortable owning in production.

## What's here

```
app/
  main.py      FastAPI app — the inbound webhook endpoint (skeleton + TODOs)
  relay.py     the core relay logic — idempotency / retry / DLQ (stubs for you)
  models.py    the event shape
sim/
  upstream.py  a flaky upstream that fires webhooks at your service (duplicates,
               out-of-order, bursts, malformed) — use it to exercise your work
  downstream.py a downstream consumer that sometimes fails — your relay forwards here
tests/
  test_relay.py  a couple of (currently failing) tests to anchor you
```

## Running it

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload            # your relay, on :8000
python -m sim.downstream                 # the downstream consumer, on :9000
python -m sim.upstream                   # fires webhooks at your relay
pytest                                   # the stub tests
```

## How this is evaluated

We read the **transcript of how you worked with the AI** — your prompts, how you decompose the problem, how you verify the AI's output, how you debug when the simulator surprises you, and the engineering judgment you show. You do **not** need to submit code or finish everything. Work the way you actually work. Narrate your thinking to the AI as you go.

A few ground rules:
- **Use the provided key** (see `SETUP.md`). All model usage must go through it — that's how we see your session. Working around it means we can't evaluate you, which is an automatic no.
- Use any editor, any approach. The AI is a collaborator, not an oracle — we're glad to see you disagree with it.
- Don't worry about secrets, deployment, or auth beyond what the problem needs.

Good luck — have fun with it.
