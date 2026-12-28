"""Compare two coders: python3 -I scripts/agreement.py DIR_A DIR_B. Only ids present in both are compared."""
import json, pathlib, sys
A, B = ({f.stem: json.loads(f.read_text()) for f in pathlib.Path(d).glob("*.json")} for d in sys.argv[1:3])
ids = sorted(A.keys() & B.keys())
both = [i for i in ids if A[i]["eligible"] and B[i]["eligible"]]
def kappa(x, y):
    n = len(x); po = sum(a == b for a, b in zip(x, y)) / n
    pe = sum((x.count(v) / n) * (y.count(v) / n) for v in set(x) | set(y))
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")
print("reports", len(ids), "eligibility disagreements", [i for i in ids if A[i]["eligible"] != B[i]["eligible"]])
for k in ("trigger", "detected_by", "recovery_worsened"):
    p, c = kappa([A[i][k] for i in both], [B[i][k] for i in both])
    print(f"{k:20} agree {p:.0%} kappa {c:.2f}", [(i, A[i][k], B[i][k]) for i in both if A[i][k] != B[i][k]])
S = lambda R, i: {s["label"] for s in R[i]["safeguards"]}
labs = sorted(set().union(*(S(R, i) for R in (A, B) for i in both)))
X = [l in S(A, i) for i in both for l in labs]; Y = [l in S(B, i) for i in both for l in labs]
print("safeguards overall agree %.0f%% kappa %.2f" % (100 * kappa(X, Y)[0], kappa(X, Y)[1]))
for l in labs:
    a, b = {i for i in both if l in S(A, i)}, {i for i in both if l in S(B, i)}
    print(f"  {l:20} A {len(a)} B {len(b)} both {len(a & b)} only_A {sorted(a - b)} only_B {sorted(b - a)}")
