# lobby.riskrunners.com (proof of concept)

One-shot Python pipeline that writes a single self-contained HTML dashboard (`out/index.html`, JS and CSS inlined).

    pip install -r requirements.txt
    python3 run_pipeline.py          # needs AWS credentials with Bedrock access (default model: us.amazon.nova-lite-v1:0)
    open out/index.html

Set `BEDROCK_MODEL_ID` / `AWS_REGION` to change the model. LLM responses are cached in `cache/llm_cache.json`, so reruns are fast and deterministic.

## Stages

- `pipeline/ontology.py`: LLM edge extraction, entity resolution, offshoot classifier, review queue in `review/decisions.json`
- `survival.py` (Weibull), `hawkes.py`, `network.py`, `scenarios.py`
- `abm.py`: NetLogo Rebellion port
- `compliance.py`: full 501(h) test and regime map, mirroring `rules/lobbying_limits.catala_en`
- `hypotheses.py`: named hypotheses (H1: an explicit white-identity advocacy organization institutionalizes)
- `logic_library.py`: the predicate calculus of every node in four webs (social movements, economic/fiscal decisions, wars, technology), plus predictions
- `logic.py`: generates `rules/logic_library.catala_en`, simulates the world 1770-2026 through every rule, and derives the links (enables / resolves / defeats)
- `publish.py`: last step (logic library + render + footer + sync)

## Logic library

Each node has a tenet and a rule in Catala's rule / exception / exception-to-the-exception form. Inputs are facts about the world; outputs are the conclusions the node asserts. Nodes also change facts when they happen, so the simulation can say which node enabled which, which won its demand and became precedent, and which had its premise falsified. Premises marked `?` are contested (for example the petrodollar readings of the Gulf and Iraq wars), and the analysis runs with them on and off.

To change the logic, edit `pipeline/logic_library.py` and run `python3 -m pipeline.publish`. No pipeline rerun is needed.

Human review: set entries in `review/decisions.json` to `accept` or `reject`, then rerun.

All covariates in `seed_data.py` are analyst codings, and network and attention data are synthetic. See the dashboard's Methods tab.

## Last step: publish (no pipeline rerun)

`run_pipeline.py` ends with `pipeline/publish.py`. It renders `out/index.html` from the saved `out/results.json`, injects the Risk Runners footer (`pipeline/footer.html`, same links as arbiter.riskrunners.com), copies the dashboard into the MinutePen docs tree and links it from `R-Tactics.html`.

Run it alone after editing the template or footer:

    python3 -m pipeline.publish            # render + footer + sync
    python3 -m pipeline.publish --no-sync  # render only

Override the MinutePen location with `MINUTEPEN_DIR`.

## Catala conformance

`rules/lobbying_limits.catala_en` is the source of the 501(h) rules. The test compiles it with `clerk` (opam switch `catala`) and checks the Python mirror on every case. The dashboard checks its JavaScript against the Python results.

    python3 -m unittest tests.test_catala_conformance tests.test_logic_conformance

The second test compiles every logic-library scope and checks the Python engine on each node's emergence world, the world twenty years earlier, today's world, and with contested premises off.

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

## Hosting (GitHub Pages)

`publish` writes the dashboard to `index.html` at the repository root as well as `out/index.html`. Pages is served from the `main` branch, root folder, with `CNAME` = lobby.riskrunners.com. The share image (`lobby-logo.png`, 1200x630), `favicon.png` and `apple-touch-icon.png` sit at the root next to it; `tests/render_assets.sh` re-renders them from `lobby-logo.svg` and `lobby-icon.svg`.

## Media panel

The "Media" tab on the right edge holds Video, Podcast and Slides, the same component as arbiter.riskrunners.com. Each tab shows a placeholder until its file exists in `media/`; see `media/README.md` for the file names.

## Credentials

The pipeline reads AWS credentials only from the standard AWS credential chain (environment or `~/.aws`). No keys, tokens or account identifiers are stored in this repository.

## License

Proprietary, all rights reserved. See `LICENSE`.
