# Academic Source Registry

**Registry:** [`source-registry.csv`](source-registry.csv) (one row per source)  
**Course pages:** [`course-catalog.csv`](course-catalog.csv) (page status and syllabus status, kept apart)  
**Checker:** `scripts/check_sources.py`, run in CI by `.github/workflows/source-registry.yml`  
**Last full check:** 2026-12-25

The registry is the machine-readable record behind the [core reading list](reading-list.md), the core-text sections of the Year 1 to Year 3 course READMEs, and the [course reference catalog](course-catalog.md). It records what each source is, where its official record lives, which course uses it, when it was last checked and what that check found. It does not replace the reading list, which stays the page a learner reads.

## Scope and current state

68 sources: 56 verified, 5 needs-check, 6 outdated, 1 broken. By area: econometrics 15, regulation 14, mathematics 14, power systems 8, energy economics 8, data and institutions 5, infrastructure economics 4. **Climate policy has no rows yet**, because no course in Years 1 and 2 cites a climate-policy core text; that department of the bibliography is still to be built, and its sources must be verified before they are listed.

Sources flagged on 2026-12-25 and left in place for a person to resolve:

| Source | Status | What was found |
|---|---|---|
| Imbens and Rubin (2015), Cambridge record | broken | The cited address lacks the book identifier and fails; the full Cambridge record resolves and gives DOI 10.1017/CBO9781139025751 |
| Hernán and Robins (2020), *What If* | outdated | The cited address now shows the author's faculty profile; the author's own book page gives the citation |
| Cunningham, *The Mixtape* online text | outdated | The site now presents a second edition titled *Causal Inference: The Remix* |
| LBNL Electricity Markets & Policy | outdated | The department is now titled Energy Markets & Planning |
| NREL | outdated | DOE renamed the laboratory the National Laboratory of the Rockies (December 2025) |
| NERC reliability assessments page | outdated | The page declares a new canonical address |
| PJM Manuals 20 and 21A | outdated | Retired effective 2025-06-01; kept so that older citations are recognised |
| Yale record for *The Mixtape*, Monitoring Analytics reports | needs-check | Automated retrieval was refused or unreadable; not evidence of a dead link |
| Phillips (1993), Hopp and Spearman (2011), NARUC (1992) | needs-check | Metadata seen only on bookseller listings or incomplete official pages |

Citation details in course READMEs that differ from the publisher record are noted in the row's `notes` (for example, the Y1-01 Kersting citation omits the co-author and the 5th edition's full title). The registry flags them; it does not rewrite the course pages.

## Columns

| Column | Meaning |
|---|---|
| `id` | Stable key, lower-case words joined by hyphens (`kirschen-strbac-2018`) |
| `area` | `power-systems`, `energy-economics`, `econometrics`, `mathematics`, `regulation`, `climate-policy`, `infrastructure` or `data` |
| `type` | `book`, `book-chapter`, `article`, `report`, `online-text`, `regulation`, `order`, `tariff`, `manual`, `guide`, `portal`, `dataset` or `course-page` |
| `authors` | Authors or issuing body, separated by semicolons |
| `title`, `year`, `publisher_or_journal` | Bibliographic metadata as shown on the official record; journal rows give volume, issue and pages |
| `doi` | Bare DOI (`10.xxxx/...`), only where an official record shows it |
| `official_url` | The publisher, journal, agency or author page actually cited |
| `used_in` | `reading-list`, `course-catalog` and course codes `Y1-01` to `Y2-04` and `Y3-01` to `Y3-03`, separated by semicolons |
| `version_or_effective` | Revision, effective date or edition for anything that can change under the same citation; required for regulatory rows |
| `last_verified` | Date of the last check of this row, whatever its result |
| `status` | `verified`, `needs-check`, `outdated` or `broken` (see below) |
| `notes` | Evidence for the status, discrepancies, and candidate replacements |

### Status rules

- **verified**: the official record was checked on `last_verified` and matches the metadata. A row is marked verified only where the repository already recorded a verification date (the reading list's 2026-11-22 bibliographic check, used for 20 rows not rechecked since) or where the page was fetched and read in the 2026-12-25 check. Where the fetch tool returned a stored copy, `last_verified` is that copy's retrieval date, not the day of the request.
- **needs-check**: not yet confirmed on an official record, or the check was inconclusive (blocked, unreadable). Not evidence that anything is wrong.
- **outdated**: the source still exists, but the cited address, name, edition or rule has been superseded.
- **broken**: the cited address does not lead to the source.

Broken and outdated sources are **flagged, not silently replaced**. The notes give any candidate replacement; the citation in the reading list or course README changes only in a reviewed edit that also updates the row.

## Course pages and syllabi

`course-catalog.csv` keeps two separate facts for every university course page: whether the official page itself was found and checked (`page_status`, `page_last_verified`) and whether a syllabus is available (`syllabus_status`: `not-located`, `linked` from the official page but not reviewed, or `reviewed`). A catalog description or lecture outline is not a syllabus. As of the last check, the four Purdue, CMU and Stanford pages in the [course reference catalog](course-catalog.md), plus Stanford ECON 256, have no syllabus located; the three MIT OpenCourseWare courses link a syllabus page that has not been reviewed. Offering information is recorded as evidence, never as a promise of a future section.

## What the checker enforces

`python scripts/check_sources.py` (standard library, offline) fails on:

- a header that differs from the schema, a missing required field, an unknown area, type, status or `used_in` code;
- an id that is malformed or duplicated;
- a `last_verified` that is not an ISO date (YYYY-MM-DD) or lies in the future; a book, article, chapter, report, order or manual without a four-digit year;
- a DOI that is not bare `10.<registrant>/<suffix>`, an address that is not https, or a row with neither unless it is `needs-check`;
- a regulatory row (area `regulation`, or type regulation, order, tariff or manual) without `version_or_effective`;
- a broken, outdated or needs-check row with no notes;
- a catalog row whose `source_id` is not a registry course page, whose address differs from the registry, or whose syllabus status and syllabus address disagree; a registry course page with no catalog row;
- any web address or DOI in [`reading-list.md`](reading-list.md) without a registry row (trailing slashes and `doi.org` links are matched).

Addresses in the core-text sections of the Year 1 to Year 3 course READMEs are compared with the registry as warnings, so that a course edit elsewhere does not block an unrelated pull request; `--strict-courses` makes them errors. The checker's own unit tests are in `scripts/test_check_sources.py`.

## Link audit

`python scripts/check_sources.py --check-links --report link-report.md` requests every official address, DOI and syllabus address once and writes a Markdown table of what failed. It never edits the registry. The workflow runs it on the 3rd of each month (and on manual dispatch) as a separate, non-blocking job with `continue-on-error`, and keeps the report as a build artifact. A flagged address is a prompt to look: sites that block automated requests, rate limits and outages fail the same way as a dead link. Record the outcome in `status` and `notes`.

## Adding or updating a source

1. Find the publisher, journal, agency or author record and read it. Do not add a source you have not checked.
2. Add or update the row: metadata as the record shows it, the bare DOI if shown, the address you cite, `used_in`, a version or effective date for anything time-sensitive, today's date and a status.
3. If a check fails, change the status and explain in `notes`; leave the citation in place until a reviewed edit replaces it.
4. Run `python scripts/check_sources.py` and `python -m unittest discover -s scripts -p "test_*.py"`.
