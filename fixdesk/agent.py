"""ShopFloor FixDesk agent pipeline.

intake (text / voice transcript / photo OCR) -> typed extraction ->
SIE-backed matching with confidence -> rule-engine decision ->
reply in the sender's language -> guard check -> structured JSON record.
"""

from .catalog import FIX_BY_ID, MACHINE_BY_ID
from .extract import extract
from .guard import SAFE_FALLBACK, guard_check
from .match import match
from .rules import decide
from .sie_client import get_backend

_FORMAT_LABEL = {
    "text": "WhatsApp text message",
    "voice": "voice note (transcript)",
    "photo": "photo of nameplate / alarm screen (OCR text)",
}


def normalise_input(case):
    """Return (text_for_pipeline, format, language_hint) for a raw case."""
    fmt = case["format"]
    if fmt == "voice":
        text = case["transcript"]
    elif fmt == "photo":
        text = case["ocr_text"] + " " + case.get("note", "")
    else:
        text = case["text"]
    return text.strip(), fmt


def _reply(extraction, decision, fix):
    lang = extraction["language"]
    hinglish = lang.startswith("hi")
    if decision["status"] == "ASK":
        if hinglish:
            return ("Samajh gaya, report log ho gaya hai. Lekin abhi pakka fix batana "
                    "safe nahi hoga — mujhe ye batao: (1) kaun si machine hai (uspar "
                    "likha number, jaise CNC-3)? (2) screen par koi alarm code dikh "
                    "raha hai? (3) band hone se pehle machine kya kar rahi thi? Ye "
                    "milte hi main turant fix bhej dunga.")
        return ("Got it, your report is logged. I don't have enough to name a safe fix "
                "yet, so I won't guess. Please tell me: (1) which machine (the number "
                "written on it, e.g. CNC-3)? (2) any alarm code on the screen? "
                "(3) what was the machine doing just before it stopped? With that I "
                "can match the right fix immediately.")
    machine = MACHINE_BY_ID[fix["machine_id"]]
    steps = "\n".join(f"  {i + 1}. {s}" for i, s in enumerate(fix["steps"]))
    if decision["status"] == "HOLD":
        reason = decision["reasons"][-1]
        if hinglish:
            return (f"Report mil gaya. {machine['name']} ke liye purana fix mila: "
                    f"{fix['title']}. Lekin ye case abhi roka gaya hai — {reason} "
                    f"Supervisor ki approval milte hi main steps bhej dunga. Tab tak "
                    f"machine band hi rakho.")
        return (f"Report received. For {machine['name']} I found the past fix: "
                f"{fix['title']}. This case is on hold — {reason} I will send the "
                f"steps as soon as the supervisor approves. Please keep the machine "
                f"stopped until then.")
    # APPROVE
    if hinglish:
        return (f"Samajh gaya. {machine['name']} par pehle bhi ye problem aayi thi: "
                f"{fix['title']}. Kaaran: {fix['root_cause']}. Fix ke steps:\n{steps}\n"
                f"Ho jaye to isi number par 'done' bhej dena.")
    return (f"Understood. {machine['name']} has had this problem before: "
            f"{fix['title']}. Root cause last time: {fix['root_cause']}. "
            f"Fix steps:\n{steps}\nReply 'done' on this number when finished.")


def run_case(case, backend=None):
    """Run one report through the full pipeline; return the JSON record."""
    text, fmt = normalise_input(case)
    if backend is None:
        from .catalog import PAST_FIXES

        corpus = [f"{f['title']}. {f['text']}" for f in PAST_FIXES]
        backend = get_backend(corpus)
    extraction = extract(text)
    match_result = match(extraction, text, backend)
    decision = decide(extraction, match_result)
    fix = FIX_BY_ID[decision["fix_id"]] if decision["fix_id"] else None
    reply = _reply(extraction, decision, fix)
    guard = guard_check(reply, decision["status"])
    if not guard["passed"]:
        reply = SAFE_FALLBACK
    record = {
        "case_id": case.get("case_id"),
        "backend": backend.name,
        "input": {
            "format": fmt,
            "format_label": _FORMAT_LABEL[fmt],
            "language": extraction["language"],
            "raw": text,
        },
        "extraction": extraction,
        "match": {
            "fix_id": decision["fix_id"],
            "confidence": match_result["best"]["confidence"] if match_result["best"] else match_result["best_score"],
            "abstained": match_result["abstained"],
            "candidates": match_result["candidates"],
        },
        "decision": decision,
        "reply": {"language": extraction["language"], "text": reply},
        "guard": guard,
        "audit": [
            f"intake: {_FORMAT_LABEL[fmt]}",
            f"extraction: machine={extraction['machine_id']} "
            f"codes={extraction['error_codes']} symptoms={extraction['symptoms']}",
            f"match: fix={decision['fix_id']} abstained={match_result['abstained']}",
            f"decision: {decision['status']} cost_inr={decision['estimated_cost_inr']} "
            f"human_approval_pending={decision['pending_human_approval']}",
            f"guard: passed={guard['passed']}",
        ],
    }
    return record
