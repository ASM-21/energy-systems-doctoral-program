"""Tests for scripts/check_sources.py (standard library only).

Run from the repository root:  python -m unittest discover -s scripts -p "test_*.py" -v
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_sources as cs  # noqa: E402

TODAY = dt.date(2026, 12, 25)


def reg_row(**kw) -> dict:
    row = {c: "" for c in cs.REGISTRY_COLUMNS}
    row.update(id="smith-2020", area="econometrics", type="article", authors="A. Smith",
               title="A Paper", year="2020", publisher_or_journal="Journal", doi="10.1000/xyz.1",
               used_in="reading-list", last_verified="2026-12-01", status="verified")
    row.update(kw)
    return row


def cat_row(**kw) -> dict:
    row = {c: "" for c in cs.CATALOG_COLUMNS}
    row.update(source_id="uni-101", institution="Uni", course_number="X 101", title="Course",
               official_url="https://example.edu/x101", page_status="verified",
               page_last_verified="2026-12-01", syllabus_status="not-located",
               syllabus_last_checked="2026-12-01")
    row.update(kw)
    return row


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in columns})


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.registry = self.dir / "source-registry.csv"
        self.catalog = self.dir / "course-catalog.csv"
        self.reading = self.dir / "reading-list.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, reg_rows, cat_rows=(), reading="", strict_courses=False):
        write_csv(self.registry, cs.REGISTRY_COLUMNS, reg_rows)
        write_csv(self.catalog, cs.CATALOG_COLUMNS, list(cat_rows))
        self.reading.write_text(reading, encoding="utf-8")
        return cs.run(self.registry, self.catalog, self.reading,
                      strict_courses=strict_courses, root=self.dir, today=TODAY)

    def assertErrorContains(self, report, fragment):
        self.assertTrue(any(fragment in e for e in report.errors),
                        f"no error containing {fragment!r}; got {report.errors}")


class RepositoryRegistryTest(unittest.TestCase):
    def test_committed_registry_and_catalog_pass(self):
        report = cs.run()
        self.assertEqual(report.errors, [])

    def test_every_course_readme_core_section_is_found(self):
        missing = [w for w in cs.run().warnings if "not found" in w]
        self.assertEqual(missing, [])

    def test_every_course_readme_citation_has_a_registry_row(self):
        # The committed course pages stay fully covered, so a new reading
        # cannot be added to a core-text section without its registry row.
        report = cs.run(strict_courses=True)
        self.assertEqual(report.errors, [])

    def test_committed_registry_has_no_unverified_verified_rows(self):
        rows = cs.read_csv(cs.REGISTRY, cs.REGISTRY_COLUMNS, cs.Report(), "registry")
        self.assertGreater(len(rows), 50)
        for r in rows:
            if r["status"] == "verified":
                self.assertTrue(cs.valid_iso_date(r["last_verified"]), r["id"])


class SchemaTest(Fixture):
    def test_clean_fixture_passes(self):
        self.assertEqual(self.run_check([reg_row()]).errors, [])

    def test_wrong_header_is_rejected(self):
        self.registry.write_text("id,title\nx,y\n", encoding="utf-8")
        write_csv(self.catalog, cs.CATALOG_COLUMNS, [])
        self.reading.write_text("", encoding="utf-8")
        report = cs.run(self.registry, self.catalog, self.reading, root=self.dir, today=TODAY)
        self.assertErrorContains(report, "does not match the schema")

    def test_required_fields(self):
        self.assertErrorContains(self.run_check([reg_row(title="")]), "'title' is empty")
        self.assertErrorContains(self.run_check([reg_row(last_verified="")]), "'last_verified' is empty")

    def test_duplicate_ids(self):
        report = self.run_check([reg_row(), reg_row(doi="10.1000/other")])
        self.assertErrorContains(report, "duplicate id")

    def test_id_format(self):
        self.assertErrorContains(self.run_check([reg_row(id="Smith 2020")]), "lower-case words")

    def test_controlled_vocabularies(self):
        self.assertErrorContains(self.run_check([reg_row(area="physics")]), "unknown area")
        self.assertErrorContains(self.run_check([reg_row(type="blog")]), "unknown type")
        self.assertErrorContains(self.run_check([reg_row(status="ok")]), "unknown status")
        self.assertErrorContains(self.run_check([reg_row(used_in="Y9-99")]), "used_in token")

    def test_iso_dates(self):
        self.assertErrorContains(self.run_check([reg_row(last_verified="12/01/2026")]), "not an ISO date")
        self.assertErrorContains(self.run_check([reg_row(last_verified="2026-02-30")]), "not an ISO date")
        self.assertErrorContains(self.run_check([reg_row(last_verified="2027-01-01")]), "in the future")

    def test_year(self):
        self.assertErrorContains(self.run_check([reg_row(year="20")]), "four-digit year")
        self.assertErrorContains(self.run_check([reg_row(year="")]), "needs a publication year")

    def test_doi_syntax(self):
        self.assertErrorContains(self.run_check([reg_row(doi="10.12/x")]), "does not match")
        self.assertErrorContains(self.run_check([reg_row(doi="https://doi.org/10.1000/xyz.1")]), "bare DOI")
        self.assertErrorContains(self.run_check([reg_row(doi="doi:10.1000/xyz.1")]), "bare DOI")

    def test_url_must_be_https(self):
        self.assertErrorContains(self.run_check([reg_row(official_url="http://example.org/a")]), "https")

    def test_needs_doi_or_url_unless_needs_check(self):
        self.assertErrorContains(self.run_check([reg_row(doi="")]), "needs a DOI or an official_url")
        ok = self.run_check([reg_row(doi="", status="needs-check", notes="no publisher page found")])
        self.assertEqual(ok.errors, [])

    def test_regulatory_rows_need_version_note(self):
        row = reg_row(id="rule-x", area="regulation", type="manual", year="2026")
        self.assertErrorContains(self.run_check([row]), "version or effective date")
        row["version_or_effective"] = "Revision 3, effective 2026-06-24"
        self.assertEqual(self.run_check([row]).errors, [])
        portal = reg_row(id="portal-x", area="regulation", type="portal", year="", doi="",
                         official_url="https://example.gov/")
        self.assertErrorContains(self.run_check([portal]), "version or effective date")

    def test_flagged_rows_must_explain(self):
        for status in ("broken", "outdated", "needs-check"):
            report = self.run_check([reg_row(status=status)])
            self.assertErrorContains(report, f"a {status} row must say why")


class CoverageTest(Fixture):
    def test_reading_list_url_missing_from_registry_fails(self):
        text = "See [the page](https://example.org/book) for details."
        self.assertErrorContains(self.run_check([reg_row()], reading=text), "https://example.org/book")

    def test_reading_list_url_matches_ignoring_trailing_slash(self):
        text = "See [the page](https://example.org/book/)."
        report = self.run_check([reg_row(official_url="https://example.org/book")], reading=text)
        self.assertEqual(report.errors, [])

    def test_doi_link_matches_doi_column(self):
        text = "[DOI](https://doi.org/10.1000/xyz.1)."
        self.assertEqual(self.run_check([reg_row()], reading=text).errors, [])
        text = "[DOI](https://doi.org/10.1000/missing.2)."
        self.assertErrorContains(self.run_check([reg_row()], reading=text), "DOI 10.1000/missing.2")

    def test_plain_text_doi_is_checked(self):
        text = "DOI: 10.1000/plain.3 (2020)."
        self.assertErrorContains(self.run_check([reg_row()], reading=text), "DOI 10.1000/plain.3")

    def test_relative_links_are_ignored(self):
        text = "Use the [course](../courses/year-2/x/README.md)."
        self.assertEqual(self.run_check([reg_row()], reading=text).errors, [])

    def test_course_sections_warn_unless_strict(self):
        readme = self.dir / "courses/year-1/y1-01-power-systems/README.md"
        readme.parent.mkdir(parents=True)
        readme.write_text("# Y1-01\n\n## Core materials\n\n- [New text](https://example.org/new)\n\n"
                          "## Required assessments\n\n- [Not core](https://example.org/other)\n",
                          encoding="utf-8")
        lenient = self.run_check([reg_row()])
        self.assertEqual(lenient.errors, [])
        self.assertTrue(any("https://example.org/new" in w for w in lenient.warnings))
        self.assertFalse(any("example.org/other" in w for w in lenient.warnings))
        strict = self.run_check([reg_row()], strict_courses=True)
        self.assertErrorContains(strict, "https://example.org/new")


class CatalogTest(Fixture):
    def course(self, **kw):
        return reg_row(id="uni-101", area="energy-economics", type="course-page", year="", doi="",
                       official_url="https://example.edu/x101", used_in="course-catalog", **kw)

    def test_matching_catalog_passes(self):
        self.assertEqual(self.run_check([self.course()], [cat_row()]).errors, [])

    def test_course_page_without_catalog_row_fails(self):
        self.assertErrorContains(self.run_check([self.course()], []), "has no row in course-catalog.csv")

    def test_unknown_source_id_fails(self):
        report = self.run_check([self.course()], [cat_row(), cat_row(source_id="nope")])
        self.assertErrorContains(report, "not in source-registry.csv")

    def test_url_must_match_registry(self):
        report = self.run_check([self.course()], [cat_row(official_url="https://example.edu/other")])
        self.assertErrorContains(report, "differs from registry")

    def test_syllabus_status_rules(self):
        self.assertErrorContains(self.run_check([self.course()], [cat_row(syllabus_status="linked")]),
                                 "needs a syllabus_url")
        self.assertErrorContains(
            self.run_check([self.course()], [cat_row(syllabus_url="https://example.edu/s")]),
            "syllabus_status is not-located")
        self.assertErrorContains(self.run_check([self.course()], [cat_row(syllabus_status="public")]),
                                 "unknown syllabus_status")
        ok = self.run_check([self.course()], [cat_row(syllabus_status="linked",
                                                      syllabus_url="https://example.edu/s")])
        self.assertEqual(ok.errors, [])

    def test_catalog_dates(self):
        self.assertErrorContains(self.run_check([self.course()], [cat_row(page_last_verified="2026-13-01")]),
                                 "not an ISO date")


class FakeResponse(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    def __init__(self, broken):
        self.broken = broken
        self.calls = []

    def open(self, req, timeout=None):
        url = req.full_url
        self.calls.append(url)
        if url in self.broken:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        if "timeout" in url:
            raise TimeoutError("slow")
        return FakeResponse(b"ok")


class LinkAuditTest(Fixture):
    def test_flags_without_editing_files(self):
        rows = [reg_row(official_url="https://example.org/good"),
                reg_row(id="b", doi="", official_url="https://example.org/dead"),
                reg_row(id="c", doi="", official_url="https://example.org/timeout")]
        self.run_check(rows)
        before = self.registry.read_bytes()
        registry = cs.read_csv(self.registry, cs.REGISTRY_COLUMNS, cs.Report(), "r")
        opener = FakeOpener({"https://example.org/dead"})
        results = cs.check_links(registry, [], opener=opener)
        by_url = {u: res for _, u, res in results}
        self.assertEqual(by_url["https://example.org/good"], "ok 200")
        self.assertEqual(by_url["https://doi.org/10.1000/xyz.1"], "ok 200")
        self.assertEqual(by_url["https://example.org/dead"], "flag HTTP 404")
        self.assertEqual(by_url["https://example.org/timeout"], "flag TimeoutError")
        self.assertEqual(self.registry.read_bytes(), before)

        out = self.dir / "report.md"
        cs.write_link_report(results, out)
        text = out.read_text(encoding="utf-8")
        self.assertIn("2 flagged", text)
        self.assertIn("do not replace a citation silently", text)

    def test_each_address_is_requested_once(self):
        rows = [reg_row(doi="", official_url="https://example.org/same"),
                reg_row(id="b", doi="", official_url="https://example.org/same")]
        self.run_check(rows)
        registry = cs.read_csv(self.registry, cs.REGISTRY_COLUMNS, cs.Report(), "r")
        opener = FakeOpener(set())
        results = cs.check_links(registry, [], opener=opener)
        self.assertEqual(len(results), 2)
        self.assertEqual(opener.calls, ["https://example.org/same"])


if __name__ == "__main__":
    unittest.main()
