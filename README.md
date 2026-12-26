# lobby.riskrunners.com (proof of concept)

One-shot Python pipeline that writes a single self-contained HTML dashboard (`out/index.html`, JS and CSS inlined).

    pip install -r requirements.txt
    python3 run_pipeline.py          # needs AWS credentials with Bedrock access (default model: us.amazon.nova-lite-v1:0)
    open out/index.html

Set `BEDROCK_MODEL_ID` / `AWS_REGION` to change the model. LLM responses are cached in `cache/llm_cache.json`, so reruns are fast and deterministic.

Stages: `pipeline/ontology.py` (LLM edge extraction, entity resolution, offshoot classifier, review queue in `review/decisions.json`),
`survival.py` (Weibull), `hawkes.py`, `network.py`, `scenarios.py`, `abm.py` (NetLogo Rebellion port), `compliance.py` (+ `rules/*.catala_en`),
`build_report.py` + `template.html`.

Human review: set entries in `review/decisions.json` to `accept` or `reject`, then rerun.

All covariates in `seed_data.py` are analyst codings, and network and attention data are synthetic. See the dashboard's Methods tab.
