#!/usr/bin/env python3
"""Validate the academic source registry and the course-page catalog.

Standard library only. Default mode is offline and deterministic, so it can
block a pull request:

    python scripts/check_sources.py

It checks library/source-registry.csv (schema, required fields, controlled
vocabularies, ISO dates, DOI syntax, duplicate ids, version notes on
regulatory rows, notes on broken or outdated rows), library/course-catalog.csv
(schema, cross-references to the registry, syllabus status kept separate from
page status), and that every web address and DOI cited in
library/reading-list.md has a registry row. Addresses in the core-text
sections of the Year 1 to Year 3 course READMEs are compared with the
registry too; a missing one is a warning unless --strict-courses is given.

The optional link audit makes network requests and never edits a file:

    python scripts/check_sources.py --check-links --report link-report.md

It flags addresses that fail to load. It does not replace them, because a
failed request can mean bot blocking or a transient outage as easily as a
dead link; a person decides, and records the outcome in the registry's
status and notes columns.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "library" / "source-registry.csv"
CATALOG = ROOT / "library" / "course-catalog.csv"
READING_LIST = ROOT / "library" / "reading-list.md"

REGISTRY_COLUMNS = [
    "id", "area", "type", "authors", "title", "year", "publisher_or_journal",
    "doi", "official_url", "used_in", "version_or_effective", "last_verified",
    "status", "notes",
]
CATALOG_COLUMNS = [
    "source_id", "institution", "course_number", "title", "official_url",
    "page_status", "page_last_verified", "offering_evidence", "syllabus_status",
    "syllabus_url", "syllabus_last_checked", "notes",
]

AREAS = {"power-systems", "energy-economics", "econometrics", "mathematics",
         "regulation", "climate-policy", "infrastructure", "data"}
TYPES = {"book", "book-chapter", "article", "report", "online-text", "regulation",
         "order", "tariff", "manual", "guide", "portal", "dataset", "course-page"}
STATUSES = {"verified", "needs-check", "outdated", "broken"}
PAGE_STATUSES = STATUSES
SYLLABUS_STATUSES = {"not-located", "linked", "reviewed"}
USED_IN = {"reading-list", "course-catalog", "Y1-01", "Y1-02", "Y1-03", "Y1-04",
           "Y2-01", "Y2-02", "Y2-03", "Y2-04", "Y3-01", "Y3-02", "Y3-03"}
# Rows whose content can change under the same citation: a rule, order,
# tariff or manual, or anything in the regulation area. They must say which
# version or effective date the citation means.
REGULATORY_TYPES = {"regulation", "order", "tariff", "manual"}
# Bibliographic items where a publication year is part of the citation.
DATED_TYPES = {"book", "book-chapter", "article", "report", "order", "manual"}

ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
YEAR_RE = re.compile(r"^(1[89]|20)\d\d$")
URL_RE = re.compile(r"^https://[^\s/]+\.[^\s/]+(?:/\S*)?$")
MD_LINK_RE = re.compile(r"\]\((https?://[^)\s]+)\)")
BARE_URL_RE = re.compile(r"(?<![(\[<])\bhttps?://[^\s)>\]]+")
DOI_IN_TEXT_RE = re.compile(r"\b(10\.\d{4,9}/[^\s)\]\"'<>,;]+)")

# Core-text sections of each course README (file, heading that opens the section).
COURSE_SECTIONS = [
    ("courses/year-1/y1-01-power-systems/README.md", "## Core materials"),
    ("courses/year-1/y1-02-energy-economics/README.md", "## Core materials"),
    ("courses/year-1/y1-03-markets-regulation-pjm/README.md", "## Core and primary materials"),
    ("courses/year-1/y1-04-quantitative-methods/README.md", "## Core materials"),
    ("courses/year-2/advanced-mathematics-energy-systems/README.md", "## Core texts and open course materials"),
    ("courses/year-2/graduate-econometrics-causal-inference/README.md", "## Core texts and references"),
    ("courses/year-2/infrastructure-economics-utility-investment/README.md", "## Recommended references"),
    ("courses/year-2/electricity-market-design-optimization/README.md", "## Required materials and references"),
    ("courses/year-3/climate-economics-policy-evaluation/README.md", "## Core materials"),
    ("courses/year-3/grid-integration-storage-transmission-der/README.md", "## Core materials"),
    ("courses/year-3/energy-institutions-security-industrial-policy/README.md", "## Core materials"),
]


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def normalize_url(url: str) -> str:
    url = url.strip().rstrip(".,;")
    if url.startswith("http://"):
        url = "https://" + url[len("http://"):]
    return url.rstrip("/")


def read_csv(path: Path, columns: list[str], report: Report, label: str) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        header = reader.fieldnames or []
        if header != columns:
            report.error(f"{label}: header {header} does not match the schema {columns}")
            return []
        rows = []
        for lineno, row in enumerate(reader, start=2):
            if None in row:
                report.error(f"{label} line {lineno}: more fields than columns")
                continue
            row = {k: (v or "").strip() for k, v in row.items()}
            row["_line"] = lineno
            rows.append(row)
    return rows


def valid_iso_date(value: str) -> bool:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        dt.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def check_registry(rows: list[dict], report: Report, today: dt.date | None = None) -> None:
    today = today or dt.date.today()
    seen: dict[str, int] = {}
    for r in rows:
        where = f"source-registry.csv line {r['_line']} ({r.get('id') or 'no id'})"
        for col in ("id", "area", "type", "authors", "title", "used_in", "last_verified", "status"):
            if not r[col]:
                report.error(f"{where}: required field '{col}' is empty")
        if r["id"]:
            if not ID_RE.match(r["id"]):
                report.error(f"{where}: id must be lower-case words joined by hyphens")
            if r["id"] in seen:
                report.error(f"{where}: duplicate id (first on line {seen[r['id']]})")
            seen.setdefault(r["id"], r["_line"])
        if r["area"] and r["area"] not in AREAS:
            report.error(f"{where}: unknown area '{r['area']}'")
        if r["type"] and r["type"] not in TYPES:
            report.error(f"{where}: unknown type '{r['type']}'")
        if r["status"] and r["status"] not in STATUSES:
            report.error(f"{where}: unknown status '{r['status']}'")
        if r["year"] and not YEAR_RE.match(r["year"]):
            report.error(f"{where}: year '{r['year']}' is not a four-digit year")
        if r["type"] in DATED_TYPES and not r["year"]:
            report.error(f"{where}: a {r['type']} needs a publication year")
        if r["last_verified"]:
            if not valid_iso_date(r["last_verified"]):
                report.error(f"{where}: last_verified '{r['last_verified']}' is not an ISO date (YYYY-MM-DD)")
            elif dt.date.fromisoformat(r["last_verified"]) > today:
                report.error(f"{where}: last_verified {r['last_verified']} is in the future")
        if r["doi"]:
            if r["doi"].lower().startswith(("http", "doi:")):
                report.error(f"{where}: write the bare DOI (10.xxxx/...), not a link or 'doi:' prefix")
            elif not DOI_RE.match(r["doi"]):
                report.error(f"{where}: DOI '{r['doi']}' does not match 10.<registrant>/<suffix>")
        if r["official_url"] and not URL_RE.match(r["official_url"]):
            report.error(f"{where}: official_url must be an https address")
        if not r["doi"] and not r["official_url"] and r["status"] != "needs-check":
            report.error(f"{where}: needs a DOI or an official_url unless its status is needs-check")
        for token in [t.strip() for t in r["used_in"].split(";") if t.strip()]:
            if token not in USED_IN:
                report.error(f"{where}: used_in token '{token}' is not one of {sorted(USED_IN)}")
        if (r["type"] in REGULATORY_TYPES or r["area"] == "regulation") and not r["version_or_effective"]:
            report.error(f"{where}: regulatory rows must state the version or effective date (version_or_effective)")
        if r["status"] in {"broken", "outdated", "needs-check"} and not r["notes"]:
            report.error(f"{where}: a {r['status']} row must say why in notes (flag, do not silently replace)")


def check_catalog(rows: list[dict], registry: list[dict], report: Report, today: dt.date | None = None) -> None:
    today = today or dt.date.today()
    by_id = {r["id"]: r for r in registry}
    seen = set()
    for r in rows:
        where = f"course-catalog.csv line {r['_line']} ({r.get('source_id') or 'no id'})"
        for col in ("source_id", "institution", "course_number", "title", "official_url",
                    "page_status", "page_last_verified", "syllabus_status", "syllabus_last_checked"):
            if not r[col]:
                report.error(f"{where}: required field '{col}' is empty")
        sid = r["source_id"]
        if sid in seen:
            report.error(f"{where}: duplicate source_id")
        seen.add(sid)
        reg = by_id.get(sid)
        if sid and reg is None:
            report.error(f"{where}: source_id is not in source-registry.csv")
        elif reg is not None:
            if reg["type"] != "course-page":
                report.error(f"{where}: registry row {sid} is type '{reg['type']}', not course-page")
            if normalize_url(reg["official_url"]) != normalize_url(r["official_url"]):
                report.error(f"{where}: official_url differs from registry row {sid}")
        if r["page_status"] and r["page_status"] not in PAGE_STATUSES:
            report.error(f"{where}: unknown page_status '{r['page_status']}'")
        if r["syllabus_status"] and r["syllabus_status"] not in SYLLABUS_STATUSES:
            report.error(f"{where}: unknown syllabus_status '{r['syllabus_status']}'")
        if r["syllabus_status"] in {"linked", "reviewed"} and not r["syllabus_url"]:
            report.error(f"{where}: syllabus_status '{r['syllabus_status']}' needs a syllabus_url")
        if r["syllabus_status"] == "not-located" and r["syllabus_url"]:
            report.error(f"{where}: syllabus_url given but syllabus_status is not-located")
        for col in ("official_url", "syllabus_url"):
            if r[col] and not URL_RE.match(r[col]):
                report.error(f"{where}: {col} must be an https address")
        for col in ("page_last_verified", "syllabus_last_checked"):
            if r[col]:
                if not valid_iso_date(r[col]):
                    report.error(f"{where}: {col} '{r[col]}' is not an ISO date")
                elif dt.date.fromisoformat(r[col]) > today:
                    report.error(f"{where}: {col} {r[col]} is in the future")
    for reg in registry:
        if reg["type"] == "course-page" and reg["id"] not in seen:
            report.error(f"source-registry.csv: course-page {reg['id']} has no row in course-catalog.csv")


def citations_in(text: str) -> tuple[set[str], set[str]]:
    """Return (web addresses, DOIs) cited in Markdown text. doi.org links count as DOIs."""
    urls = set(MD_LINK_RE.findall(text)) | set(BARE_URL_RE.findall(text))
    dois = set()
    web = set()
    for u in urls:
        n = normalize_url(u)
        m = re.match(r"^https://(?:dx\.)?doi\.org/(10\..+)$", n)
        if m:
            dois.add(m.group(1))
        else:
            web.add(n)
    for d in DOI_IN_TEXT_RE.findall(text):
        dois.add(d.rstrip("."))
    # DOIs that only appear inside a publisher URL are matched by that URL.
    dois = {d for d in dois if not any(d in w for w in web)}
    return web, dois


def registry_index(registry: list[dict]) -> tuple[set[str], set[str]]:
    urls = {normalize_url(r["official_url"]) for r in registry if r["official_url"]}
    dois = {r["doi"].lower() for r in registry if r["doi"]}
    return urls, dois


def check_coverage(text: str, registry: list[dict], label: str, report: Report, strict: bool = True) -> int:
    web, dois = citations_in(text)
    reg_urls, reg_dois = registry_index(registry)
    missing = 0
    for u in sorted(web):
        if u not in reg_urls:
            missing += 1
            (report.error if strict else report.warn)(f"{label}: {u} is cited but has no registry row")
    for d in sorted(dois):
        if d.lower() not in reg_dois:
            missing += 1
            (report.error if strict else report.warn)(f"{label}: DOI {d} is cited but has no registry row")
    return missing


def section(text: str, heading: str) -> str | None:
    if heading not in text:
        return None
    body = text.split(heading, 1)[1]
    return re.split(r"^## ", body, maxsplit=1, flags=re.M)[0]


def check_course_sections(registry: list[dict], report: Report, strict: bool, root: Path = ROOT) -> None:
    for rel, heading in COURSE_SECTIONS:
        path = root / rel
        if not path.exists():
            report.warn(f"{rel}: file not found; skipped")
            continue
        body = section(path.read_text(encoding="utf-8"), heading)
        if body is None:
            report.warn(f"{rel}: heading '{heading}' not found; skipped")
            continue
        check_coverage(body, registry, f"{rel} [{heading[3:]}]", report, strict=strict)


def check_links(registry: list[dict], catalog: list[dict], timeout: float = 20.0,
                opener=None) -> list[tuple[str, str, str]]:
    """Request each address once. Returns (id, url, result) rows; changes nothing."""
    opener = opener or urllib.request.build_opener()
    targets = []
    for r in registry:
        if r["official_url"]:
            targets.append((r["id"], r["official_url"]))
        if r["doi"]:
            targets.append((r["id"], "https://doi.org/" + r["doi"]))
    for c in catalog:
        if c["syllabus_url"]:
            targets.append((c["source_id"] + " (syllabus)", c["syllabus_url"]))
    results = []
    seen = {}
    for sid, url in targets:
        if url in seen:
            results.append((sid, url, seen[url]))
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "source-registry-link-audit/1.0"})
        try:
            with opener.open(req, timeout=timeout) as resp:
                code = getattr(resp, "status", None) or resp.getcode()
                result = f"ok {code}"
        except urllib.error.HTTPError as exc:
            result = f"flag HTTP {exc.code}"
        except Exception as exc:  # network errors, timeouts, TLS failures
            result = f"flag {type(exc).__name__}"
        seen[url] = result
        results.append((sid, url, result))
    return results


def write_link_report(results: list[tuple[str, str, str]], path: Path) -> None:
    flagged = [r for r in results if not r[2].startswith("ok")]
    lines = [
        "# Source registry link audit",
        "",
        f"Run {dt.date.today().isoformat()}: {len(results)} addresses, {len(flagged)} flagged.",
        "",
        "A flag is a prompt to look, not a verdict: bot blocking, rate limits and outages also fail.",
        "Record the outcome in library/source-registry.csv (status and notes); do not replace a citation silently.",
        "",
        "| Source | Address | Result |",
        "|---|---|---|",
    ]
    for sid, url, result in flagged + [r for r in results if r[2].startswith("ok")]:
        lines.append(f"| {sid} | {url} | {result} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(registry_path: Path = REGISTRY, catalog_path: Path = CATALOG,
        reading_list: Path = READING_LIST, strict_courses: bool = False,
        root: Path = ROOT, today: dt.date | None = None) -> Report:
    report = Report()
    registry = read_csv(registry_path, REGISTRY_COLUMNS, report, "source-registry.csv")
    catalog = read_csv(catalog_path, CATALOG_COLUMNS, report, "course-catalog.csv")
    check_registry(registry, report, today)
    check_catalog(catalog, registry, report, today)
    check_coverage(reading_list.read_text(encoding="utf-8"), registry, "reading-list.md", report, strict=True)
    check_course_sections(registry, report, strict=strict_courses, root=root)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("--strict-courses", action="store_true",
                        help="treat course-README citations missing from the registry as errors")
    parser.add_argument("--check-links", action="store_true",
                        help="also request every address (network; never edits files)")
    parser.add_argument("--report", type=Path, help="write the link audit as Markdown to this path")
    parser.add_argument("--fail-on-flags", action="store_true",
                        help="with --check-links, exit 1 if any address is flagged")
    args = parser.parse_args(argv)

    report = run(strict_courses=args.strict_courses)
    for w in report.warnings:
        print(f"warning: {w}")
    for e in report.errors:
        print(f"error: {e}")
    status = 1 if report.errors else 0
    if not report.errors:
        print("source registry: schema, references and reading-list coverage OK")

    if args.check_links:
        dummy = Report()
        registry = read_csv(REGISTRY, REGISTRY_COLUMNS, dummy, "source-registry.csv")
        catalog = read_csv(CATALOG, CATALOG_COLUMNS, dummy, "course-catalog.csv")
        results = check_links(registry, catalog)
        flagged = [r for r in results if not r[2].startswith("ok")]
        for sid, url, result in results:
            print(f"link {result:>22}  {sid}  {url}")
        print(f"link audit: {len(results)} addresses, {len(flagged)} flagged (nothing was changed)")
        if args.report:
            write_link_report(results, args.report)
        if flagged and args.fail_on_flags:
            status = status or 1
    return status


if __name__ == "__main__":
    sys.exit(main())
