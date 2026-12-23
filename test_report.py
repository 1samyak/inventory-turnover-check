import unittest
import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from inventory_turnover_check import analyze


class TestReport(unittest.TestCase):
    def fixture(self):
        return json.loads(Path(__file__).with_name("example.json").read_text())

    def test_turnover(self):
        r=analyze(self.fixture());self.assertEqual(r["period_turnover"],Decimal("4.5"));self.assertEqual(r["days_inventory_held"],Decimal(20))
    def test_unit_conversion(self):
        self.assertEqual(analyze(self.fixture())["average_inventory_base"],Decimal(100000))
    def test_same_scope(self):
        d=self.fixture();d["opening_inventory"]["scope"]="standalone"
        with self.assertRaises(ValueError):analyze(d)
    def test_opening_date(self):
        d=self.fixture();d["opening_inventory"]["date"]="2026-01-01"
        with self.assertRaises(ValueError):analyze(d)
    def test_zero_inventory(self):
        d=self.fixture();d["opening_inventory"]["value"]=0;d["closing_inventory"]["value"]=0
        self.assertIsNone(analyze(d)["period_turnover"])
    def test_zero_cogs(self):
        d=self.fixture();d["cost_of_sales"]["value"]=0
        r=analyze(d);self.assertEqual(r["period_turnover"],0);self.assertIsNone(r["days_inventory_held"])
    def test_leap_year_days(self):
        d=self.fixture()
        d["cost_of_sales"]["start"]="2024-01-01";d["cost_of_sales"]["end"]="2024-03-31"
        d["opening_inventory"]["date"]="2023-12-31";d["closing_inventory"]["date"]="2024-03-31"
        self.assertEqual(analyze(d)["period_days"],91)
    def test_negative_inventory(self):
        d=self.fixture();d["closing_inventory"]["value"]=-.1
        with self.assertRaises(ValueError):analyze(d)

if __name__ == "__main__":
    unittest.main()
