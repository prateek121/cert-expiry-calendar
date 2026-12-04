import unittest
from datetime import date
from io import StringIO

from pqc_review import review


class MigrationReviewTests(unittest.TestCase):
    def run_plan(self, rows, expiry="2028-03-02"):
        inventory = StringIO(f"name,expires\na,{expiry}\n")
        plans = StringIO("name,owner,lead_days,evidence_ref\n" + rows)
        return review(inventory, plans, date(2028, 3, 1))[0]["flags"]

    def test_window_inclusive(self):
        self.assertEqual(self.run_plan("a,ops,1,LAB-1"), ["review_window_open"])
        self.assertEqual(self.run_plan("a,ops,0,LAB-1"), [])

    def test_missing_and_incomplete(self):
        self.assertEqual(self.run_plan(""), ["missing_plan"])
        self.assertEqual(self.run_plan("a,,,"), ["assign_owner", "estimate_lead_time", "record_evidence"])

    def test_expired(self):
        self.assertEqual(self.run_plan("a,ops,0,LAB-1", "2028-02-29"), ["past_expiry"])

    def test_invalid_plan(self):
        for rows in ("b,ops,1,doc", "a,ops,-1,doc", "a,ops,1,doc\na,ops,1,doc"):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.run_plan(rows)
