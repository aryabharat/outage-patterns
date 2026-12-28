"""Build data/findings.json (no quotes, no report text): python3 -I scripts/publish.py EXTRACT_DIR"""
import collections, json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
src = {r["id"]: r for r in json.loads((root / "data/sources.json").read_text())}
kinds = json.loads((root / "data/recovery_kinds.json").read_text())
kind = {i: k for k in ("action", "surge") for i in kinds[k]}
assert len(kind) == len(kinds["action"]) + len(kinds["surge"]), "id in both kinds"
out, skipped = [], []
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.json")):
    r = json.loads(f.read_text()); s = src[r["id"]]
    if not r["eligible"]:
        skipped.append({"company": s["company"], "url": s["url"], "reason": r["ineligible_reason"]}); continue
    assert r["recovery_worsened"] == (r["id"] in kind), r["id"]
    out.append({"id": r["id"], "company": s["company"], "year": r.get("year"), "url": s["url"], "summary": r["summary"],
                "trigger": r["trigger"], "detected_by": r["detected_by"], "recovery_worsened": r["recovery_worsened"],
                "recovery_kind": kind.get(r["id"]), "safeguards": sorted(x["label"] for x in r["safeguards"])})
for i, s in src.items():
    if s["status"] != "ok": skipped.append({"company": s["company"], "url": s["url"], "reason": "not readable: " + s["status"]})
    elif s["words"] > 12000: skipped.append({"company": s["company"], "url": s["url"], "reason": "over 12,000 words"})
assert len(out) + len(skipped) == len(src), (len(out), len(skipped), len(src))
(root / "data/findings.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
(root / "data/excluded.json").write_text(json.dumps(skipped, indent=1, ensure_ascii=False))
w = [r for r in out if r["recovery_worsened"]]
print("links", len(src), "analysed", len(out), "excluded", len(skipped), "worsened", len(w), collections.Counter(r["recovery_kind"] for r in w))
print("worsened by trigger", {t: f"{sum(r['trigger']==t for r in w)}/{n}" for t, n in collections.Counter(r["trigger"] for r in out).items()})
print("companies in worsened", len({r["company"] for r in w}))
