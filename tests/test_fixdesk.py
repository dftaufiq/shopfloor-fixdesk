"""End-to-end and unit tests for ShopFloor FixDesk (stdlib unittest)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from demo.cases import CASES
from fixdesk.agent import run_case
from fixdesk.extract import extract
from fixdesk.guard import guard_check
from fixdesk.rules import decide


class TestExtraction(unittest.TestCase):
    def test_error_code_and_machine(self):
        ext = extract("CNC machine 3 spindle hot, alarm E-402")
        self.assertEqual(ext["machine_id"], "CNC-3")
        self.assertEqual(ext["error_codes"], ["E-402"])
        self.assertIn("overheating", ext["symptoms"])

    def test_messy_hinglish_reference_resolves_machine(self):
        ext = extract(CASES[1]["transcript"])
        self.assertEqual(ext["machine_id"], "INJ-1")
        self.assertIn("pressure_drop", ext["symptoms"])
        self.assertIn("leakage", ext["symptoms"])
        self.assertTrue(ext["language"].startswith("hi"))


class TestDemoCases(unittest.TestCase):
    def test_all_five_cases_behave_as_expected(self):
        for case in CASES:
            rec = run_case(case)
            self.assertEqual(rec["decision"]["status"], case["expected"]["status"], case["case_id"])
            self.assertEqual(rec["match"]["fix_id"], case["expected"]["fix_id"], case["case_id"])
            self.assertTrue(rec["guard"]["passed"], case["case_id"])

    def test_ambiguous_case_abstains(self):
        rec = run_case(CASES[3])
        self.assertTrue(rec["match"]["abstained"])
        self.assertEqual(rec["decision"]["status"], "ASK")

    def test_held_case_waits_for_human(self):
        rec = run_case(CASES[4])
        self.assertEqual(rec["decision"]["status"], "HOLD")
        self.assertTrue(rec["decision"]["pending_human_approval"])
        self.assertGreater(rec["decision"]["estimated_cost_inr"], 10000)


class TestGuard(unittest.TestCase):
    def test_blocks_money_promise_on_unapproved_case(self):
        result = guard_check("Don't worry, we will pay for the new part.", "HOLD")
        self.assertFalse(result["passed"])

    def test_blocks_phone_number(self):
        result = guard_check("Call the vendor on 98110 24680 today.", "APPROVE")
        self.assertFalse(result["passed"])

    def test_passes_normal_reply(self):
        result = guard_check("Fit the new filter and run the spindle at 2000 rpm.", "APPROVE")
        self.assertTrue(result["passed"])


class TestRules(unittest.TestCase):
    def test_no_machine_means_ask(self):
        decision = decide(
            {"machine_id": None, "error_codes": [], "symptoms": []},
            {"abstained": True, "best": None, "best_score": 0.0},
        )
        self.assertEqual(decision["status"], "ASK")


if __name__ == "__main__":
    unittest.main()
