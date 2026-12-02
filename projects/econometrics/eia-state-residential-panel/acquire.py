"""Download and cache EIA state residential retail-sales data (API v2).

Source: U.S. Energy Information Administration, Open Data API v2, route
``electricity/retail-sales`` (annual state totals derived from Form EIA-861
and EIA-861M). Documentation: https://www.eia.gov/opendata/

The API needs a free key from https://www.eia.gov/opendata/register.php. The
key is read from the ``EIA_API_KEY`` environment variable, is never written
to disk, and is redacted from the manifest.

Each response page is cached verbatim as ``data/raw/page_NNN.json`` with a
SHA-256 in ``data/raw/manifest.json``. If the cache already holds pages for
the same request, nothing is downloaded. ``data/raw/`` is git-ignored: the
raw extract is reproducible from the script, not committed.

Usage:
    export EIA_API_KEY=...            # never commit this
    python acquire.py                 # 2001-2023, residential sector
    python acquire.py --refresh       # ignore the cache and download again
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW_DIR = HERE / "data" / "raw"
API_ROUTE = "https://api.eia.gov/v2/electricity/retail-sales/data/"
DATA_FIELDS = ("customers", "price", "revenue", "sales")
PAGE_LENGTH = 5000  # EIA API v2 maximum rows per JSON response


def build_query(start: int, end: int, sector: str, offset: int, api_key: str) -> list[tuple[str, str]]:
    params = [("api_key", api_key), ("frequency", "annual")]
    params += [("data[]", field) for field in DATA_FIELDS]
    params += [
        ("facets[sectorid][]", sector),
        ("start", str(start)),
        ("end", str(end)),
        ("sort[0][column]", "period"),
        ("sort[0][direction]", "asc"),
        ("sort[1][column]", "stateid"),
        ("sort[1][direction]", "asc"),
        ("offset", str(offset)),
        ("length", str(PAGE_LENGTH)),
    ]
    return params


def build_url(start: int, end: int, sector: str, offset: int, api_key: str) -> str:
    return API_ROUTE + "?" + urllib.parse.urlencode(build_query(start, end, sector, offset, api_key))


def redact(url: str) -> str:
    parts = urllib.parse.urlsplit(url)
    query = [(k, "REDACTED" if k == "api_key" else v)
             for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)]
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def request_signature(start: int, end: int, sector: str) -> dict:
    return {"route": API_ROUTE, "frequency": "annual", "data": list(DATA_FIELDS),
            "sectorid": sector, "start": start, "end": end}


def cache_is_current(raw_dir: Path, signature: dict) -> bool:
    manifest = raw_dir / "manifest.json"
    if not manifest.exists():
        return False
    recorded = json.loads(manifest.read_text(encoding="utf-8"))
    if recorded.get("request") != signature:
        return False
    for page in recorded.get("pages", []):
        path = raw_dir / page["file"]
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != page["sha256"]:
            return False
    return bool(recorded.get("pages"))


def fetch(url: str, retries: int = 4, opener=urllib.request.urlopen) -> bytes:
    delay = 2.0
    for attempt in range(1, retries + 1):
        try:
            with opener(url, timeout=60) as response:
                return response.read()
        except OSError:
            if attempt == retries:
                raise
            time.sleep(delay)
            delay *= 2
    raise RuntimeError("unreachable")


def acquire(start: int = 2001, end: int = 2023, sector: str = "RES", raw_dir: Path = RAW_DIR,
            api_key: str | None = None, refresh: bool = False, opener=urllib.request.urlopen) -> Path:
    signature = request_signature(start, end, sector)
    raw_dir.mkdir(parents=True, exist_ok=True)
    if not refresh and cache_is_current(raw_dir, signature):
        print(f"Using cached EIA pages in {raw_dir}")
        return raw_dir
    key = api_key or os.environ.get("EIA_API_KEY")
    if not key:
        raise SystemExit("Set EIA_API_KEY (free key: https://www.eia.gov/opendata/register.php)")

    for old in raw_dir.glob("page_*.json"):
        old.unlink()
    pages, offset, total = [], 0, None
    while total is None or offset < total:
        url = build_url(start, end, sector, offset, key)
        body = fetch(url, opener=opener)
        payload = json.loads(body)
        response = payload.get("response", {})
        total = int(response.get("total", 0))
        n_rows = len(response.get("data", []))
        name = f"page_{len(pages):03d}.json"
        (raw_dir / name).write_bytes(body)
        pages.append({"file": name, "url": redact(url), "offset": offset, "rows": n_rows,
                      "sha256": hashlib.sha256(body).hexdigest(),
                      "api_version": payload.get("apiVersion")})
        if n_rows == 0:
            break
        offset += n_rows

    manifest = {
        "source": "U.S. Energy Information Administration, Open Data API v2, electricity/retail-sales",
        "documentation": "https://www.eia.gov/opendata/",
        "retrieved_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "request": signature,
        "total_rows_reported": total,
        "pages": pages,
    }
    (raw_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Cached {len(pages)} page(s), {sum(p['rows'] for p in pages)} rows, in {raw_dir}")
    return raw_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--start", type=int, default=2001)
    parser.add_argument("--end", type=int, default=2023)
    parser.add_argument("--sector", default="RES")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    acquire(args.start, args.end, args.sector, args.raw_dir, refresh=args.refresh)


if __name__ == "__main__":
    main()
