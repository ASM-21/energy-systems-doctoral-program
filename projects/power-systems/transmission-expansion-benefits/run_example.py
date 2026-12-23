"""Smoke run: reproduce the default case and write it to outputs/."""
import json
import pathlib

from transmission_planning import _round, default_case

out = pathlib.Path(__file__).resolve().parent / "outputs"
out.mkdir(exist_ok=True)
result = _round(default_case())
(out / "default_case.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Base benefit-cost ratio {result['base_benefit_cost_ratio']}; wrote {out / 'default_case.json'}")
