"""Scores the engine against contracts with known planted risks. Add more samples + expected.json entries to grow the test set."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.analysis import analyze  # noqa: E402
from app.extract import clean  # noqa: E402

expected = json.loads((ROOT / "data" / "expected.json").read_text())
tp = fp = fn = 0
for key, want in expected.items():
    base = analyze(clean((ROOT / "data" / "sample_contracts" / f"{key}.txt").read_text(encoding="utf-8")))
    got = {f["rule_id"] for f in base["findings"] if not f.get("missing")}
    want = set(want)
    tp += len(got & want); fp += len(got - want); fn += len(want - got)
    print(f"{key:36} type={base['ctype']:9} caught {len(got & want)}/{len(want)}  extra={sorted(got - want)}  missed={sorted(want - got)}")
p, r = tp / max(1, tp + fp), tp / max(1, tp + fn)
print(f"\nplanted risks caught: {tp}/{tp + fn} (recall {r:.0%})   false alarms: {fp} (precision {p:.0%})")
