# ShopFloor FixDesk

**Workflow:** A machine-breakdown report arrives from the shop floor (voice note, photo, or text, in the sender's own language) -> Superlinked SIE transcribes/extracts the problem -> the agent matches it against a catalog of past fixes with a confidence score (abstaining when unsure) -> a rule engine decides the next step (spare-part stock, warranty, authority) -> a guarded reply goes back in the sender's language, with human approval required for any money commitment.
**Input:** Voice notes, photos, and free-text breakdown reports in multiple languages (synthetic demo data).
**Action:** Structured extraction, fuzzy matching to past fixes, rule-based decision with explanation, guarded outbound message, human approval gate for spending.
**Proof:** Demo runs 5 checklist cases end-to-end; structured JSON output and an approval log for every case.

Superlinked has permission to republish this project as an example.

## Status

Prototype in build for Infer-a-Thon (Geek Room x Superlinked), Track 1 — Agentic Businesses in India. Built by a solo developer who works as a machine maintenance technician — this is the problem he handles every day.

## License

MIT
