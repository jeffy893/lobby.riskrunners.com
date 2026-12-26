"""Logic engine: parse the library, generate Catala, simulate the world 1770-2035, and score relationships.

Semantics (identical in Python, Catala and the dashboard JavaScript):
  for each rule in order: value = false; if when: true; if unless: false; if but_if: true
  a node "fires" when any of its conclusions is true; its conclusions then become claims in the world.

Relationships are derived, not drawn by hand:
  enables   A set (or claimed) a fact that made B's rule true when B emerged
  resolves  A changed a fact that switched B's logic off and B's demand was met (became precedent)
  defeats   A changed a fact that switched B's logic off without meeting B's demand (premise falsified)
"""
import heapq
import math
import re

from . import logic_library as L, seed_data as sd

WEB_ORDER = ["social", "economic", "war", "tech"]
WEB_LABEL = {"social": "Social movements", "economic": "Economic & fiscal", "war": "Wars & security", "tech": "Technology & science"}

# ---------------------------------------------------------------- condition language
_TOK = re.compile(r"\s*(\?|!|&|\||\(|\)|[a-z][a-z0-9_]*)")


def _tokens(s):
    pos, out = 0, []
    s = s.strip()
    while pos < len(s):
        m = _TOK.match(s, pos)
        if not m:
            raise ValueError("bad condition %r at %d" % (s, pos))
        out.append(m.group(1))
        pos = m.end()
    return out


def parse(s):
    toks = _tokens(s)
    i = [0]

    def peek():
        return toks[i[0]] if i[0] < len(toks) else None

    def take():
        i[0] += 1
        return toks[i[0] - 1]

    def expr():
        parts = [term()]
        while peek() == "|":
            take()
            parts.append(term())
        return parts[0] if len(parts) == 1 else ("or", parts)

    def term():
        parts = [factor()]
        while peek() == "&":
            take()
            parts.append(factor())
        return parts[0] if len(parts) == 1 else ("and", parts)

    def factor():
        t = take()
        if t == "!":
            return ("not", factor())
        if t == "(":
            e = expr()
            assert take() == ")", s
            return e
        if t == "?":
            return ("atom", take(), True)
        return ("atom", t, False)

    e = expr()
    assert peek() is None, "trailing tokens in %r" % s
    return e


def ev(a, env, contested=True):
    k = a[0]
    if k == "atom":
        return bool(env.get(a[1], False)) and (contested or not a[2])
    if k == "not":
        return not ev(a[1], env, contested)
    if k == "and":
        return all(ev(x, env, contested) for x in a[1])
    return any(ev(x, env, contested) for x in a[1])


def atoms_of(a, acc=None):
    acc = [] if acc is None else acc
    if a[0] == "atom":
        if a[1] not in [x[0] for x in acc]:
            acc.append((a[1], a[2]))
    elif a[0] == "not":
        atoms_of(a[1], acc)
    else:
        for x in a[1]:
            atoms_of(x, acc)
    return acc


def support(a, env, contested=True):
    """Atoms whose current values make a true expression true."""
    k = a[0]
    if k == "atom":
        return [a[1]] if ev(a, env, contested) else []
    if k == "not":
        inner = a[1]
        return [x for x, _ in atoms_of(inner)] if ev(a, env, contested) else []
    if k == "and":
        return sum((support(x, env, contested) for x in a[1]), []) if ev(a, env, contested) else []
    return sum((support(x, env, contested) for x in a[1] if ev(x, env, contested)), [])


def literals(a, neg=False, acc=None):
    """(atom, value the expression wants, contested) for every atom."""
    acc = [] if acc is None else acc
    if a[0] == "atom":
        acc.append((a[1], not neg, a[2]))
    elif a[0] == "not":
        literals(a[1], not neg, acc)
    else:
        for x in a[1]:
            literals(x, neg, acc)
    return acc


def to_catala(a):
    k = a[0]
    if k == "atom":
        return "(include_contested and %s)" % a[1] if a[2] else a[1]
    if k == "not":
        return "not (%s)" % to_catala(a[1])
    return "(" + (" and " if k == "and" else " or ").join(to_catala(x) for x in a[1]) + ")"


def to_text(a):
    k = a[0]
    if k == "atom":
        return ("?" if a[2] else "") + a[1]
    if k == "not":
        return "not " + to_text(a[1])
    return "(" + (" and " if k == "and" else " or ").join(to_text(x) for x in a[1]) + ")"


# ---------------------------------------------------------------- nodes
def _hist_names():
    return {m[0]: m[1] for m in sd.H}, {e[0]: e[1] for e in sd.E}


def load_nodes(include_predictions=True):
    hn, en = _hist_names()
    nodes = []
    raw = list(L.NODES)
    if include_predictions:
        for p in L.PREDICTIONS:
            raw.append(dict(id=p["id"], web=p["web"], year=p["year"], tenet=p["tenet"], rules=p["rules"],
                            effects=p.get("effects", {}), name=p["name"], kind="prediction", demands={}, sources=[]))
    for n in raw:
        n = dict(n)
        n["name"] = n.get("name") or hn.get(n["id"]) or en.get(n["id"]) or n["id"]
        n["kind"] = n.get("kind") or {"social": "movement", "economic": "decision", "war": "war", "tech": "technology"}[n["web"]]
        rules = []
        for r in n["rules"]:
            r = tuple(r) + (None,) * (4 - len(r))
            rules.append(dict(concl=r[0], when=r[1], unless=r[2], but_if=r[3],
                              when_ast=parse(r[1]), unless_ast=parse(r[2]) if r[2] else None,
                              but_if_ast=parse(r[3]) if r[3] else None))
        n["rules"] = rules
        concls = [r["concl"] for r in rules]
        inputs = []
        for r in rules:
            for key in ("when_ast", "unless_ast", "but_if_ast"):
                if r[key] is not None:
                    for a, c in atoms_of(r[key]):
                        if a not in concls and a not in [x[0] for x in inputs]:
                            inputs.append((a, c))
        n["inputs"] = [a for a, _ in inputs]
        n["contested"] = any(c for _, c in inputs)
        n["conclusions"] = concls
        nodes.append(n)
    ids = [n["id"] for n in nodes]
    assert len(ids) == len(set(ids)), "duplicate node ids"
    return nodes


def eval_node(n, env, contested=True):
    local = dict(env)
    out, trace = {}, {}
    for r in n["rules"]:
        v, why = False, "base"
        if ev(r["when_ast"], local, contested):
            v, why = True, "when"
        if r["unless_ast"] is not None and ev(r["unless_ast"], local, contested):
            v, why = False, "unless"
        if r["but_if_ast"] is not None and ev(r["but_if_ast"], local, contested):
            v, why = True, "but_if"
        out[r["concl"]] = v
        trace[r["concl"]] = why
        local[r["concl"]] = v
    return out, trace


# ---------------------------------------------------------------- simulation
def simulate(nodes, contested=True):
    env = {a: True for a in L.INITIAL}
    setter = {a: "initial" for a in L.INITIAL}
    token = {}
    events = []  # (time, priority, seq, kind, payload)
    seq = 0
    for n in nodes:
        if n["kind"] in ("prediction", "emerging"):
            events.append((n["year"], 1, seq, "node", n))
            seq += 1
            continue
        events.append((n["year"], 1, seq, "node", n))
        seq += 1
        for atom, spec in n["effects"].items():
            val, dur, at = (spec, None, None) if isinstance(spec, bool) else (tuple(spec) + (None, None))[:3]
            events.append((at if at is not None else n["year"] + 1e-4, 0, seq, "set", (atom, val, dur, n["id"])))
            seq += 1
    heapq.heapify(events)

    by_id = {n["id"]: n for n in nodes}
    record = {n["id"]: {"fired": None, "status": [], "providers": {}, "inputs_at_emergence": None, "trace": None,
                        "out": None} for n in nodes}
    edges = {}
    watch = {}  # node id -> currently active bool (only nodes already evaluated)
    snapshots = {}
    year_cursor = [L.START]

    def snap_until(t):
        while year_cursor[0] <= min(int(math.floor(t)), L.END):
            snapshots[year_cursor[0]] = dict(env)
            year_cursor[0] += 1

    def add_edge(src, dst, kind, atom, t):
        if src in (None, "initial") or src == dst:
            return
        k = (src, dst, kind)
        e = edges.setdefault(k, {"src": src, "dst": dst, "kind": kind, "atoms": [], "year": t})
        if atom not in e["atoms"]:
            e["atoms"].append(atom)

    def recheck(atom, t, src):
        for nid, active in list(watch.items()):
            n = by_id[nid]
            if atom not in n["inputs"]:
                continue
            out, _ = eval_node(n, env, contested)
            now = any(out.values())
            if active and not now:
                won = bool(n["demands"]) and all(bool(env.get(a, False)) == v for a, v in n["demands"].items())
                kind = "resolves" if won else "defeats"
                record[nid]["status"].append({"year": round(t, 2), "status": "won, became precedent" if won else "premise falsified",
                                              "cause": src, "atom": atom})
                add_edge(src, nid, kind, atom, t)
                watch[nid] = False
            elif not active and now:
                record[nid]["status"].append({"year": round(t, 2), "status": "reactivated", "cause": src, "atom": atom})
                add_edge(src, nid, "enables", atom, t)
                watch[nid] = True

    while events:
        t, _, _, kind, payload = heapq.heappop(events)
        snap_until(t)
        if kind == "set" or kind == "revert":
            atom, val, dur, src = payload[:4]
            if kind == "revert":
                if token.get(atom) != payload[4]:
                    continue
            changed = bool(env.get(atom, False)) != val
            env[atom] = val
            setter[atom] = src
            if kind == "set":
                token[atom] = (src, t)
                if dur is not None:
                    seq += 1
                    heapq.heappush(events, (t + dur, 0, seq, "revert", (atom, not val, None, src, (src, t))))
            if changed:
                recheck(atom, t, src)
            continue
        n = payload
        out, trace = eval_node(n, env, contested)
        fired = any(out.values())
        rec = record[n["id"]]
        rec["fired"] = fired
        rec["out"] = out
        rec["trace"] = trace
        rec["inputs_at_emergence"] = {a: bool(env.get(a, False)) for a in n["inputs"]}
        local = dict(env)
        for r in n["rules"]:
            if out[r["concl"]]:
                for a in support(r["when_ast"], local, contested):
                    if a in n["conclusions"]:
                        continue
                    prov = setter.get(a)
                    rec["providers"].setdefault(a, prov)
                    if n["kind"] != "prediction":
                        add_edge(prov, n["id"], "enables", a, t)
            local[r["concl"]] = out[r["concl"]]
        if n["kind"] == "prediction":
            continue
        watch[n["id"]] = fired
        if fired:
            for c, v in out.items():
                if v and not env.get(c):
                    env[c] = True
                    setter[c] = n["id"]
                    recheck(c, t, n["id"])
                elif v:
                    setter.setdefault(c, n["id"])
    snap_until(L.END + 1)
    return {"record": record, "edges": list(edges.values()), "snapshots": snapshots, "final": dict(env), "setter": dict(setter)}


# ---------------------------------------------------------------- analysis
def analyse(nodes, sim):
    by_id = {n["id"]: n for n in nodes}
    real = [n for n in nodes if n["kind"] != "prediction"]
    rec = sim["record"]
    snaps = sim["snapshots"]
    fired = [n for n in real if rec[n["id"]]["fired"]]
    # timing specificity: did the logic also fire 20 years before the node appeared?
    timed = []
    for n in fired:
        y0 = int(math.floor(n["year"] - 20))
        if y0 < L.START or n["kind"] == "emerging":
            continue
        out, _ = eval_node(n, snaps[y0])
        timed.append(not any(out.values()))
    # out-degree and two-hop reach
    succ = {}
    for e in sim["edges"]:
        succ.setdefault(e["src"], set()).add(e["dst"])
    scores = {}
    for n in real:
        d1 = succ.get(n["id"], set())
        d2 = set()
        for x in d1:
            d2 |= succ.get(x, set())
        d2 -= d1 | {n["id"]}
        cross = sum(1 for x in d1 if by_id[x]["web"] != n["web"])
        scores[n["id"]] = {"direct": len(d1), "two_hop": len(d2), "cross_web": cross,
                           "score": round(len(d1) + 0.5 * len(d2) + 0.5 * cross, 2)}
    # web-to-web influence
    matrix = {a: {b: 0 for b in WEB_ORDER} for a in WEB_ORDER}
    for e in sim["edges"]:
        matrix[by_id[e["src"]]["web"]][by_id[e["dst"]]["web"]] += 1
    # agreement with the curated lineage graph (movement pairs, allowing one law/event node in between)
    hist_ids = {m[0] for m in sd.H}
    curated = {frozenset((s, t)) for s, _, t, _, _ in sd.EDGES if s in hist_ids and t in hist_ids and s != t}
    direct = {}
    for e in sim["edges"]:
        direct.setdefault(e["src"], set()).add(e["dst"])
    logic_pairs = set()
    for s in hist_ids:
        for t in direct.get(s, ()):
            if t in hist_ids:
                logic_pairs.add(frozenset((s, t)))
            elif by_id.get(t, {}).get("web") == "social":
                for u in direct.get(t, ()):
                    if u in hist_ids and u != s:
                        logic_pairs.add(frozenset((s, u)))
    hit = logic_pairs & curated
    nh = len(hist_ids)
    base = len(curated) / (nh * (nh - 1) / 2)
    prec = len(hit) / max(1, len(logic_pairs))
    # status summary
    won = sum(1 for n in real if any(s["status"].startswith("won") for s in rec[n["id"]]["status"]))
    defeated = sum(1 for n in real if any(s["status"] == "premise falsified" for s in rec[n["id"]]["status"]))
    return {
        "n_nodes": len(real), "n_fired": len(fired), "emergence_fit": round(len(fired) / max(1, len(real)), 3),
        "timing_specificity": round(sum(timed) / max(1, len(timed)), 3), "timing_n": len(timed),
        "n_edges": len(sim["edges"]), "cross_web_edges": sum(1 for e in sim["edges"] if by_id[e["src"]]["web"] != by_id[e["dst"]]["web"]),
        "matrix": matrix, "scores": scores,
        "lineage": {"logic_pairs": len(logic_pairs), "curated_pairs": len(curated), "agree": len(hit),
                    "precision": round(prec, 3), "recall": round(len(hit) / max(1, len(curated)), 3),
                    "random_precision": round(base, 3), "lift": round(prec / base, 1) if base else None,
                    "agreeing": sorted("%s / %s" % tuple(sorted(p)) for p in hit)},
        "n_won": won, "n_defeated": defeated,
    }


def predictions(nodes, sim):
    by_id = {n["id"]: n for n in nodes}
    final = sim["final"]
    out = []
    for p in L.PREDICTIONS:
        n = by_id[p["id"]]
        res, trace = eval_node(n, final)
        prem = []
        for r in n["rules"]:
            for role, key in (("when", "when_ast"), ("unless", "unless_ast"), ("but_if", "but_if_ast")):
                if r[key] is None:
                    continue
                for a, want, c in literals(r[key]):
                    val = bool(final.get(a, False))
                    prov = sim["setter"].get(a)
                    prem.append({"atom": a, "want": want, "value": val, "met": val == want, "role": role,
                                 "contested": c, "provider": prov,
                                 "provider_name": by_id[prov]["name"] if prov in by_id else (prov or "never set")})
        feeds = []
        for eff in p.get("effects", {}):
            for m in nodes:
                if m["id"] != p["id"] and eff in m["inputs"] and m["kind"] in ("prediction", "emerging"):
                    feeds.append({"id": m["id"], "name": m["name"], "atom": eff, "web": m["web"]})
        out.append({"id": p["id"], "web": p["web"], "name": p["name"], "horizon": p["horizon"], "p": p["p"],
                    "tenet": p["tenet"], "why": p["why"], "falsify": p["falsify"], "fires_today": any(res.values()),
                    "trace": trace, "premises": prem, "feeds": feeds})
    return out


# ---------------------------------------------------------------- Catala generation
def scope_name(nid):
    return "N" + "".join(w.capitalize() for w in re.split(r"[_\W]+", nid) if w)


def catala_scope(n):
    lines = ["```catala", "declaration scope %s:" % scope_name(n["id"])]
    for a in n["inputs"]:
        lines.append("  input %s content boolean" % a)
    if n["contested"]:
        lines.append("  input include_contested content boolean")
    for c in n["conclusions"]:
        lines.append("  output %s content boolean" % c)
    lines += ["", "scope %s:" % scope_name(n["id"])]
    for r in n["rules"]:
        c = r["concl"]
        lines += ["  label %s_base" % c, "  definition %s equals false" % c,
                  "  label %s_when" % c, "  exception %s_base" % c,
                  "  definition %s under condition" % c, "    %s" % to_catala(r["when_ast"]), "  consequence equals true"]
        last = "%s_when" % c
        if r["unless_ast"] is not None:
            lines += ["  label %s_unless" % c, "  exception %s" % last, "  definition %s under condition" % c,
                      "    %s" % to_catala(r["unless_ast"]), "  consequence equals false"]
            last = "%s_unless" % c
        if r["but_if_ast"] is not None:
            lines += ["  label %s_but_if" % c, "  exception %s" % last, "  definition %s under condition" % c,
                      "    %s" % to_catala(r["but_if_ast"]), "  consequence equals true"]
    lines.append("```")
    return "\n".join(lines)


def catala_library(nodes):
    parts = ["# Logic library: the predicate calculus of movements, decisions, wars and technologies", "",
             "Generated from pipeline/logic_library.py by pipeline/logic.py. Each scope states one node's core",
             "logic as a rule with exceptions. Inputs are facts about the world; outputs are the conclusions the",
             "node asserts. Hand-authored research encoding, not legal or historical fact. Status: DRAFT.", ""]
    for web in WEB_ORDER:
        parts += ["## %s" % WEB_LABEL[web], ""]
        for n in sorted([x for x in nodes if x["web"] == web], key=lambda x: x["year"]):
            parts += ["### %s (%s)%s" % (n["name"], int(n["year"]), " [prediction]" if n["kind"] == "prediction" else ""), "",
                      n["tenet"], "", catala_scope(n), ""]
    return "\n".join(parts)


# ---------------------------------------------------------------- export for the dashboard
def run():
    nodes = load_nodes()
    sim_on = simulate(nodes, contested=True)
    sim_off = simulate(nodes, contested=False)
    an_on, an_off = analyse(nodes, sim_on), analyse(nodes, sim_off)
    preds = predictions(nodes, sim_on)
    claims = sorted({c for n in nodes for c in n["conclusions"]})
    atoms = list(L.ATOMS) + [c for c in claims if c not in L.ATOMS]
    all_inputs = {a for n in nodes for a in n["inputs"]}
    dangling = sorted(a for a in all_inputs if a not in atoms)
    never_set = sorted(a for a in all_inputs if a not in sim_on["setter"] and a not in claims)
    by_id = {n["id"]: n for n in nodes}
    owner = {}
    for n in nodes:
        for c in n["conclusions"]:
            owner.setdefault(c, n["id"])
    group = {}
    for a in atoms:
        if a in claims:
            group[a] = "claim"
        else:
            src = sim_on["setter"].get(a)
            group[a] = by_id[src]["web"] if src in by_id else "initial"
    snaps = {str(y): "".join("1" if s.get(a) else "0" for a in atoms) for y, s in sim_on["snapshots"].items()}
    export_nodes = []
    for n in nodes:
        r = sim_on["record"][n["id"]]
        export_nodes.append({
            "id": n["id"], "web": n["web"], "kind": n["kind"], "name": n["name"], "year": n["year"], "tenet": n["tenet"],
            "rules": [{"concl": x["concl"], "when": x["when"], "unless": x["unless"], "but_if": x["but_if"]} for x in n["rules"]],
            "inputs": n["inputs"], "conclusions": n["conclusions"], "contested": n["contested"],
            "effects": {a: (v if isinstance(v, bool) else list(v)) for a, v in n["effects"].items()},
            "demands": n["demands"], "fired": r["fired"], "trace": r["trace"], "status": r["status"],
            "providers": r["providers"], "inputs_at_emergence": r["inputs_at_emergence"],
            "score": an_on["scores"].get(n["id"]), "score_off": an_off["scores"].get(n["id"]),
            "catala": catala_scope(n), "scope": scope_name(n["id"]),
        })
    return {
        "webs": [{"id": w, "label": WEB_LABEL[w]} for w in WEB_ORDER],
        "atoms": [{"id": a, "desc": L.ATOMS.get(a, "Claim asserted by " + by_id[owner[a]]["name"] if a in owner else a),
                   "group": group[a]} for a in atoms],
        "snapshots": snaps, "start": L.START, "end": L.END,
        "nodes": export_nodes, "edges": sim_on["edges"], "edges_off": sim_off["edges"],
        "metrics": {k: v for k, v in an_on.items() if k != "scores"},
        "metrics_off": {k: v for k, v in an_off.items() if k != "scores"},
        "predictions": preds, "dangling": dangling, "never_set": never_set,
        "catala_path": "rules/logic_library.catala_en",
    }, nodes, sim_on
