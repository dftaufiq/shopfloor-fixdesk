"""Typed extraction: messy shop-floor report -> structured record.

Extracts machine (explicit ID, name, or messy descriptive reference),
error codes, and canonical symptom tags from English and Hinglish text.
Voice notes arrive here as transcripts and nameplate photos as OCR text —
the intake layer (``agent.normalise_input``) labels the original format.
"""

import re

from .catalog import MACHINES

_ERROR_RE = re.compile(r"\b([A-Z]{1,2}-\d{2,4})\b")

# Canonical symptom tag -> phrases in English / Hinglish / Hindi (romanised).
SYMPTOM_LEXICON = {
    "overheating": ["overheat", "getting very hot", "too hot", "spindle hot", "machine hot",
                    "garam ho", "garam", "temperature high", "thermal", "hot ho raha"],
    "spindle": ["spindle"],
    "alarm": ["alarm", "error code", "alarm aa raha", "alarm aata"],
    "servo": ["servo"],
    "axis_stall": ["axis stops", "axis stuck", "traverse"],
    "leakage": ["leak", "leakage", "drool", "behta", "tapak", "bahar aa raha", "gir raha"],
    "pressure_drop": ["pressure does not build", "pressure not build", "pressure nahi ban",
                      "pressure drop", "pressure low", "pressure kam", "pressure nahi aa"],
    "nozzle": ["nozzle"],
    "start_failure": ["fails to start", "failed to start", "does not start", "not starting",
                      "start nahi", "nahi ho raha start", "cranks but", "doesn't fire",
                      "does not fire", "band ho gayi", "start nahi ho"],
    "battery_weak": ["battery weak", "battery looks weak", "battery low", "battery down",
                     "battery kamzor"],
    "cranking": ["crank", "cranking"],
    "air_leak": ["hissing", "air leak"],
    "jam": ["jam", "stuck", "fas gaya", "atak gaya"],
    "tool_changer": ["tool changer", "tool change", "tool stuck", "changer"],
    "stopped": ["band ho gayi", "chal nahi rahi", "not running", "stopped", "band hai"],
}

HINGLISH_MARKERS = [
    "hai", "nahi", "wali", "bhaiya", "raha", "rahi", "gayi", "gaya", "usme", "banati",
    "teesri", "badi", "se", "ka", "ki", "ho", "band", "chal", "machine band",
]


def detect_language(text):
    low = " " + text.lower() + " "
    hits = sum(1 for m in HINGLISH_MARKERS if f" {m} " in low or low.strip().startswith(m))
    return "hi-Latn (Hinglish)" if hits >= 2 else "en"


def _machine_candidates(text):
    """Score every machine by explicit ID, model, name, and alias mentions."""
    low = text.lower()
    scored = []
    for m in MACHINES:
        score = 0.0
        evidence = []
        if m["id"].lower() in low:
            score += 5.0
            evidence.append(f"explicit id {m['id']}")
        if m["model"].lower() in low:
            score += 4.0
            evidence.append(f"model {m['model']}")
        for word in m["name"].lower().split():
            if len(word) > 3 and word in low:
                score += 1.0
                evidence.append(f"name word '{word}'")
        for alias in m["aliases"]:
            if alias in low:
                score += 2.5
                evidence.append(f"reference '{alias}'")
        if score:
            scored.append((score, m["id"], evidence))
    scored.sort(reverse=True)
    return scored


def extract(text):
    """Return the typed extraction record for one report."""
    low = text.lower()
    error_codes = _ERROR_RE.findall(text.upper())
    symptoms = sorted(
        tag for tag, phrases in SYMPTOM_LEXICON.items()
        if any(p in low for p in phrases)
    )
    candidates = _machine_candidates(text)
    machine_id, machine_conf, machine_evidence = None, 0.0, []
    if candidates:
        top_score, top_id, top_ev = candidates[0]
        second = candidates[1][0] if len(candidates) > 1 else 0.0
        # Confidence grows with the margin over the runner-up.
        machine_conf = round(min(0.99, 0.45 + 0.09 * (top_score - second) + 0.03 * top_score), 2)
        if top_score >= 2.5:
            machine_id, machine_evidence = top_id, top_ev
    return {
        "machine_id": machine_id,
        "machine_confidence": machine_conf if machine_id else 0.0,
        "machine_evidence": machine_evidence,
        "error_codes": error_codes,
        "symptoms": symptoms,
        "language": detect_language(text),
    }
