"""Outgoing-message guard.

Every reply the agent sends passes this guard first (in production this is
an SIE-hosted guard model; the deterministic checks below are the offline
implementation of the same contract and always run as a second layer):

- no money commitment may leave in a message unless the decision approved it,
- no personal data (phone numbers) may be echoed back,
- no instruction that bypasses machine safety (lockout) may be sent.
"""

import re

_PHONE_RE = re.compile(r"\b(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}\b")
_MONEY_PROMISE = [
    "we will pay", "we shall pay", "payment will be made", "refund",
    "hum paisa denge", "paise mil jayenge", "company pay karegi",
]
_UNSAFE = ["bypass the safety", "bypass safety", "without lockout", "safety hata do",
           "interlock hata"]


def guard_check(text, decision_status):
    findings = []
    low = text.lower()
    if _PHONE_RE.search(text):
        findings.append("contains a phone number (personal data)")
    if decision_status != "APPROVE" and any(p in low for p in _MONEY_PROMISE):
        findings.append("promises money on a case that is not approved")
    if any(p in low for p in _UNSAFE):
        findings.append("instructs bypassing machine safety")
    return {"passed": not findings, "findings": findings}


SAFE_FALLBACK = (
    "Your report is logged. A supervisor is reviewing it and will confirm the "
    "next step shortly. Please keep the machine stopped until then."
)
