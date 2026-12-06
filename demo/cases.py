"""The five mandatory demo cases for Infer-a-thon Track 1.

Coverage (per the official problem statement):
- 3 input formats: WhatsApp text, voice note, photo (nameplate OCR)
- 2 languages: English and Hinglish
- case 2: a messy reference ("teesri wali badi machine jo plastic ke part
  banati hai" — no machine ID, no error code) matched to the right machine
  and the right past fix
- case 4: an unclear report where the agent asks instead of guessing
- case 5: a case held by a rule (part cost above technician authority)
"""

CASES = [
    {
        "case_id": "case-1-text-en-straightforward",
        "format": "text",
        "text": "CNC machine 3 spindle is getting very hot and alarm E-402 comes "
                "after 20 minutes of running. Please send the fix.",
        "expected": {"fix_id": "F-101", "status": "APPROVE"},
    },
    {
        "case_id": "case-2-voice-hinglish-messy-reference",
        "format": "voice",
        "transcript": "Bhaiya, woh teesri wali badi machine jo plastic ke part "
                      "banati hai, usme pressure nahi ban raha, plastic bahar aa "
                      "raha hai nozzle se, part chhote ban rahe hain.",
        "expected": {"fix_id": "F-103", "status": "APPROVE"},
    },
    {
        "case_id": "case-3-photo-en-error-code",
        "format": "photo",
        "ocr_text": "VMC-850 CNC MILLING MACHINE 3 ALARM E-118 TOOL CHANGER JAM",
        "note": "Photo attached. Tool stuck in the spindle, machine CNC-3, "
                "changer arm half moved.",
        "expected": {"fix_id": "F-107", "status": "APPROVE"},
    },
    {
        "case_id": "case-4-text-hinglish-ambiguous",
        "format": "text",
        "text": "Machine band ho gayi hai, chal nahi rahi. Jaldi dekho.",
        "expected": {"fix_id": None, "status": "ASK"},
    },
    {
        "case_id": "case-5-voice-en-held-by-rule",
        "format": "voice",
        "transcript": "Generator 2 failed to start this morning. It cranks but "
                      "doesn't fire, and the battery looks weak. Whole plant is "
                      "on the other DG set.",
        "expected": {"fix_id": "F-104", "status": "HOLD"},
    },
]
