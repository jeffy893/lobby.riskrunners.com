"""Rules-as-code guardrail. Python mirror of rules/lobbying_limits.catala_en (26 U.S.C. 4911(c)(2), the 501(h) election).

Not legal advice. Statute text must be verified by counsel; the Catala source is the intended system of record and
has not been compiled in this POC (no Catala toolchain installed).
"""


def lobbying_limit(exempt_expenditures):
    e = max(0.0, float(exempt_expenditures))
    tiers = [(500_000, .20), (500_000, .15), (500_000, .10), (float("inf"), .05)]
    left, total = e, 0.0
    for size, rate in tiers:
        take = min(left, size)
        total += take * rate
        left -= take
        if left <= 0:
            break
    total = min(total, 1_000_000.0)
    return {"lobbying": total, "grassroots": total * 0.25}


CASES = [0, 100_000, 500_000, 1_000_000, 1_500_000, 5_000_000, 17_000_000]


def run():
    return {"cases": [dict(exempt=c, **lobbying_limit(c)) for c in CASES],
            "catala_source": "rules/lobbying_limits.catala_en",
            "checks": {"500k": lobbying_limit(500_000)["lobbying"] == 100_000,
                       "1m": lobbying_limit(1_000_000)["lobbying"] == 175_000,
                       "1.5m": lobbying_limit(1_500_000)["lobbying"] == 225_000,
                       "cap": lobbying_limit(1e9)["lobbying"] == 1_000_000}}
