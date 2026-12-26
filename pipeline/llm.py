"""Amazon Bedrock wrapper (Converse API) with an on-disk cache so reruns are deterministic and free."""
import hashlib
import json
import os
import re

from . import config

_cache = None
_client = None
stats = {"calls": 0, "cache_hits": 0, "errors": 0}


def _load():
    global _cache
    if _cache is None:
        _cache = json.load(open(config.CACHE)) if os.path.exists(config.CACHE) else {}
    return _cache


def _save():
    json.dump(_cache, open(config.CACHE, "w"), indent=1)


def ask(prompt, max_tokens=700):
    cache = _load()
    key = hashlib.sha256((config.MODEL_ID + "\n" + prompt).encode()).hexdigest()
    if key in cache:
        stats["cache_hits"] += 1
        return cache[key]
    global _client
    try:
        if _client is None:
            import boto3
            _client = boto3.client("bedrock-runtime", region_name=config.REGION)
        r = _client.converse(modelId=config.MODEL_ID,
                             messages=[{"role": "user", "content": [{"text": prompt}]}],
                             inferenceConfig={"maxTokens": max_tokens, "temperature": 0.0})
        text = r["output"]["message"]["content"][0]["text"]
    except Exception as e:  # credentials / model access / network
        stats["errors"] += 1
        print("  [llm] error:", str(e)[:120])
        return None
    stats["calls"] += 1
    cache[key] = text
    _save()
    return text


def parse_json(text):
    if not text:
        return None
    m = re.search(r"(\[.*\]|\{.*\})", text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None
