"""Validate extractions: python3 -I scripts/check.py EXTRACT_DIR CORPUS_DIR. Exits 1 on any problem."""
import json, pathlib, re, sys
ex, corpus = map(pathlib.Path, sys.argv[1:3])
TRIG = set("code_deploy config_change manual_operation load infra_failure third_party limit_or_expiry attack unclear".split())
SAFE = set("staged_rollout validation last_known_good fast_undo overload_control isolation recovery_dependency headroom_alert detection destructive_guard failover_tested realistic_test".split())
def norm(s):
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-"}))
    return re.sub(r"\s+", " ", s).strip().lower()
bad = n = q = 0
def err(i, m):
    global bad; bad += 1; print(f"{i}: {m}")
for f in sorted(ex.glob("*.json")):
    n += 1; i = f.stem
    try: r = json.loads(f.read_text())
    except Exception as x: err(i, f"bad json {x}"); continue
    if r.get("id") != i: err(i, "id mismatch")
    if r.get("eligible") is False:
        if not r.get("ineligible_reason"): err(i, "no ineligible_reason")
        continue
    if r.get("eligible") is not True: err(i, "eligible must be true/false"); continue
    text = norm((corpus / f"{i}.txt").read_text())
    if r.get("trigger") not in TRIG: err(i, f"trigger {r.get('trigger')}")
    if r.get("detected_by") not in {"automated", "staff", "customers", "unstated"}: err(i, "detected_by")
    if not isinstance(r.get("recovery_worsened"), bool): err(i, "recovery_worsened")
    if r.get("minutes") is not None and not isinstance(r["minutes"], (int, float)): err(i, "minutes")
    quotes = [("recovery", r.get("recovery_quote"))] if r.get("recovery_worsened") else []
    labels = [s.get("label") for s in r.get("safeguards", [])]
    if len(labels) != len(set(labels)): err(i, "duplicate label")
    for s in r.get("safeguards", []):
        if s.get("label") not in SAFE: err(i, f"label {s.get('label')}")
        if s.get("basis") not in {"missing", "added"}: err(i, f"basis {s.get('basis')}")
        quotes.append((s.get("label"), s.get("quote")))
    for lab, s in quotes:
        q += 1
        if not s or not 6 <= len(s.split()) <= 40: err(i, f"{lab}: quote length")
        elif norm(s) not in text: err(i, f"{lab}: quote not in text: {s[:80]}")
print(f"files={n} quotes={q} problems={bad}")
sys.exit(bool(bad))
