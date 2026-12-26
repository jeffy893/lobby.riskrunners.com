"""Quick diagnostics for the logic library: python3 -m tests.check_logic"""
from pipeline import logic

data, nodes, sim = logic.run()
m = data["metrics"]
print("nodes", m["n_nodes"], "fired", m["n_fired"], "fit", m["emergence_fit"], "timing", m["timing_specificity"], m["timing_n"])
print("edges", m["n_edges"], "cross", m["cross_web_edges"], "won", m["n_won"], "defeated", m["n_defeated"])
print("lineage", {k: v for k, v in m["lineage"].items() if k != "agreeing"})
print("dangling", data["dangling"])
print("never set", data["never_set"])
print("NOT FIRED:")
for n in data["nodes"]:
    if n["kind"] != "prediction" and not n["fired"]:
        print("  ", n["id"], n["year"], {a: v for a, v in (n["inputs_at_emergence"] or {}).items()})
print("matrix", m["matrix"])
mo = data["metrics_off"]
print("contested off: edges", mo["n_edges"], "matrix", mo["matrix"])
top = sorted([n for n in data["nodes"] if n["score"]], key=lambda n: -n["score"]["score"])[:15]
for n in top:
    print("  TOP", n["web"], n["name"], n["score"])
for p in data["predictions"]:
    print("PRED", p["id"], p["fires_today"], [(x["role"], x["atom"], x["met"]) for x in p["premises"] if not x["met"]])
