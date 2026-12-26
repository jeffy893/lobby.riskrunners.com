"""Stage 1: ontology + entity resolution (LLM + human-in-the-loop) and the mutation/offshoot classifier."""
import difflib
import json
import os

from . import config, llm, seed_data as sd

REL_HELP = {
    "spawned": "A gave rise to B (B is a newer movement or organization descending from A)",
    "absorbed": "A took in B's members, platform or organizations",
    "split_from": "A broke away from B",
    "institutionalized_as": "movement A became organization or law B",
    "martyred_via": "movement A was mythologized around event B",
    "counter_mobilized": "A organized in reaction against B",
}


def build_nodes():
    nodes = {}
    for m in sd.H:
        mid, name, start, ev, end, veh, kind = m[:7]
        nodes[mid] = {"id": mid, "name": name, "type": "movement", "year": start, "kind": kind,
                      "era": config.era_of(start)}
        if veh:
            vid = "v_" + mid
            nodes[vid] = {"id": vid, "name": veh, "type": "institution", "year": ev, "kind": None,
                          "era": config.era_of(ev)}
    for sid, name, year in sd.SHOCKS:
        nodes[sid] = {"id": sid, "name": name, "type": "shock", "year": year, "kind": None,
                      "era": config.era_of(year)}
    return nodes


def resolve(token, nodes):
    """Entity resolution: exact id, exact name, then fuzzy name match."""
    if not isinstance(token, str):
        return None
    t = token.strip()
    if t in nodes:
        return t
    names = {n["name"].lower(): i for i, n in nodes.items()}
    if t.lower() in names:
        return names[t.lower()]
    close = difflib.get_close_matches(t.lower(), list(names), n=1, cutoff=0.82)
    return names[close[0]] if close else None


def type_ok(s, r, t, nodes):
    """Schema constraints: lineage edges link movements; institutionalized_as links a movement to its own vehicle;
    martyred_via links a movement to a shock."""
    ts, tt = nodes[s]["type"], nodes[t]["type"]
    if r == "institutionalized_as":
        return ts == "movement" and t == "v_" + s
    if r == "martyred_via":
        return ts == "movement" and tt == "shock"
    return ts == "movement" and tt == "movement"


def extract_edges(nodes):
    """LLM relation extraction over the seed passages."""
    ents = [i for i, n in nodes.items() if n["type"] != "institution" or True]
    ent_list = "\n".join("- %s: %s" % (i, nodes[i]["name"]) for i in ents)
    rel_list = "\n".join("- %s: %s" % (k, v) for k, v in REL_HELP.items())
    out, unresolved = [], []
    for pid, text, art in sd.PASSAGES:
        prompt = ("You extract lineage relations between American political movements and organizations.\n"
                  "Allowed entities (id: name):\n%s\n\nAllowed relations:\n%s\n\n"
                  "Passage:\n\"\"\"%s\"\"\"\n\n"
                  "Return ONLY a JSON array of objects {\"src\":id,\"rel\":relation,\"dst\":id,\"confidence\":0-1}. "
                  "Use only entity ids from the list and only relations explicitly supported by the passage. "
                  "Direction: 'src rel dst'. For 'institutionalized_as' dst must be an institution id starting with v_."
                  ) % (ent_list, rel_list, text)
        data = llm.parse_json(llm.ask(prompt, 900))
        if not isinstance(data, list):
            continue
        for d in data:
            if not isinstance(d, dict):
                continue
            s, r, t = resolve(d.get("src"), nodes), d.get("rel"), resolve(d.get("dst"), nodes)
            if s is None or t is None or r not in config.REL_TYPES or s == t or not type_ok(s, r, t, nodes):
                unresolved.append({"passage": pid, "raw": d})
                continue
            try:
                conf = float(d.get("confidence", 0.5))
            except Exception:
                conf = 0.5
            out.append({"src": s, "rel": r, "dst": t, "confidence": max(0.0, min(1.0, conf)), "passage": pid})
    return out, unresolved


def build_graph():
    nodes = build_nodes()
    curated = {}
    for s, r, t, c, ev in sd.EDGES:
        curated[(s, r, t)] = {"src": s, "rel": r, "dst": t, "confidence": c, "evidence": ev,
                              "status": "curated", "sources": ["analyst"]}
    for m in sd.H:
        if m[5]:
            k = (m[0], "institutionalized_as", "v_" + m[0])
            curated[k] = {"src": k[0], "rel": k[1], "dst": k[2], "confidence": 0.9, "evidence": [],
                          "status": "curated", "sources": ["analyst"]}

    llm_edges, unresolved = extract_edges(nodes)
    llm_keys = {}
    for e in llm_edges:
        llm_keys.setdefault((e["src"], e["rel"], e["dst"]), []).append(e)

    # Reconcile
    edges = {}
    for k, e in curated.items():
        e = dict(e)
        if k in llm_keys:
            e["status"] = "llm_confirmed"
            e["sources"].append("llm")
            e["evidence"] = sorted(set(e["evidence"] + [x["passage"] for x in llm_keys[k]]))
            e["llm_confidence"] = round(max(x["confidence"] for x in llm_keys[k]), 2)
        edges[k] = e
    for k, lst in llm_keys.items():
        if k not in edges:
            edges[k] = {"src": k[0], "rel": k[1], "dst": k[2],
                        "confidence": round(sum(x["confidence"] for x in lst) / len(lst), 2),
                        "evidence": sorted(set(x["passage"] for x in lst)), "status": "pending_review",
                        "sources": ["llm"]}

    # Human-in-the-loop: apply decisions file (review/decisions.json) if present.
    decisions = {}
    if os.path.exists(config.REVIEW):
        decisions = json.load(open(config.REVIEW))
    for k, e in list(edges.items()):
        key = "%s|%s|%s" % k
        d = decisions.get(key)
        if d == "accept":
            e["status"] = "human_accepted"
        elif d == "reject":
            e["status"] = "human_rejected"
    # Write the review queue so a human can fill in decisions
    queue = {"%s|%s|%s" % k: "" for k, e in edges.items() if e["status"] == "pending_review"}
    queue.update({k: v for k, v in decisions.items() if v})
    json.dump(queue, open(config.REVIEW, "w"), indent=1)

    # Validation of the LLM against curated edges that have passage evidence
    ev_curated = {k for k, e in curated.items() if e["evidence"]}
    ev_passages = {p for k in ev_curated for p in curated[k]["evidence"]}
    llm_in_scope = {k for k, lst in llm_keys.items() if any(x["passage"] in ev_passages for x in lst)}
    tp = len(ev_curated & set(llm_keys))
    precision = tp / max(1, len(llm_in_scope))
    recall = tp / max(1, len(ev_curated))
    sup = {k: v for k, v in edges.items() if v["status"] != "human_rejected"}
    return nodes, list(sup.values()), {
        "llm_edges_extracted": len(llm_keys), "curated_edges": len(curated), "curated_with_evidence": len(ev_curated),
        "recovered_by_llm": tp, "llm_precision_vs_curated": round(precision, 2),
        "llm_recall_vs_curated": round(recall, 2),
        "pending_review": sum(1 for e in edges.values() if e["status"] == "pending_review"),
        "unresolved_or_invalid": len(unresolved)}


def classify_offshoots():
    """Zero-shot mutation/offshoot classifier on neutral descriptions; compared with curated labels."""
    classes = {
        "institutionalized_ngo": "persistent non-profit, think tank or advocacy organization with staff and budget",
        "electoral_faction": "party, caucus, slate or ballot-measure coalition aimed at winning office or votes",
        "single_issue_litigation": "legal-strategy organization using courts and legal defense as main lever",
        "high_control_deadend": "charismatic, high-control or clandestine group that tends to fracture rather than lobby",
    }
    cls_text = "\n".join("- %s: %s" % kv for kv in classes.items())
    items = [(m[0], m[1], m[12]) for m in sd.H] + [(e[0], e[1], e[12]) for e in sd.E]
    truth = {m[0]: m[6] for m in sd.H}
    res, correct, n = {}, 0, 0
    for iid, name, desc in items:
        p = ("Classify the most likely long-run organizational form of this political movement.\n"
             "Classes:\n%s\n\nMovement: %s\nDescription: %s\n\n"
             "Answer ONLY with JSON: {\"class\": <one class id>, \"confidence\": 0-1}") % (cls_text, name, desc)
        d = llm.parse_json(llm.ask(p, 120))
        c = d.get("class") if isinstance(d, dict) else None
        if c not in classes:
            c = None
        try:
            conf = float(d.get("confidence")) if isinstance(d, dict) else None
        except Exception:
            conf = None
        res[iid] = {"pred": c, "confidence": conf}
        if iid in truth and c:
            n += 1
            correct += int(c == truth[iid])
    return res, {"historical_scored": n, "accuracy_vs_curated": round(correct / max(1, n), 2)}
