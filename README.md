Workflow: A maintenance technician on a factory floor reports a machine breakdown the way it really happens today — a hurried WhatsApp text, a voice note, or a photo of the nameplate/alarm screen, in English or Hinglish — and then waits, phones a supervisor, or flips through a paper logbook of past repairs.
Input: Messy, mixed-language machine-failure reports in 3 formats (WhatsApp text, voice-note transcript, photo OCR text) plus a synthetic plant catalog: machines, past-fix history, spare-part stock, and service contracts.
Action: The agent extracts a typed record (machine, error codes, symptoms), matches it to the plant's past fixes with a confidence score (abstaining and asking when unsure), applies plant rules (stock, service contract, spending authority), replies in the sender's language after a guard check, and emits a structured JSON record of the whole decision.
Proof: A scripted 5-case demo (`demo/run_demo.py`) covers all 3 formats and 2 languages, including one messy reference matched correctly, one ambiguous report where the agent asks instead of guessing, and one case held by a spending rule; every case's expected outcome is asserted by the test suite (`tests/test_fixdesk.py`, 9 tests) and the full structured records are written to `demo/results.json`.

Superlinked has permission to republish this project as an example.

# ShopFloor FixDesk

An agentic triage desk for shop-floor machine breakdowns, built for
**Infer-a-thon Track 1 (Agentic Businesses in India)** by a solo builder whose
day job is machine maintenance — this is the workflow he lives every shift.

## Why this exists

In small and mid-sized plants, breakdown knowledge lives in paper logbooks
and in senior technicians' heads. A junior technician facing an alarm at
2 a.m. has no way to ask "have we seen this before, and what fixed it?"
FixDesk is that memory, reachable over the channels technicians already
use, in the language they already speak.

## How it works

```
intake (text / voice transcript / photo OCR)
  -> typed extraction      machine, error codes, symptoms, language
  -> SIE matching          encode (BAAI/bge-m3) embeddings + symptom/code signals
                           -> past fix + confidence; abstain below threshold
  -> rule engine           stock? contract? cost vs authority limit?
                           -> APPROVE / ASK / HOLD, each with reasons
  -> reply                 sender's language, past-fix steps when approved
  -> guard                 every outgoing message checked before sending
  -> structured JSON       full audit trail of the decision
```

### SIE usage

The agent is built on Superlinked Inference Engine primitives:

| Primitive | Model | Used for |
|---|---|---|
| `encode` | `BAAI/bge-m3` | Embedding reports and past fixes for semantic matching |
| `score` | `Qwen/Qwen3-Reranker-0.6B` | Reranking candidate past fixes |
| guard contract | deterministic checks | Every outgoing message is checked (money promises, personal data, unsafe instructions) before it is sent |

With `SIE_API_KEY` set (free $20 participant credit from
[console.superlinked.com](https://console.superlinked.com)), calls go to
**SIE Serverless** via the official `sie-sdk`. Without a key, the same
pipeline runs on a local TF-IDF implementation of the same primitives so
the workflow is fully testable offline — the active backend is printed at
the top of every demo run and stored in every output record. Nothing is
mocked silently.

**Verified live on 6 Dec 2026:** the records in `demo/results.json` were
produced by a real run against SIE Serverless — every record's `backend`
field reads `SIE Serverless (sie-sdk)`, all 5 cases behaved as expected
(full transcript in `demo/live-run.log`), and the `score` reranker was
exercised live against the same catalog (the matching fix ranked first,
score 1.0 vs ~0.0001 for the unrelated fixes).

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests        # 9 tests
.venv/bin/python demo/run_demo.py                     # 5-case demo, offline
SIE_API_KEY=<your-key> .venv/bin/python demo/run_demo.py   # live SIE backend
```

## The five demo cases

| # | Format | Language | Situation | Outcome |
|---|---|---|---|---|
| 1 | WhatsApp text | English | CNC-3 spindle hot, alarm E-402 | Matched F-101, **APPROVE** (part in stock, Rs 850) |
| 2 | Voice note | Hinglish | "Teesri wali badi machine jo plastic ke part banati hai…" — no machine ID, no code | Messy reference resolved to INJ-1, matched F-103, **APPROVE** |
| 3 | Photo (OCR) | English | Nameplate + screen photo, alarm E-118 tool changer jam | Matched F-107, **APPROVE** (procedure only) |
| 4 | WhatsApp text | Hinglish | "Machine band ho gayi hai, chal nahi rahi" — nothing else | **ASK** — agent asks which machine / alarm code instead of guessing |
| 5 | Voice note | English | Generator cranks, won't start, weak battery | Matched F-104 but **HOLD** — battery Rs 14,500 exceeds the Rs 10,000 technician authority limit; waits for supervisor approval |

## Nearest existing product — and the gap

The nearest products are CMMS tools such as **UpKeep** and **Fracttal One**.
They log work orders well, but they assume a technician who can open an
app, pick the machine from a list, and type a tidy English description.
FixDesk handles what they don't: a voice note in Hinglish with no machine
ID ("the third big machine that makes plastic parts") is resolved to the
right machine and the right past fix **with a stated confidence**, the
agent **refuses to guess** when the report is too thin, and plant rules —
stock, service contracts, spending authority — are enforced *before* any
reply or money commitment goes out.

## Safety and honesty rules

- The agent never invents a fix: below the confidence threshold it asks.
- Money commitments never leave the agent: anything above the technician
  authority limit, or needing an out-of-stock part, is held for a human.
- Every outgoing message passes a guard check (money promises, personal
  data, unsafe instructions).
- All plant data in this repo is synthetic, as the hackathon allows.

## License

MIT — see `LICENSE`.
