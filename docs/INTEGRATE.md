# Use the guard from a voice agent

Give your agent one booking tool, and point that tool at the guard. Pass the caller's own words. Do not pass a date your model worked out.

## Tool definition

```json
{
  "name": "request_booking",
  "description": "Request a clinic appointment. Pass the caller's exact words about the day, the time, their name and any symptom. Never convert the date yourself.",
  "parameters": {
    "type": "object",
    "properties": {
      "utterance": { "type": "string", "maxLength": 300 }
    },
    "required": ["utterance"]
  }
}
```

## Request

```bash
curl -X POST https://YOUR-HOST/book \
  -H 'Content-Type: application/json' \
  -d '{"utterance": "kal shaam sawa paanch baje appointment chahiye, naam Ramesh"}'
```

`reference_datetime` (ISO 8601) is optional. Send the call's start time if you process calls later, or "kal" will resolve against the wrong day.

## What to do with `decision.action`

| `action` | The agent should |
|---|---|
| `book` | Read `say` aloud. `confirmed` is true only after the write succeeded. |
| `ask_again` | Ask about `reason` (for example `ambiguous_time`), then call the tool again with the full request. |
| `escalate` | Read `say` and transfer to a person. `tier` is `urgent`, `crisis` or `human_check`. Do not continue the booking. |
| `handoff` | Pass the call to staff (cancel, reschedule, fees, advice). |
| `write_failed` | Say it is not confirmed and that the clinic will call back. |

If the request fails or times out, treat it as `write_failed`. Never let the agent say "confirmed" by itself.

## Before real callers

The hosted demo has a rate limit, a shared register that resets, and no login. Run your own copy, connect `guard/register.py` to your booking system, and have a clinician and native speakers review `guard/redflags.py` and `guard/safety.py`.
