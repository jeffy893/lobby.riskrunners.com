"""Stage 2c: bipartite network projection (movements x board/funder/counsel clusters).

SYNTHETIC: actor clusters are anonymised placeholders ("Funder-L1", ...) generated with a seeded RNG, because the
POC does not ingest real IRS 990 / LDA board data and must never expose private individuals.
"""
import numpy as np
import networkx as nx
from networkx.algorithms import bipartite

from . import config, seed_data as sd

ACTORS = [("Funder-L1", "L"), ("Funder-L2", "L"), ("Counsel-L1", "L"), ("Board-L1", "L"),
          ("Funder-R1", "R"), ("Funder-R2", "R"), ("Counsel-R1", "R"), ("Board-R1", "R"),
          ("Funder-B1", "B"), ("Funder-B2", "B"), ("Counsel-B1", "B"), ("Board-B1", "B")]


def run():
    rng = np.random.RandomState(config.SEED)
    G = nx.Graph()
    movs = [e[0] for e in sd.E]
    G.add_nodes_from(movs, bipartite=0)
    G.add_nodes_from([a for a, _ in ACTORS], bipartite=1)
    lean = {e[0]: e[4] for e in sd.E}
    for e in sd.E:
        mid, lane, ln, elite = e[0], e[2], e[4], e[8]
        for a, al in ACTORS:
            base = 0.55 if al == ln else (0.25 if al == "B" or ln == "B" else 0.05)
            if rng.rand() < base * (0.4 + elite):
                G.add_edge(mid, a, weight=1)
    projection = bipartite.weighted_projected_graph(G, movs)
    res = {}
    for e in sd.E:
        mid = e[0]
        nbrs = projection[mid] if mid in projection else {}
        tot = sum(d["weight"] for d in nbrs.values())
        cross = sum(d["weight"] for n, d in nbrs.items() if lean[n] != lean[mid] or lean[mid] == "B")
        res[mid] = {"bridge_score": round(cross / tot, 2) if tot else 0.0,
                    "shared_actor_links": int(tot), "degree_centrality": round(
                        len(list(nbrs)) / max(1, len(movs) - 1), 2),
                    "top_neighbors": [n for n, _ in sorted(nbrs.items(), key=lambda kv: -kv[1]["weight"])[:3]]}
    return res
