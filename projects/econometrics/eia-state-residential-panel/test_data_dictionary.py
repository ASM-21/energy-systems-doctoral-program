"""The machine-readable data dictionary, the README table, the panel schema
and the committed synthetic panel must describe the same columns."""
from __future__ import annotations

import csv
import re
import unittest
from pathlib import Path

import panel

HERE = Path(__file__).resolve().parent
TYPES = {"string", "integer", "float"}


def read_dictionary() -> list[dict]:
    with (HERE / "data-dictionary.csv").open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


class DataDictionaryTest(unittest.TestCase):
    def setUp(self):
        self.rows = read_dictionary()
        self.columns = [r["column"] for r in self.rows]

    def test_dictionary_matches_panel_schema_in_order(self):
        self.assertEqual(self.columns, list(panel.PANEL_COLUMNS))

    def test_every_entry_is_complete(self):
        for r in self.rows:
            self.assertIn(r["type"], TYPES, r["column"])
            self.assertTrue(r["definition"].strip(), r["column"])
            self.assertTrue(r["source_field"].strip(), r["column"])

    def test_raw_fields_cite_the_units_the_parser_enforces(self):
        by_col = {r["column"]: r for r in self.rows}
        mapping = {"customers": "customers", "sales_mwh": "sales",
                   "revenue_million_usd": "revenue", "price_cents_per_kwh": "price"}
        for col, field in mapping.items():
            src = panel.normalize_units(by_col[col]["source_field"])
            self.assertIn(panel.normalize_units(panel.EXPECTED_UNITS[field]), src, col)

    def test_readme_table_lists_the_same_columns(self):
        text = (HERE / "README.md").read_text(encoding="utf-8")
        section = text.split("## Data dictionary", 1)[1].split("\n## ", 1)[0]
        listed = re.findall(r"^\| `([a-z_]+)` \|", section, flags=re.M)
        self.assertEqual(listed, self.columns)

    def test_committed_synthetic_panel_conforms(self):
        with (HERE / "data" / "synthetic_state_panel.csv").open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            self.assertEqual(reader.fieldnames, self.columns)
            data = list(reader)
        self.assertGreater(len(data), 0)
        types = {r["column"]: r["type"] for r in self.rows}
        for row in data:
            for col, kind in types.items():
                value = row[col]
                if value == "":
                    continue  # missing stays missing
                if kind == "integer":
                    int(value)
                elif kind == "float":
                    float(value)
            self.assertEqual(row["source"], "synthetic")


if __name__ == "__main__":
    unittest.main()
