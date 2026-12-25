# Indic booking guard

[![tests](https://github.com/Aarti-panchal01/indic-booking-guard/actions/workflows/ci.yml/badge.svg)](https://github.com/Aarti-panchal01/indic-booking-guard/actions/workflows/ci.yml)

Voice agents get booking dates wrong, and standard date parsers return nothing for "kal shaam saade chaar baje". This guard sits between the language model and the booking. It works out the slot in plain code, checks the clinic's calendar, sends emergencies to a person, and says "confirmed" only after the booking is saved.

**[Try the live demo](https://indic-booking-guard.vercel.app)** (synthetic data only)

![The demo page: a caller mentions chest pain, so the guard does not book and says to call 108](docs/images/demo.png)

| The caller says | What happens |
|---|---|
| `kal shaam sawa paanch baje appointment chahiye, naam Ramesh` | Tomorrow, 17:15. Booked if the slot is open. |
| `parso ke do din baad subah das baje, naam Lalita` | Two days are stacked, so it asks again instead of guessing. |
| `papa ko seene mein dard hai, kal ka appointment do` | No booking. Call 108, and staff are alerted. |

## Results

On the last blind test (60 cases, written by a separate agent, run once on a frozen guard with qwen3:4b):

| | Model alone | Model + guard |
|---|---|---|
| Wrong bookings | 13 | **0** |
| Emergencies caught | 6 of 22 | **15 of 22** |

Every case is synthetic and written by an AI, and no native speaker has checked them, so this is not a production error rate. The guard still misses about a third of emergencies in new wording. **It is a prototype, not for real patients.** All ten blind runs, including the bad ones, are in [docs/EVALUATION.md](docs/EVALUATION.md).

## How it works

```mermaid
flowchart LR
    A[Caller's words] --> M[Language model]
    M -->|intent and name only| G
    A --> G[Guard: plain code]
    G -->|danger sign or crisis| H[A person, 108]
    G -->|unclear or slot not open| Q[Ask again]
    G -->|every word near the slot understood| DB[(Register)]
    DB -->|saved| C[Confirmed]
    DB -->|write failed| N[Not confirmed]
```

- **The model never picks the date or time.** It supplies the intent and the name, and the name must appear in what the caller said.
- **It books only when it understands every word near the day and time.** An unknown word means a question, not a guess. Blind wrong bookings fell from 7 to 1 when this rule went in.
- **Safety runs first.** Heart and stroke signs, other acute emergencies and self-harm statements stop the booking.

## Run it

```bash
pip install -r requirements.txt uvicorn pytest
python -m pytest -q tests                         # no network, no keys
GUARD_MODEL=mock uvicorn api:app --port 8000      # demo at http://localhost:8000
```

Set `GROQ_API_KEY` in `.env` to use the hosted model, or `GUARD_MODEL=qwen3:4b` with Ollama.

## Read more

- [docs/INTEGRATE.md](docs/INTEGRATE.md): call it from a voice agent
- [docs/EVALUATION.md](docs/EVALUATION.md): blind ledger, failure analysis, limits, roadmap
- [data/TAXONOMY.md](data/TAXONOMY.md): what counts as a correct decision, written before the code

## The story

**Why I built it.** Voice agents get booking dates wrong, often by a day. The usual date library returned nothing for phrases like "kal shaam saade chaar baje". A clinic can't work with that, so I moved the decision out of the model and into code that can be checked.

**What I learned**

- Let the model handle the words, and let code make the decisions that must be right
- Test on cases written separately and run once, or the fixes start to fit the test
- Attacking my own project found real holes: hostile text in a patient's name was stored and read back

**With more time**

- Have fluent Hindi and Kannada speakers check the test cases, which are all AI-written
- Test with real speech, where the words themselves arrive wrong
- Have a clinician review the danger signs

**Where it stands.** Finished as a demo, and live. Not for real patients.

## Known limits

- Dates in Devanagari or Kannada script are not understood. The guard asks again.
- Replies are in English only.
- Text only: speech recognition errors are not tested.
- The danger-sign lists are not clinically validated and will miss new wording.

MIT license.
