import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
CACHE = os.path.join(ROOT, "cache", "llm_cache.json")
REVIEW = os.path.join(ROOT, "review", "decisions.json")
MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "us.amazon.nova-lite-v1:0")
REGION = os.environ.get("AWS_REGION", "us-east-1")
SEED = 20261226
NOW = 2026.0
REL_TYPES = ["spawned", "absorbed", "split_from", "institutionalized_as", "martyred_via", "counter_mobilized"]
KINDS = ["institutionalized_ngo", "electoral_faction", "single_issue_litigation", "high_control_deadend"]
ERAS = [(1830, "Founding & Early Republic"), (1900, "Sectional & Reconstruction"),
        (1960, "Progressive, Interwar & Cold War"), (2010, "Rights, New Left & New Right"),
        (9999, "Networked & Post-Institutional")]


def era_of(year):
    for cut, name in ERAS:
        if year < cut:
            return name
