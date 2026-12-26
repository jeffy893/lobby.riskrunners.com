"""Stage 3: constrained scenario ensembles (base / bull / bear) with named pathways.

Pathway split is a transparent heuristic (softmax of coded features), NOT a fitted model. The institutionalization
probability itself comes from the Weibull model under feature perturbations.
"""
import numpy as np

from . import survival

PATHS = ["Co-opted by incumbents", "Litigation-led", "Fractures into sectarianism", "Federalizes via states"]


def pathway_split(f, l, sh, e, h):
    logits = np.array([2.0 * e - 0.5, 2.2 * l, 2.0 * h + 1.2 * (1 - f), 2.4 * sh])
    z = np.exp(logits - logits.max())
    return z / z.sum()


def run(rows, theta, horizon=2.0):
    """rows: list of dicts with f,l,sh,e,h,shock."""
    out = []
    for r in rows:
        res = {}
        for name, df, dsh in (("base", 0.0, 0.0), ("bull", 0.15, 0.2), ("bear", -0.15, -0.2)):
            f = float(np.clip(r["f"] + df, 0, 1))
            shock = float(np.clip(r["shock"] + dsh, 0, 1))
            x = np.array([[f, r["l"], r["e"], r["h"], shock]])
            p = float(survival.prob_by(theta, x, horizon)[0])
            split = pathway_split(f, r["l"], r["sh"], r["e"], r["h"])
            res[name] = {"p_institutionalize": round(p, 3),
                         "pathways": {k: round(float(p * s), 3) for k, s in zip(PATHS, split)}}
        out.append(res)
    return out
