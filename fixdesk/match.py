"""Match an extraction record to the past-fix knowledge base.

Combines three signals into one confidence score:

- semantic similarity (SIE ``encode`` embeddings, or the local TF-IDF
  implementation of the same primitive) between the report and each fix,
- exact error-code agreement,
- symptom-tag overlap and machine agreement.

Below ``ABSTAIN_THRESHOLD`` the agent must say it does not know and ask —
it never guesses a fix.
"""

from .catalog import PAST_FIXES
from .sie_client import cosine

ABSTAIN_THRESHOLD = 0.38


def _fix_text(fix):
    return f"{fix['title']}. {fix['text']} Symptoms: {' '.join(fix['symptoms'])}."


def match(extraction, raw_text, backend):
    query = raw_text + " Symptoms: " + " ".join(extraction["symptoms"])
    fix_texts = [_fix_text(f) for f in PAST_FIXES]
    q_vec = backend.encode([query])[0]
    doc_vecs = backend.encode(fix_texts)
    ranked = []
    for fix, vec in zip(PAST_FIXES, doc_vecs):
        semantic = max(0.0, cosine(q_vec, vec))
        code_hit = 1.0 if set(extraction["error_codes"]) & set(fix["error_codes"]) else 0.0
        fix_sym = set(fix["symptoms"])
        ext_sym = set(extraction["symptoms"])
        symptom_overlap = len(fix_sym & ext_sym) / len(fix_sym) if fix_sym else 0.0
        machine_hit = 1.0 if extraction["machine_id"] == fix["machine_id"] else 0.0
        confidence = (
            0.40 * semantic
            + 0.25 * code_hit
            + 0.25 * symptom_overlap
            + 0.10 * machine_hit
        )
        if code_hit:
            confidence = max(confidence, 0.72 + 0.2 * semantic)
        ranked.append({
            "fix_id": fix["id"],
            "machine_id": fix["machine_id"],
            "confidence": round(min(confidence, 0.99), 3),
            "signals": {
                "semantic": round(semantic, 3),
                "error_code_match": bool(code_hit),
                "symptom_overlap": round(symptom_overlap, 3),
                "machine_match": bool(machine_hit),
            },
        })
    ranked.sort(key=lambda r: r["confidence"], reverse=True)
    best = ranked[0]
    return {
        "best": best if best["confidence"] >= ABSTAIN_THRESHOLD else None,
        "best_score": best["confidence"],
        "abstained": best["confidence"] < ABSTAIN_THRESHOLD,
        "candidates": ranked[:3],
    }
