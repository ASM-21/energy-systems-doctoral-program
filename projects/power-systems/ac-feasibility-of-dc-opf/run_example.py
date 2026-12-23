"""Smoke run: reproduce the default case and write it to outputs/."""
import json
import pathlib

from ac_check import _round, default_case

out = pathlib.Path(__file__).resolve().parent / "outputs"
out.mkdir(exist_ok=True)
result = _round(default_case())
(out / "default_case.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Max branch loading at the DC-OPF dispatch: {result['ac_at_dc_dispatch']['max_loading_pct']}%; "
      f"wrote {out / 'default_case.json'}")
