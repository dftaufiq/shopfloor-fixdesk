"""Run the five mandatory demo cases and print the full transcript.

Usage:
    python demo/run_demo.py            # local fallback backend (offline)
    SIE_API_KEY=... python demo/run_demo.py   # live SIE Serverless backend

Writes demo/results.json with the structured record of every case and
prints a checklist summary against the Track 1 demo requirements.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from demo.cases import CASES
from fixdesk.agent import run_case
from fixdesk.catalog import PAST_FIXES
from fixdesk.sie_client import get_backend


def main():
    corpus = [f"{f['title']}. {f['text']}" for f in PAST_FIXES]
    backend = get_backend(corpus)
    print(f"Backend: {backend.name}\n")
    records = []
    passed = 0
    for case in CASES:
        rec = run_case(case, backend=backend)
        records.append(rec)
        exp = case["expected"]
        ok = rec["decision"]["status"] == exp["status"] and rec["match"]["fix_id"] == exp["fix_id"]
        passed += ok
        print("=" * 78)
        print(f"{case['case_id']}  [{rec['input']['format_label']}, {rec['input']['language']}]")
        print(f"INPUT : {rec['input']['raw']}")
        print(f"EXTRACT: machine={rec['extraction']['machine_id']} "
              f"(conf {rec['extraction']['machine_confidence']}) "
              f"codes={rec['extraction']['error_codes']} "
              f"symptoms={rec['extraction']['symptoms']}")
        print(f"MATCH : fix={rec['match']['fix_id']} confidence={rec['match']['confidence']} "
              f"abstained={rec['match']['abstained']}")
        print(f"DECIDE: {rec['decision']['status']} | cost Rs {rec['decision']['estimated_cost_inr']:,} "
              f"| human approval pending: {rec['decision']['pending_human_approval']}")
        for r in rec["decision"]["reasons"]:
            print(f"        - {r}")
        print(f"REPLY ({rec['reply']['language']}): {rec['reply']['text']}")
        print(f"GUARD : passed={rec['guard']['passed']} {rec['guard']['findings']}")
        print(f"CHECK : expected status={exp['status']} fix={exp['fix_id']} -> {'PASS' if ok else 'FAIL'}")
    out = os.path.join(os.path.dirname(__file__), "results.json")
    with open(out, "w") as fh:
        json.dump(records, fh, indent=2, ensure_ascii=False)
    print("=" * 78)
    formats = sorted({r["input"]["format"] for r in records})
    langs = sorted({r["input"]["language"] for r in records})
    print(f"SUMMARY: {passed}/{len(CASES)} cases behaved as expected")
    print(f"Formats covered: {formats} | Languages covered: {langs}")
    print(f"Messy reference matched: case 2 -> {records[1]['match']['fix_id']} "
          f"(machine {records[1]['extraction']['machine_id']})")
    print(f"Ambiguous case asked, not guessed: case 4 -> {records[3]['decision']['status']}")
    print(f"Rule-held case: case 5 -> {records[4]['decision']['status']} "
          f"(Rs {records[4]['decision']['estimated_cost_inr']:,})")
    print(f"Structured records written to {out}")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
