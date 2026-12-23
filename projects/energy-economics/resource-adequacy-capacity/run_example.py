"""Smoke run: reproduce the default case and write it to outputs/."""
import json
import pathlib

from resource_adequacy import _round, default_case

out = pathlib.Path(__file__).resolve().parent / "outputs"
out.mkdir(exist_ok=True)
result = _round(default_case())
(out / "default_case.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Base LOLE {result['base']['lole_days_per_year']} d/yr; "
      f"{result['target_0p1_days']['added_perfect_mw']} MW perfect capacity reaches 0.1 d/yr; "
      f"wrote {out / 'default_case.json'}")
