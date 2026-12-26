"""Stage 3 support: agent-based model ported from NetLogo's Rebellion (Social Science library; after Epstein 2002).

Vectorised density counts with scipy; agent moves/arrests are looped (small grid). Default NetLogo parameters
unless overridden: vision 7, k 2.3, threshold 0.1, max-jail-term 30, citizens 70% (initial-agent-density),
cops 4% (initial-cop-density).
"""
import numpy as np
from scipy.signal import convolve2d

from . import config

QUIET, JAILED, ACTIVE = 0, 1, 2


def _kernel(v):
    r = np.arange(-v, v + 1)
    xx, yy = np.meshgrid(r, r)
    return ((xx ** 2 + yy ** 2) <= v * v).astype(float)


def run_once(legitimacy, cops=0.04, ticks=120, size=40, vision=7, k=2.3, thr=0.1, maxjail=30,
             density=0.70, seed=0, shock_tick=None, shock_legit=None):
    rng = np.random.RandomState(seed)
    cells = [(i, j) for i in range(size) for j in range(size)]
    rng.shuffle(cells)
    n_c, n_p = int(size * size * density), int(size * size * cops)
    cit = cells[:n_c]
    cop = cells[n_c:n_c + n_p]
    hard = rng.rand(n_c)
    risk = rng.rand(n_c)
    state = np.zeros(n_c, int)
    jail = np.zeros(n_c, int)
    pos = np.array(cit)
    cpos = np.array(cop)
    occ = -np.ones((size, size), int)       # citizen index
    cocc = np.zeros((size, size), bool)     # cop presence
    for i, (x, y) in enumerate(pos):
        occ[x, y] = i
    for x, y in cpos:
        cocc[x, y] = True
    ker = _kernel(vision)
    series = []
    L = legitimacy

    def free(x, y):
        return occ[x, y] < 0 and not cocc[x, y]

    def rand_move(x, y):
        for _ in range(6):
            dx, dy = rng.randint(-vision, vision + 1, 2)
            nx_, ny_ = (x + dx) % size, (y + dy) % size
            if free(nx_, ny_):
                return nx_, ny_
        return x, y

    for t in range(ticks):
        if shock_tick is not None and t == shock_tick:
            L = shock_legit
        # move
        for i in rng.permutation(n_c):
            if state[i] == JAILED:
                continue
            x, y = pos[i]
            nx_, ny_ = rand_move(x, y)
            if (nx_, ny_) != (x, y):
                occ[x, y] = -1
                occ[nx_, ny_] = i
                pos[i] = (nx_, ny_)
        for c in range(len(cpos)):
            x, y = cpos[c]
            nx_, ny_ = rand_move(x, y)
            if (nx_, ny_) != (x, y):
                cocc[x, y] = False
                cocc[nx_, ny_] = True
                cpos[c] = (nx_, ny_)
        # decide
        act_map = np.zeros((size, size))
        for i in range(n_c):
            if state[i] == ACTIVE:
                act_map[tuple(pos[i])] = 1
        cop_cnt = convolve2d(cocc.astype(float), ker, mode="same", boundary="wrap")
        act_cnt = convolve2d(act_map, ker, mode="same", boundary="wrap")
        for i in range(n_c):
            if state[i] == JAILED:
                continue
            x, y = pos[i]
            C = cop_cnt[x, y]
            A = act_cnt[x, y] + (0 if state[i] == ACTIVE else 1)
            p_arrest = 1 - np.exp(-k * np.floor(C / A))
            grievance = hard[i] * (1 - L)
            net_risk = risk[i] * p_arrest
            state[i] = ACTIVE if (grievance - net_risk) > thr else QUIET
        # arrests
        for c in range(len(cpos)):
            x, y = cpos[c]
            ai = np.where(state == ACTIVE)[0]
            if len(ai) == 0:
                break
            dx = np.abs(pos[ai, 0] - x)
            dy = np.abs(pos[ai, 1] - y)
            dx = np.minimum(dx, size - dx)
            dy = np.minimum(dy, size - dy)
            cand = ai[(dx ** 2 + dy ** 2) <= vision ** 2]
            if len(cand):
                j = int(cand[rng.randint(len(cand))])
                state[j] = JAILED
                jail[j] = rng.randint(1, maxjail + 1)
                occ[tuple(pos[j])] = -1
        for i in range(n_c):
            if state[i] == JAILED:
                jail[i] -= 1
                if jail[i] <= 0:
                    # release into a random free cell
                    for _ in range(50):
                        x, y = rng.randint(0, size, 2)
                        if free(x, y):
                            pos[i] = (x, y)
                            occ[x, y] = i
                            state[i] = QUIET
                            break
        series.append((int((state == ACTIVE).sum()), int((state == JAILED).sum()), int((state == QUIET).sum())))
    return series


SCENARIOS = [
    ("Stable regime: high legitimacy (L=0.82, NetLogo default)", dict(legitimacy=0.82)),
    ("Legitimacy erodes (L=0.60)", dict(legitimacy=0.60)),
    ("Legitimacy shock at t=40 (0.82 -> 0.55)", dict(legitimacy=0.82, shock_tick=40, shock_legit=0.55)),
    ("Shock with doubled enforcement (cops 8%)", dict(legitimacy=0.82, shock_tick=40, shock_legit=0.55, cops=0.08)),
]


def run(seeds=3, ticks=100):
    out = []
    for name, kw in SCENARIOS:
        runs = [run_once(ticks=ticks, seed=config.SEED % 1000 + s, **kw) for s in range(seeds)]
        arr = np.array(runs, float)  # seeds x ticks x 3
        mean = arr.mean(axis=0)
        out.append({"name": name, "active": [round(float(v), 1) for v in mean[:, 0]],
                    "jailed": [round(float(v), 1) for v in mean[:, 1]],
                    "peak_active": round(float(mean[:, 0].max()), 1), "seeds": seeds})
    return out
