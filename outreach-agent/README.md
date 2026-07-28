# Outreach agent state

`sync-outreach.mjs` is the canonical ingestion and state-transition utility for
the July 2026 outreach loop.

## Sync sources into queues

```powershell
node .\outreach-agent\sync-outreach.mjs sync
```

It reads:

- `Lead_Gen_Outreach_July2026.md`
- every Markdown file under `Linked In -Outreach -DM & IDs`

It writes:

- `Queue_Email.json`
- `Queue_LinkedIn.json`
- `telemetry.json`
- append-only `outreach_events.jsonl`

The candidate's own Gmail address is always excluded from `Queue_Email`.
LinkedIn profiles are deduplicated by normalized profile URL.

## Record an authoritative state change

```powershell
node .\outreach-agent\sync-outreach.mjs transition linkedin:<profile-id> SENT
node .\outreach-agent\sync-outreach.mjs transition linkedin:<profile-id> REPLIED
node .\outreach-agent\sync-outreach.mjs transition linkedin:<profile-id> FOLLOW_UP_SENT
node .\outreach-agent\sync-outreach.mjs transition linkedin:<profile-id> ERROR --error="Reason"
```

Only use `SENT`, `REPLIED`, or `FOLLOW_UP_SENT` after the LinkedIn UI or mail
provider gives authoritative confirmation. The transition immediately updates
telemetry and appends an audit event.

## Safety boundary

The queue prepares drafts and follow-up eligibility. Sending a LinkedIn message,
connection request, InMail, or email is a representational external action and
requires action-time user confirmation.
