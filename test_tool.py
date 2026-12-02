from datetime import date
from io import StringIO
import unittest

from tool import reminders


class CalendarTests(unittest.TestCase):
    def report(self, rows):
        return reminders(StringIO("name,expires\n" + rows), date(2028, 2, 28), 1)

    def test_inclusive_leap_day_window(self):
        report = self.report("edge,2028-02-29\npast,2028-02-26\nlater,2028-03-01\ntoday,2028-02-28\n")
        self.assertEqual([item["days_remaining"] for item in report], [-2, 0, 1])

    def test_quoted_label(self):
        self.assertEqual(self.report('"web, east",2028-02-28\n')[0]["name"], "web, east")

    def test_invalid_rows(self):
        for rows in ("x,2027-02-29\n", "x,2028-02-29\nx,2028-03-01\n", "x\n", "x,,oops\n"):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.report(rows)

    def test_bad_headers(self):
        with self.assertRaises(ValueError):
            reminders(StringIO("hostname,date\n"), date.today(), 30)
