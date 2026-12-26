"""Stage 2b: univariate exponential-kernel Hawkes process per lane (action -> backlash -> copycat contagion)."""
import numpy as np
from scipy.optimize import minimize

from . import seed_data as sd, config


def _nll(params, ts, T):
    mu = np.exp(params[0])
    n = 1 / (1 + np.exp(-params[1]))  # branching ratio in (0,1)
    beta = np.exp(params[2])
    alpha = n * beta
    s = 0.0
    r = 0.0
    prev = None
    ll = 0.0
    for i, t in enumerate(ts):
        if prev is not None:
            r = np.exp(-beta * (t - prev)) * (1 + r)
        lam = mu + alpha * r
        ll += np.log(lam)
        prev = t
    ll -= mu * T
    ll -= np.sum((alpha / beta) * (1 - np.exp(-beta * (T - ts))))
    # weak priors to keep a tiny sample sensible: beta ~ 1/yr (half-life ~0.7yr), branching ~0.4
    prior = 0.5 * ((params[2] - 0.0) / 1.5) ** 2 + 0.5 * ((params[1] + 0.4) / 2.0) ** 2
    return -ll + prior


def intensity(ts, mu, alpha, beta, x):
    past = ts[ts < x]
    return mu + alpha * np.sum(np.exp(-beta * (x - past)))


def fit_lane(events, t0, T):
    ts = np.array(sorted(e[0] for e in events)) - t0
    TT = T - t0
    best = None
    for b0 in (-1.0, 0.0, 1.0):
        for n0 in (-1.0, 0.0, 1.0):
            r = minimize(_nll, [np.log(len(ts) / TT), n0, b0], args=(ts, TT), method="Nelder-Mead",
                         options={"xatol": 1e-4, "fatol": 1e-6, "maxiter": 2000})
            if best is None or r.fun < best.fun:
                best = r
    mu, n, beta = np.exp(best.x[0]), 1 / (1 + np.exp(-best.x[1])), np.exp(best.x[2])
    alpha = n * beta
    # intensity curve for plotting
    xs = np.linspace(0, TT, 160)
    curve = [float(intensity(ts, mu, alpha, beta, x)) for x in xs]
    cur = intensity(ts, mu, alpha, beta, TT)
    # expected number of events in the next 2 years (closed-form compensator)
    h = 2.0
    # direct events (baseline + decay of present excitation) inflated by 1/(1-n) for cascades (upper-biased approximation)
    exp_next = (mu * h + (cur - mu) / beta * (1 - np.exp(-beta * h))) / (1 - n)
    return {"mu": float(mu), "branching": float(n), "beta": float(beta), "half_life_years": float(np.log(2) / beta),
            "current_intensity": float(cur), "expected_events_next_2y": float(exp_next),
            "curve_x": [round(float(x + t0), 2) for x in xs], "curve_y": [round(c, 3) for c in curve],
            "n_events": len(ts)}


def run():
    out = {}
    T = config.NOW + 0.5
    for lane, ev in sd.LANE_EVENTS.items():
        t0 = min(e[0] for e in ev) - 1.0
        r = fit_lane(ev, t0, T)
        inst = [e for e in ev if e[2] == 1]
        r["institutional_share"] = round(len(inst) / len(ev), 2)
        r["events"] = [{"t": e[0], "label": e[1], "institutional": e[2]} for e in ev]
        out[lane] = r
    return out
