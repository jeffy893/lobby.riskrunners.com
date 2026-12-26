"""Stage 2a: Weibull accelerated-failure-time model for time-to-institutionalization, right-censored,
ridge-regularised, with bootstrap intervals, leave-one-out Brier validation and feature attribution."""
import numpy as np
from scipy.optimize import minimize

from . import seed_data as sd

FEATS = ["funding", "legal_talent", "elite_bridge", "high_control", "shock_exposure"]


def historical_matrix():
    X, t, d, ids = [], [], [], []
    for m in sd.H:
        mid, name, start, ev, end = m[:5]
        X.append([m[7], m[8], m[9], m[10], m[11]])
        dur = max(0.25, (ev if ev is not None else end) - start)
        t.append(dur)
        d.append(1 if ev is not None else 0)
        ids.append(mid)
    return np.array(X, float), np.array(t, float), np.array(d, float), ids


def _nll(theta, X, t, d, ridge):
    b0, b, logk = theta[0], theta[1:-1], theta[-1]
    k = np.exp(logk)
    loglam = b0 + X @ b
    z = (np.log(t) - loglam) * k
    ll = d * (logk - np.log(t) + z) - np.exp(z)  # Weibull log-likelihood (events and censored)
    return -ll.sum() + ridge * np.sum(b ** 2)


def fit(X, t, d, ridge=1.0):
    p = X.shape[1]
    x0 = np.zeros(p + 2)
    x0[0] = np.log(np.median(t))
    r = minimize(_nll, x0, args=(X, t, d, ridge), method="L-BFGS-B")
    return r.x


def prob_by(theta, X, h):
    b0, b, k = theta[0], theta[1:-1], np.exp(theta[-1])
    lam = np.exp(b0 + X @ b)
    return 1 - np.exp(-(h / lam) ** k)


def run(emerging_X, horizon=2.0, n_boot=300, seed=7):
    X, t, d, ids = historical_matrix()
    theta = fit(X, t, d)
    p_hat = prob_by(theta, emerging_X, horizon)

    rng = np.random.RandomState(seed)
    boots = []
    n = len(t)
    for _ in range(n_boot):
        idx = rng.randint(0, n, n)
        if d[idx].sum() < 3:
            continue
        boots.append(prob_by(fit(X[idx], t[idx], d[idx]), emerging_X, horizon))
    boots = np.array(boots)
    lo, hi = np.percentile(boots, 5, axis=0), np.percentile(boots, 95, axis=0)

    # Leave-one-out validation: predicted P(event within H yrs) vs observed outcome, H = 5 yrs
    H = 5.0
    preds, obs = [], []
    for i in range(n):
        m = np.ones(n, bool)
        m[i] = False
        th = fit(X[m], t[m], d[m])
        preds.append(float(prob_by(th, X[i:i + 1], H)[0]))
        obs.append(1.0 if (d[i] == 1 and t[i] <= H) else 0.0)
    preds, obs = np.array(preds), np.array(obs)
    brier = float(np.mean((preds - obs) ** 2))
    base = float(np.mean((obs.mean() - obs) ** 2))
    # reliability bins
    bins = [(0, .33), (.33, .66), (.66, 1.01)]
    rel = []
    for a, b in bins:
        mk = (preds >= a) & (preds < b)
        if mk.sum():
            rel.append({"bin": "%.2f-%.2f" % (a, min(b, 1)), "n": int(mk.sum()),
                        "mean_pred": round(float(preds[mk].mean()), 2), "observed": round(float(obs[mk].mean()), 2)})

    # Attribution: contribution of each feature to log-scale shift vs. historical mean (negative log-scale = faster)
    beta = theta[1:-1]
    mu = X.mean(axis=0)
    contrib = (emerging_X - mu) * (-beta)  # positive => speeds institutionalization
    return {
        "theta": theta, "p": p_hat, "lo": lo, "hi": hi, "contrib": contrib, "beta": beta,
        "shape": float(np.exp(theta[-1])),
        "validation": {"horizon_years": H, "brier": round(brier, 3), "brier_climatology": round(base, 3),
                       "brier_skill": round(1 - brier / base, 3) if base > 0 else None, "reliability": rel,
                       "n": int(n), "events": int(d.sum()), "censored": int((1 - d).sum())},
        "hist_ids": ids, "hist_X": X,
    }
