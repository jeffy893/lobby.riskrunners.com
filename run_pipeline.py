#!/usr/bin/env python3
"""One-shot pipeline: ontology -> survival/Hawkes/network -> scenarios + ABM -> static HTML dashboard."""
import json
import os
import sys
import time

import numpy as np

from pipeline import config, llm, ontology, survival, hawkes, network, scenarios, abm, compliance, publish, hypotheses
from pipeline import seed_data as sd


def log(msg):
    print("[%5.1fs] %s" % (time.time() - T0, msg), flush=True)


def salience_series(trend, seed):
    rng = np.random.RandomState(seed)
    q = np.arange(8)
    s = 40 + 22 * trend * (q - 3.5) / 3.5 + rng.normal(0, 3, 8)
    return [round(float(max(1, v)), 1) for v in s]


def velocity(series):
    q = np.arange(len(series))
    slope = np.polyfit(q, series, 1)[0]
    return round(float(slope / np.mean(series) * 100), 1)  # % of mean attention per quarter


def counter_hypotheses(e, p):
    prompt = ("A political-risk analyst forecasts a %d%% chance that the movement below forms a durable institution "
             "(NGO, litigation shop, ballot coalition or enacted state law) within 24 months.\n"
             "Movement: %s (%s; states: %s)\nDescription: %s\n"
             "Give exactly two short, concrete counter-hypotheses explaining why this forecast could be wrong. "
             "Do not invent named people, dollar figures or statistics. "
             "Answer ONLY with JSON: {\"counter_hypotheses\": [\"...\", \"...\"]}") % (
        round(p * 100), e[1], e[2], ", ".join(e[3]), e[12])
    d = llm.parse_json(llm.ask(prompt, 300))
    if isinstance(d, dict) and isinstance(d.get("counter_hypotheses"), list):
        return [str(x) for x in d["counter_hypotheses"][:2]]
    return ["(LLM unavailable: no counter-hypotheses generated)"]


def main():
    os.makedirs(config.OUT, exist_ok=True)
    log("Stage 1a: ontology + entity resolution (Bedrock model %s)" % config.MODEL_ID)
    nodes, edges, onto_val = ontology.build_graph()
    log("  graph: %d nodes, %d edges, %s" % (len(nodes), len(edges), onto_val))
    log("Stage 1b: offshoot classifier")
    kinds, kind_val = ontology.classify_offshoots()
    log("  %s" % kind_val)

    log("Stage 2a: survival model")
    EX = np.array([[e[5], e[6], e[8], e[9], e[10]] for e in sd.E], float)  # funding, legal, elite, control, shock
    sv = survival.run(EX, horizon=2.0)
    log("  Brier %.3f vs climatology %.3f (n=%d)" % (sv["validation"]["brier"], sv["validation"]["brier_climatology"],
                                                    sv["validation"]["n"]))
    log("Stage 2b: Hawkes processes")
    hk = hawkes.run()
    for lane, r in hk.items():
        log("  %s: branching=%.2f half-life=%.2fy" % (lane, r["branching"], r["half_life_years"]))
    log("Stage 2c: bipartite network projection")
    net = network.run()

    log("Stage 3: scenarios")
    rows_in = [{"f": e[5], "l": e[6], "sh": e[7], "e": e[8], "h": e[9], "shock": e[10]} for e in sd.E]
    scen = scenarios.run(rows_in, sv["theta"])

    # historical standardised features for precedent analogues
    HX, hist_ids = sv["hist_X"], sv["hist_ids"]
    sd_ = HX.std(axis=0) + 1e-9
    hist_by_id = {m[0]: m for m in sd.H}

    forecast = []
    for i, e in enumerate(sd.E):
        eid = e[0]
        series = salience_series(e[11], config.SEED + i)
        readiness = round(float(np.mean([e[5], e[6], e[7], e[8]])) * 100)
        d = np.sqrt((((HX - EX[i]) / sd_) ** 2).sum(axis=1))
        near = np.argsort(d)[:3]
        analogues = []
        for j in near:
            m = hist_by_id[hist_ids[j]]
            analogues.append({"name": m[1], "vehicle": m[5] or "none (dead end)", "years_to_outcome":
                              round(float(max(0.25, (m[3] if m[3] is not None else m[4]) - m[2])), 1),
                              "distance": round(float(d[j]), 2)})
        contrib = sv["contrib"][i]
        tot = float(np.abs(contrib).sum()) or 1.0
        attribution = [{"feature": f, "share": round(float(c) / tot, 3), "raw": round(float(c), 3)}
                       for f, c in zip(survival.FEATS, contrib)]
        p = float(sv["p"][i])
        lane_h = hk[e[2]]
        forecast.append({
            "id": eid, "name": e[1], "lane": e[2], "states": e[3], "lean": e[4], "desc": e[12],
            "features": dict(zip(["funding", "legal_talent", "state_house", "elite_bridge", "high_control", "shock_exposure"],
                                 [e[5], e[6], e[7], e[8], e[9], e[10]])),
            "attention_series": series, "salience_velocity": velocity(series),
            "institutional_readiness": readiness,
            "p24": round(p, 3), "p24_lo": round(float(sv["lo"][i]), 3), "p24_hi": round(float(sv["hi"][i]), 3),
            "attribution": attribution,
            "bridge_score": net[eid]["bridge_score"], "network": net[eid],
            "counter_movement_volatility": round(lane_h["branching"], 2),
            "scenarios": scen[i],
            "predicted_form": kinds.get(eid, {}).get("pred"),
            "precedents": analogues,
            "counter_hypotheses": counter_hypotheses(e, p),
        })
    log("LLM stats: %s" % llm.stats)

    log("Stage 3b: agent-based model (Rebellion port)")
    sims = abm.run(seeds=3, ticks=100)
    for s in sims:
        log("  %s: peak active %.1f" % (s["name"], s["peak_active"]))

    comp = compliance.run()
    log("Hypothesis H1 (white-identity advocacy organization)")
    hyp = hypotheses.run(sv["theta"], forecast)
    log("  P24: " + ", ".join("%s=%.2f" % (v["id"], v["p24"]) for v in hyp["vehicles"]))

    results = {
        "meta": {"generated": time.strftime("%Y-%m-%d %H:%M"), "llm_model": config.MODEL_ID, "llm_provider": "Amazon Bedrock",
                 "llm_stats": llm.stats, "n_forecast": len(forecast), "poc": True},
        "graph": {"nodes": list(nodes.values()), "edges": edges},
        "ontology_validation": onto_val, "offshoot_validation": kind_val,
        "historical_kinds": {m[0]: {"curated": m[6], "pred": kinds.get(m[0], {}).get("pred")} for m in sd.H},
        "passages": [{"id": p[0], "text": p[1], "artifact": p[2]} for p in sd.PASSAGES],
        "forecast": forecast,
        "model": {"features": survival.FEATS, "theta": [float(v) for v in sv["theta"]], "beta": [round(float(b), 3) for b in sv["beta"]], "weibull_shape": round(sv["shape"], 2),
                  "validation": sv["validation"]},
        "hawkes": hk, "abm": sims, "compliance": comp, "hypotheses": [hyp],
        "historical": [{"id": m[0], "name": m[1], "start": m[2], "event": m[3], "end": m[4], "vehicle": m[5], "kind": m[6]}
                       for m in sd.H],
    }
    json.dump(results, open(os.path.join(config.OUT, "results.json"), "w"), indent=1)
    log("Last step: publish (render + footer + sync); rerun alone with: python3 -m pipeline.publish")
    publish.publish(results)


if __name__ == "__main__":
    T0 = time.time()
    sys.exit(main())
