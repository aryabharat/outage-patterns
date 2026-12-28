"""Count patterns: python3 -I scripts/analyze.py EXTRACT_DIR"""
import collections, json, pathlib, sys
R = [json.loads(f.read_text()) for f in sorted(pathlib.Path(sys.argv[1]).glob("*.json"))]
E = [r for r in R if r["eligible"]]
BIG = ("cloudflare", "google", "amazon", "github")
small = [r for r in E if not r["company"].lower().startswith(BIG)]
S = lambda r: {s["label"] for s in r["safeguards"]}
def table(name, f):
    a, b = (collections.Counter(x for r in g for x in f(r)) for g in (E, small))
    print(f"\n{name:22}{'all':>12}{'without big 4':>18}")
    for k, v in a.most_common(): print(f"{str(k):22}{v:5} {v/len(E):5.0%}{b[k]:11} {b[k]/len(small):5.0%}")
print(f"reports {len(R)} eligible {len(E)} | without big 4: {len(small)} | companies {len({r['company'] for r in E})}")
table("trigger", lambda r: [r["trigger"]])
table("safeguard", S)
table("detected_by", lambda r: [r["detected_by"]])
table("recovery_worsened", lambda r: [r["recovery_worsened"]])
ch = [r for r in E if r["trigger"] in ("code_deploy", "config_change", "manual_operation")]
print(f"\nstarted by people changing something: {len(ch)} ({len(ch)/len(E):.0%})")
print("safeguards among those:", [(k, f"{v/len(ch):.0%}") for k, v in collections.Counter(x for r in ch for x in S(r)).most_common(8)])
p = collections.Counter(tuple(sorted((a, b))) for r in E for a in S(r) for b in S(r) if a < b)
print("pairs:", p.most_common(6))
print("no safeguard label:", sum(not S(r) for r in E), "| mean labels", round(sum(len(S(r)) for r in E) / len(E), 2))
