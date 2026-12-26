# lobby.riskrunners.com (proof of concept)

One-shot Python pipeline that writes a single self-contained HTML dashboard (`out/index.html`, JS and CSS inlined).

    pip install -r requirements.txt
    python3 run_pipeline.py          # needs AWS credentials with Bedrock access (default model: us.amazon.nova-lite-v1:0)
    open out/index.html

Set `BEDROCK_MODEL_ID` / `AWS_REGION` to change the model. LLM responses are cached in `cache/llm_cache.json`, so reruns are fast and deterministic.

## Stages

`pipeline/ontology.py` (LLM edge extraction, entity resolution, offshoot classifier, review queue in `review/decisions.json`),
`survival.py` (Weibull), `hawkes.py`, `network.py`, `scenarios.py`, `abm.py` (NetLogo Rebellion port), `compliance.py` (+ `rules/*.catala_en`),
`build_report.py` + `template.html`, `sync.py`.

Human review: set entries in `review/decisions.json` to `accept` or `reject`, then rerun.

All covariates in `seed_data.py` are analyst codings, and network and attention data are synthetic. See the dashboard's Methods tab.

## Snapshots

Captured from `out/index.html` (headless Chrome). All figures come from the seed data and are illustrative.

**Overview**: headline KPIs, caveats and the top-ranked movements.

![Overview](docs/screenshots/01-overview.png)

**Early-warning forecast**: filterable by lane, state and lean. A selected movement shows feature attribution, base/bull/bear pathways, counter-hypotheses and precedent analogues.

![Forecast detail](docs/screenshots/02-forecast-detail.png)

**Lineage graph**: typed edges over time. Dashed edges are LLM-proposed and await human review.

![Lineage graph](docs/screenshots/03-lineage-graph.png)

**Shocks and contagion**: per-lane Hawkes intensity with dated events.

![Shocks](docs/screenshots/04-shocks-hawkes.png)

**Simulators**: Rebellion (NetLogo port) scenarios. A live bounded-confidence model sits below it in the dashboard.

![Simulators](docs/screenshots/05-simulators.png)

**Methods and validation**: requirements coverage, Brier validation, LLM agreement.

![Methods](docs/screenshots/06-methods.png)

## Syncing

`run_pipeline.py` ends by copying the dashboard into the MinutePen docs tree and linking it from `R-Tactics.html` (`pipeline/sync.py`). Run it alone with `python3 -m pipeline.sync`; override the location with `MINUTEPEN_DIR`.

## License

Proprietary, all rights reserved. See `LICENSE`.
