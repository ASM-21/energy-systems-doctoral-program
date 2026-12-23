"""Tests for parsing, auditing, the synthetic fallback and acquisition caching."""
from __future__ import annotations

import io
import json
import math
import shutil
import tempfile
import unittest
import urllib.parse
from pathlib import Path

import numpy as np
import pandas as pd

import acquire
import panel

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixtures" / "eia_api_v2_retail_sales_fixture.json"


def fixture_records() -> list[dict]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["response"]["data"]


class ParseRetailSalesTest(unittest.TestCase):
    def setUp(self):
        self.frame = panel.parse_retail_sales(fixture_records())

    def test_keeps_only_state_level_residential_rows(self):
        self.assertEqual(sorted(self.frame["state"].unique()), ["DE", "VT", "WY"])
        self.assertEqual(len(self.frame), 6)  # US, NEW division and the COM row are dropped
        self.assertEqual(list(self.frame.columns), panel.PANEL_COLUMNS)

    def test_unit_conversion_and_derived_variables(self):
        de = self.frame.set_index(["state", "year"]).loc[("DE", 2022)]
        self.assertAlmostEqual(de["sales_mwh"], 4_800_000.0)
        self.assertAlmostEqual(de["kwh_per_customer"], 4800e6 / 450000)
        self.assertAlmostEqual(de["log_price"], math.log(13.5))
        self.assertAlmostEqual(de["revenue_identity_gap"], 0.0, places=12)

    def test_thousands_separator_parsed(self):
        vt = self.frame.set_index(["state", "year"]).loc[("VT", 2023)]
        self.assertAlmostEqual(vt["sales_mwh"], 2_050_000.0)

    def test_blank_values_stay_missing_not_zero(self):
        wy = self.frame.set_index(["state", "year"]).loc[("WY", 2023)]
        self.assertTrue(np.isnan(wy["sales_mwh"]))
        self.assertTrue(np.isnan(wy["customers"]))
        self.assertTrue(np.isnan(wy["kwh_per_customer"]))
        self.assertAlmostEqual(wy["price_cents_per_kwh"], 11.5)

    def test_unit_spellings_accepted(self):
        for spelling in ("million kilowatthours", "million kilowatt hours", "Million Kilowatt-Hours"):
            records = fixture_records()
            for rec in records:
                rec["sales-units"] = spelling
                rec["price-units"] = "cents per kilowatt-hour"
            frame = panel.parse_retail_sales(records)
            self.assertGreater(len(frame), 0)

    def test_unexpected_units_rejected(self):
        records = fixture_records()
        records[0]["sales-units"] = "thousand megawatthours"
        with self.assertRaisesRegex(ValueError, "declared"):
            panel.parse_retail_sales(records)

    def test_duplicate_state_year_rejected(self):
        records = fixture_records()
        records.append(dict(records[0]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            panel.parse_retail_sales(records)

    def test_non_positive_values_rejected(self):
        records = fixture_records()
        records[0]["price"] = "0"
        with self.assertRaisesRegex(ValueError, "Non-positive"):
            panel.parse_retail_sales(records)

    def test_no_matching_rows_rejected(self):
        with self.assertRaises(ValueError):
            panel.parse_retail_sales(fixture_records(), sector="IND")

    def test_load_raw_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(FIXTURE, Path(tmp) / "page_000.json")
            self.assertEqual(len(panel.load_raw_pages(Path(tmp))), len(fixture_records()))
            (Path(tmp) / "page_001.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                panel.load_raw_pages(Path(tmp))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                panel.load_raw_pages(Path(tmp))


class AuditTest(unittest.TestCase):
    def test_audit_reports_gaps_and_identity_failures(self):
        frame = panel.parse_retail_sales(fixture_records())
        audit = panel.audit_panel(frame)
        self.assertEqual(audit["n_units"], 3)
        self.assertEqual(audit["missing_by_column"]["sales_mwh"], 1)
        self.assertEqual(audit["rows_failing_revenue_identity"], 0)
        frame.loc[0, "revenue_identity_gap"] = 0.05
        self.assertEqual(panel.audit_panel(frame)["rows_failing_revenue_identity"], 1)

    def test_unbalanced_panel_flagged(self):
        frame = panel.generate_synthetic_panel()
        frame = frame[~((frame["state"] == "S05") & (frame["year"] == 2010))]
        audit = panel.audit_panel(frame)
        self.assertFalse(audit["balanced"])
        self.assertEqual(audit["units_with_gaps"], ["S05"])


class SyntheticPanelTest(unittest.TestCase):
    def test_deterministic_and_matches_committed_csv(self):
        a = panel.generate_synthetic_panel()
        b = panel.generate_synthetic_panel()
        pd.testing.assert_frame_equal(a, b)
        committed = panel.read_panel_csv(HERE / "data" / "synthetic_state_panel.csv")
        pd.testing.assert_frame_equal(committed, a, check_exact=False, rtol=1e-12)

    def test_shape_labels_and_identity(self):
        frame = panel.generate_synthetic_panel()
        audit = panel.audit_panel(frame)
        self.assertEqual((audit["n_units"], audit["first_year"], audit["last_year"]), (51, 2001, 2023))
        self.assertTrue(audit["balanced"])
        self.assertEqual(audit["rows_failing_revenue_identity"], 0)
        self.assertTrue(frame["state"].str.fullmatch(r"S\d\d").all())
        self.assertFalse(set(frame["state"]) & set(panel.STATE_CODES))
        self.assertEqual(set(frame["source"]), {"synthetic"})

    def test_different_seed_changes_data(self):
        a = panel.generate_synthetic_panel(seed=1)
        b = panel.generate_synthetic_panel(seed=2)
        self.assertFalse(np.allclose(a["log_price"], b["log_price"]))


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class AcquireTest(unittest.TestCase):
    def test_url_contains_request_and_redacts_key(self):
        url = acquire.build_url(2001, 2023, "RES", 0, "SECRET123")
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        self.assertEqual(query["facets[sectorid][]"], ["RES"])
        self.assertEqual(sorted(query["data[]"]), ["customers", "price", "revenue", "sales"])
        self.assertEqual(query["frequency"], ["annual"])
        self.assertNotIn("SECRET123", acquire.redact(url))
        self.assertIn("REDACTED", acquire.redact(url))

    def test_pagination_cache_manifest_and_reuse(self):
        records = fixture_records()
        calls = []

        def opener(url, timeout=60):
            calls.append(url)
            offset = int(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)["offset"][0])
            chunk = records[offset:offset + 4]
            body = {"response": {"total": len(records), "data": chunk}, "apiVersion": "test"}
            return FakeResponse(json.dumps(body).encode())

        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp)
            acquire.acquire(raw_dir=raw, api_key="SECRET123", opener=opener)
            self.assertEqual(len(calls), 3)  # 9 rows in pages of at most 4
            manifest_text = (raw / "manifest.json").read_text(encoding="utf-8")
            self.assertNotIn("SECRET123", manifest_text)
            manifest = json.loads(manifest_text)
            self.assertEqual(sum(p["rows"] for p in manifest["pages"]), len(records))
            self.assertEqual(len(panel.load_raw_pages(raw)), len(records))

            def no_network(url, timeout=60):
                raise AssertionError("cache should have been used")

            acquire.acquire(raw_dir=raw, opener=no_network)
            (raw / "page_000.json").write_text("tampered", encoding="utf-8")
            self.assertFalse(acquire.cache_is_current(raw, acquire.request_signature(2001, 2023, "RES")))
            self.assertFalse(acquire.cache_is_current(raw, acquire.request_signature(2001, 2022, "RES")))

    def test_missing_key_without_cache_exits(self):
        import os
        saved = os.environ.pop("EIA_API_KEY", None)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(SystemExit):
                    acquire.acquire(raw_dir=Path(tmp))
        finally:
            if saved is not None:
                os.environ["EIA_API_KEY"] = saved

    def test_fetch_retries_then_succeeds(self):
        attempts = []

        def flaky(url, timeout=60):
            attempts.append(url)
            if len(attempts) < 2:
                raise OSError("transient")
            return FakeResponse(b"ok")

        original = acquire.time.sleep
        acquire.time.sleep = lambda s: None
        try:
            self.assertEqual(acquire.fetch("https://example.invalid", opener=flaky), b"ok")
        finally:
            acquire.time.sleep = original
        self.assertEqual(len(attempts), 2)


if __name__ == "__main__":
    unittest.main()
