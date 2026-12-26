"""Named hypotheses tested against the models.

H1: an explicitly white-identity advocacy organization, in the mould of the NAACP (Black), AJC/ADL (Jewish) or
LULAC/MALDEF (Mexican-American), grows out of current movements and institutionalizes.

The hypothesis is scored with the same Weibull model as every other forecast and compared with the competing
vehicles that could absorb the same demand. Covariates are analyst codings.
"""
import numpy as np

from . import llm, survival, seed_data as sd

PRECEDENTS = [
    # (historical id, group served, outcome note)
    ("naacp", "Black Americans", "Durable; mainstream access; litigation arm (LDF, 1940) won Brown v. Board."),
    ("jewdef", "Jewish Americans", "Durable; mainstream access; anti-defamation model copied by later groups."),
    ("mexam", "Mexican Americans", "Durable; mainstream access; still the oldest Latino civil rights group."),
    ("chicano", "Mexican Americans", "Durable; foundation-funded litigation shop."),
    ("jacl", "Japanese Americans", "Durable; led the redress campaign that won the Civil Liberties Act of 1988."),
    ("massres", "White Southerners (segregationist)", "Formed fast with elite sponsorship, then collapsed as segregation lost legal and elite support."),
    ("whiterts", "White Americans (explicit)", "No durable mainstream vehicle; groups stayed marginal and stigmatized."),
    ("colorblind", "Framed as race-neutral", "Durable; won at the Supreme Court. Advances overlapping goals without white-identity framing."),
]

VEHICLES = [
    ("e_whiteid", "Explicit white-identity advocacy org (the hypothesis as stated)"),
    ("e_antidei", "Colorblind / anti-DEI litigation (absorbs the demand under race-neutral framing)"),
    ("e_euroeth", "European-heritage ethnic groups (Italian-, Irish-, Polish-American)"),
]

SIGNALS = [
    "Elite bridge: elected officials, major donors or established law firms publicly affiliating. Historically the strongest separator between the Citizens' Councils (formed in weeks) and the 1980s groups (never mainstreamed).",
    "Legal talent: experienced appellate counsel taking cases under explicit group-identity framing, not colorblind framing.",
    "Funding visibility: 990 filings showing foundation grants, and access to mainstream payment processors and banks.",
    "Framing drift: whether existing colorblind litigation groups begin to adopt explicit group-identity language, or the reverse.",
    "Counter-mobilization: designation as a hate group, deplatforming, or donor boycotts, which historically cut the elite bridge.",
]


def llm_assessment():
    prompt = ("You are a neutral political-risk analyst. Assess this hypothesis about US civil society:\n"
              "H1: Within 24-36 months, a new national organization explicitly advocating for white Americans as a group, "
              "modelled on the NAACP, the Anti-Defamation League or LULAC, will institutionalize with staff, funding and "
              "mainstream political access.\n"
              "Historical context: the 1950s Citizens' Councils formed quickly with Southern elite sponsorship and then collapsed; "
              "1980s-90s groups styled as white civil-rights organizations stayed marginal; colorblind litigation groups "
              "won SFFA v. Harvard (2023) without white-identity framing.\n"
              "Give three short evidence points supporting H1 and three against it, and one sentence on the most likely "
              "alternative outcome. Do not name living private individuals and do not invent statistics or dollar figures. "
              "Answer ONLY with JSON: {\"for\": [..], \"against\": [..], \"most_likely_alternative\": \"..\"}")
    d = llm.parse_json(llm.ask(prompt, 600))
    if not isinstance(d, dict):
        return {"for": [], "against": [], "most_likely_alternative": "(LLM unavailable)"}
    return {"for": [str(x) for x in (d.get("for") or [])][:3], "against": [str(x) for x in (d.get("against") or [])][:3],
            "most_likely_alternative": str(d.get("most_likely_alternative", ""))}


def run(theta, forecast):
    by_id = {f["id"]: f for f in forecast}
    hist = {m[0]: m for m in sd.H}
    prec = []
    for hid, group, note in PRECEDENTS:
        m = hist[hid]
        prec.append({"id": hid, "name": m[1], "group": group, "start": m[2], "vehicle": m[5] or "none durable",
                     "years": round((m[3] if m[3] is not None else m[4]) - m[2], 1), "institutionalized": m[3] is not None,
                     "funding": m[7], "legal": m[8], "elite_bridge": m[9], "note": note})
    vehicles = [{"id": vid, "label": lab, "p24": by_id[vid]["p24"], "lo": by_id[vid]["p24_lo"], "hi": by_id[vid]["p24_hi"]}
                for vid, lab in VEHICLES]
    w = by_id["e_whiteid"]["features"]
    base = np.array([w["funding"], w["legal_talent"], w["elite_bridge"], w["high_control"], w["shock_exposure"]], float)
    sweep = []
    for e in np.linspace(0, 1, 21):
        x = base.copy()
        x[2] = e
        sweep.append({"elite_bridge": round(float(e), 2), "p24": round(float(survival.prob_by(theta, x[None, :], 2.0)[0]), 3)})
    return {"id": "H1",
            "statement": "An explicitly white-identity advocacy organization, modelled on the NAACP, AJC/ADL or LULAC, "
                         "grows out of current movements and institutionalizes within 24 months.",
            "precedents": prec, "vehicles": vehicles, "elite_sweep": sweep, "base_features": base.tolist(),
            "signals": SIGNALS, "llm": llm_assessment()}
