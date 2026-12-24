"""Tests for the estimators, diagnostics, prediction split and the full run."""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import analysis
import panel
import run

HERE = Path(__file__).resolve().parent


def exact_panel(slope: float = -0.5, year_trend: float = 0.01) -> pd.DataFrame:
    """Noise-free panel where log use = a + slope * log price + year_trend * t."""
    rng = np.random.default_rng(0)
    rows = []
    for i in range(12):
        for year in range(2010, 2016):
            log_p = 2.0 + 0.3 * rng.standard_normal()
            log_q = 9.0 + slope * log_p + year_trend * (year - 2010)
            customers = 1000.0 + 10 * i
            price = float(np.exp(log_p))
            sales_mwh = float(np.exp(log_q)) * customers / 1000.0
            rows.append({"state": f"S{i:02d}", "year": year, "customers": customers,
                         "sales_mwh": sales_mwh, "price_cents_per_kwh": price,
                         "revenue_million_usd": price / 100 * sales_mwh * 1000 / 1e6})
    return panel.finalize_panel(pd.DataFrame(rows), source="synthetic")


class EstimatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = panel.generate_synthetic_panel()
        cls.models, cls.fits = analysis.fit_models(cls.data)
        cls.coef = cls.models.set_index("model")["coef_log_price"]

    def test_recovers_exact_slope_without_noise(self):
        # With a year effect in the outcome, the models that absorb it are exact.
        coef = analysis.fit_models(exact_panel(-0.5))[0].set_index("model")["coef_log_price"]
        self.assertAlmostEqual(coef["M2_year_fe"], -0.5, places=8)
        self.assertAlmostEqual(coef["M3_two_way_fe"], -0.5, places=8)
        # Without one, the pooled model is exact too.
        for value in analysis.fit_models(exact_panel(-0.5, year_trend=0.0))[0]["coef_log_price"]:
            self.assertAlmostEqual(value, -0.5, places=8)

    def test_analysis_sample_drops_incomplete_rows_once(self):
        data = self.data.copy()
        data.loc[[3, 40, 41], "customers"] = np.nan
        data["log_kwh_per_customer"] = np.log(data["sales_mwh"] * 1000.0 / data["customers"])
        with self.assertRaisesRegex(ValueError, "analysis_sample"):
            analysis.fit_models(data)
        sample, dropped = analysis.analysis_sample(data)
        self.assertEqual(dropped, 3)
        self.assertEqual(len(sample), len(data) - 3)
        self.assertTrue(sample.index.equals(pd.RangeIndex(len(sample))))
        models, fits = analysis.fit_models(sample)
        self.assertEqual(int(models.iloc[0]["n_obs"]), len(sample))
        diag = analysis.diagnostics(sample, fits["M2_year_fe"])
        self.assertTrue(np.isfinite(diag["residual_within_state_ar1"]))

    def test_year_fe_slope_matches_frisch_waugh_lovell(self):
        self.assertAlmostEqual(self.coef["M2_year_fe"], analysis.closed_form_coef(self.data), places=10)

    def test_association_is_not_the_causal_elasticity(self):
        truth = panel.TRUE_ELASTICITY
        bias_m2 = self.coef["M2_year_fe"] - truth
        bias_m3 = self.coef["M3_two_way_fe"] - truth
        self.assertLess(bias_m2, -0.15)              # confounded cross-state association
        self.assertLess(abs(bias_m3), abs(bias_m2))  # state FE remove the fixed confounder
        self.assertLess(bias_m3, -0.03)              # simultaneity survives fixed effects

    def test_clustered_se_exceeds_conventional_with_serial_correlation(self):
        m2 = self.models.set_index("model").loc["M2_year_fe"]
        self.assertGreater(m2["se_cluster_state"], 2 * m2["se_conventional"])
        self.assertLess(m2["ci95_cluster_low"], m2["coef_log_price"])
        self.assertGreater(m2["ci95_cluster_high"], m2["coef_log_price"])

    def test_diagnostics_detect_serial_correlation_and_report_fields(self):
        diag = analysis.diagnostics(self.data, self.fits["M2_year_fe"])
        self.assertGreater(diag["residual_within_state_ar1"], 0.5)
        for key in ("breusch_pagan_p", "reset_p", "jarque_bera_p", "condition_number"):
            self.assertTrue(np.isfinite(diag[key]))
        self.assertEqual(len(diag["most_influential"]), 5)

    def test_two_way_demean_reproduces_m3_slope_on_unbalanced_panel(self):
        sub = self.data.drop(index=[0, 1, 2, 50, 300, 301, 700]).reset_index(drop=True)
        m3 = analysis.fit_models(sub)[0].set_index("model").loc["M3_two_way_fe", "coef_log_price"]
        d = analysis.two_way_demean(sub)
        x, y = d["log_price"].to_numpy(), d["log_kwh_per_customer"].to_numpy()
        self.assertAlmostEqual(float(x @ y / (x @ x)), m3, places=8)

    def test_residual_ar1_near_zero_for_independent_residuals(self):
        rng = np.random.default_rng(3)
        resid = pd.Series(rng.standard_normal(len(self.data)))
        self.assertLess(abs(analysis.residual_ar1(self.data, resid)), 0.1)

    def test_grouped_cv_never_splits_a_state(self):
        cv = analysis.grouped_cv(self.data)
        flat = [s for fold in cv["fold_states"] for s in fold]
        self.assertEqual(sorted(flat), sorted(self.data["state"].unique()))
        self.assertEqual(len(flat), len(set(flat)))
        self.assertLess(cv["rmse_year_fe_plus_log_price"], cv["rmse_year_mean_baseline"])

    def test_leave_one_state_out_and_sensitivity(self):
        loso = analysis.leave_one_state_out(self.data)
        self.assertEqual(len(loso), 51)
        self.assertLessEqual(loso["coef_log_price"].min(), self.coef["M2_year_fe"])
        self.assertGreaterEqual(loso["coef_log_price"].max(), self.coef["M2_year_fe"])
        sens = analysis.sensitivity(self.data)
        self.assertAlmostEqual(sens.iloc[0]["coef_log_price"], self.coef["M2_year_fe"], places=10)
        self.assertEqual(int(sens.iloc[2]["n_obs"] + sens.iloc[3]["n_obs"]), len(self.data))

    def test_yearly_summary_weighted_price_matches_revenue_over_sales(self):
        yearly = analysis.yearly_summary(self.data)
        self.assertEqual(len(yearly), 23)
        y0 = self.data[self.data["year"] == 2001]
        expected = y0["revenue_million_usd"].sum() * 1e8 / (y0["sales_mwh"].sum() * 1000)
        self.assertAlmostEqual(yearly.iloc[0]["price_cents_weighted"], expected, places=8)


class EndToEndTest(unittest.TestCase):
    TABLES = ["table_descriptive.csv", "table_yearly.csv", "table_models.csv",
              "table_sensitivity.csv", "table_leave_one_state_out.csv", "report.md", "panel.csv"]

    def test_synthetic_run_is_reproducible_and_labelled(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            res = run.run("synthetic", Path(a))
            run.run("synthetic", Path(b))
            for name in self.TABLES:
                self.assertEqual((Path(a) / name).read_bytes(), (Path(b) / name).read_bytes(), name)
            for fig in res["figures"]:
                self.assertGreater((Path(a) / fig).stat().st_size, 1000)
                # Figures carry no timestamp or software metadata, so a rerun in
                # the pinned environment reproduces them byte for byte.
                self.assertEqual((Path(a) / fig).read_bytes(), (Path(b) / fig).read_bytes(), fig)
            self.assertEqual(len(res["figures"]), 6)
            self.assertIn(run.BANNER, (Path(a) / "report.md").read_text(encoding="utf-8"))
            stored = json.loads((Path(a) / "results.json").read_text(encoding="utf-8"))
            self.assertEqual(stored["banner"], run.BANNER)
            self.assertEqual(stored["synthetic_truth_check"]["true_elasticity"], panel.TRUE_ELASTICITY)

    def test_auto_source_falls_back_to_synthetic_without_cache(self):
        with tempfile.TemporaryDirectory() as raw:
            data = run.load_panel("auto", raw_dir=Path(raw))
        self.assertEqual(set(data["source"]), {"synthetic"})

    def test_auto_and_public_source_use_cached_extract(self):
        with tempfile.TemporaryDirectory() as raw:
            shutil.copy(HERE / "fixtures" / "eia_api_v2_retail_sales_fixture.json", Path(raw) / "page_000.json")
            (Path(raw) / "manifest.json").write_text("{}", encoding="utf-8")
            for source in ("auto", "public"):
                data = run.load_panel(source, raw_dir=Path(raw))
                self.assertEqual(set(data["source"]), {"eia_api_v2"})

    def test_public_path_end_to_end_with_api_shaped_records(self):
        """Offline run of the public branch: synthetic values relabelled as API records.

        This exercises parsing, missing-value handling, the analysis sample and
        every output on the public code path without any network access. The
        numbers are synthetic; only the record shape matches the EIA API.
        """
        synth = panel.generate_synthetic_panel()
        codes = dict(zip(sorted(synth["state"].unique()), panel.STATE_CODES))
        records = []
        for _, r in synth.iterrows():
            records.append({
                "period": str(int(r["year"])), "stateid": codes[r["state"]], "sectorid": "RES",
                "customers": r["customers"], "price": f"{r['price_cents_per_kwh']:.4f}",
                "revenue": f"{r['revenue_million_usd']:.6f}", "sales": f"{r['sales_mwh'] / 1000.0:.6f}",
                "customers-units": "number of customers", "price-units": "cents per kilowatt-hour",
                "revenue-units": "million dollars", "sales-units": "million kilowatt hours",
            })
        records[0]["customers"] = None   # withheld or not reported
        records[30]["sales"] = ""
        with tempfile.TemporaryDirectory() as raw, tempfile.TemporaryDirectory() as out:
            body = {"response": {"total": len(records), "data": records}, "apiVersion": "test"}
            (Path(raw) / "page_000.json").write_text(json.dumps(body), encoding="utf-8")
            (Path(raw) / "manifest.json").write_text("{}", encoding="utf-8")
            res = run.run("public", Path(out), raw_dir=Path(raw))
            self.assertIsNone(res["banner"])
            self.assertIsNone(res["synthetic_truth_check"])
            self.assertEqual(res["audit"]["rows_dropped_incomplete"], 2)
            self.assertEqual(res["audit"]["n_rows_analysis_sample"], len(records) - 2)
            self.assertEqual(res["models"][0]["n_obs"], len(records) - 2)
            report = (Path(out) / "report.md").read_text(encoding="utf-8")
            self.assertNotIn(run.BANNER, report)
            self.assertEqual(len(pd.read_csv(Path(out) / "panel.csv")), len(records))

    def test_unknown_source_rejected(self):
        with self.assertRaises(ValueError):
            run.load_panel("bogus")


if __name__ == "__main__":
    unittest.main()
