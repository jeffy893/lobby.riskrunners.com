"""Rules-as-code guardrails.

1. 501(h) lobbying limits: Python mirror of rules/lobbying_limits.catala_en (checked by
   tests/test_catala_conformance.py with clerk).
2. Regime map: which federal regimes a movement's likely institutional form falls under.

Research encoding by a non-lawyer; not legal advice. Dollar thresholds that are inflation-adjusted
(LDA registration, FEC contribution limits) are deliberately not hardcoded.
"""


def r2(x):
    return round(x + 1e-9, 2)


def nontaxable(exempt):
    e = max(0.0, float(exempt))
    tiers = [(500_000, .20), (500_000, .15), (500_000, .10), (float("inf"), .05)]
    left, total = e, 0.0
    for size, rate in tiers:
        take = min(left, size)
        total += take * rate
        left -= take
        if left <= 0:
            break
    lob = r2(min(total, 1_000_000.0))
    return lob, r2(lob * 0.25)


def lobby_limit(exempt, direct=0.0, grassroots=0.0):
    lob_nt, gr_nt = nontaxable(exempt)
    total = r2(direct + grassroots)
    lob_x = r2(max(0.0, total - lob_nt))
    gr_x = r2(max(0.0, grassroots - gr_nt))
    excess = max(lob_x, gr_x)
    return {"total_lobbying": total, "lobbying_nontaxable_amount": lob_nt, "grassroots_nontaxable_amount": gr_nt,
            "lobbying_excess": lob_x, "grassroots_excess": gr_x, "excess_lobbying_expenditures": excess,
            "excise_tax": r2(excess * 0.25)}


def ceiling_test(total_lobbying, total_lobbying_nt, total_grassroots, total_grassroots_nt):
    lc, gc = r2(total_lobbying_nt * 1.5), r2(total_grassroots_nt * 1.5)
    le, ge = total_lobbying > lc, total_grassroots > gc
    return {"lobbying_ceiling": lc, "grassroots_ceiling": gc, "lobbying_ceiling_exceeded": le,
            "grassroots_ceiling_exceeded": ge, "exemption_at_risk": le or ge}


def four_year(years):
    """years: list of (exempt, direct, grassroots) for the base period."""
    rows = [lobby_limit(*y) for y in years]
    ct = ceiling_test(sum(r["total_lobbying"] for r in rows), sum(r["lobbying_nontaxable_amount"] for r in rows),
                      sum(y[2] for y in years), sum(r["grassroots_nontaxable_amount"] for r in rows))
    return rows, ct


# (exempt, direct, grassroots) cases shared by the dashboard table and the conformance test
CASES = [(0, 0, 0), (100_000, 10_000, 5_000), (500_000, 90_000, 30_000), (1_000_000, 150_000, 60_000),
         (1_500_000, 260_000, 40_000), (5_000_000, 300_000, 120_000), (17_000_000, 900_000, 400_000)]
CEILING_CASES = [(400_000, 300_000, 100_000, 75_000), (500_000, 300_000, 120_000, 75_000),
                 (450_000, 300_000, 112_500, 75_000)]

REGIMES = {
    "institutionalized_ngo": [
        ("501(c)(3) public charity", "Lobbying must be insubstantial, or within 501(h) limits if elected. No candidate electioneering."),
        ("501(c)(4) social welfare org", "Lobbying unlimited if it serves the mission; political campaign activity cannot be the primary activity."),
        ("Lobbying Disclosure Act", "Registration once paid staff or firms meet the contact and 20%-of-time tests and the inflation-adjusted dollar thresholds. LD-2 quarterly, LD-203 semiannual."),
    ],
    "electoral_faction": [
        ("FEC / PAC rules", "Contribution limits and reporting for federal candidates and PACs (limits change each cycle)."),
        ("Section 527 / ballot committees", "State ballot-measure committees follow state law in each listed state."),
        ("State lobbying registration", "Each listed state has its own registration and reporting rules (not modeled)."),
    ],
    "single_issue_litigation": [
        ("501(c)(3) public-interest law firm", "Litigation and amicus briefs are not lobbying. Testimony counts as lobbying unless it is technical advice requested in writing by a committee, or nonpartisan analysis."),
        ("Lobbying Disclosure Act", "Applies only if the group also employs or hires lobbyists who meet the LDA tests."),
    ],
    "high_control_deadend": [
        ("No regulated vehicle expected", "Engagement is a reputational-risk question, not a disclosure question. Research public conduct only; never profile members."),
    ],
}


def run():
    cases = []
    for e, d, g in CASES:
        r = lobby_limit(e, d, g)
        r.update(exempt=e, direct=d, grassroots=g)
        cases.append(r)
    ceil = []
    for c in CEILING_CASES:
        r = ceiling_test(*c)
        r.update(inputs=list(c))
        ceil.append(r)
    return {"cases": cases, "ceiling_cases": ceil, "regimes": REGIMES,
            "catala_source": "rules/lobbying_limits.catala_en",
            "checks": {"500k": nontaxable(500_000)[0] == 100_000, "1m": nontaxable(1_000_000)[0] == 175_000,
                       "1.5m": nontaxable(1_500_000)[0] == 225_000, "cap": nontaxable(1e9)[0] == 1_000_000}}
