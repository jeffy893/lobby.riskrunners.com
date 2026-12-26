"""Last step: refresh the logic library, render the dashboard from saved results, add the footer, sync to MinutePen.

Runs at the end of run_pipeline.py. To run it alone, without rerunning the models or Bedrock:

    python3 -m pipeline.publish            # logic library + render + footer + sync
    python3 -m pipeline.publish --no-sync  # same, without the MinutePen copy

The logic library (pipeline/logic_library.py) is deterministic and makes no LLM calls, so it is recomputed here
and its Catala source is rewritten to rules/logic_library.catala_en.
"""
import json
import os
import sys

from . import build_report, config, logic, sync

FOOTER = os.path.join(os.path.dirname(__file__), "footer.html")
RESULTS = os.path.join(config.OUT, "results.json")


def refresh_logic(results):
    data, nodes, _ = logic.run()
    with open(os.path.join(config.ROOT, "rules", "logic_library.catala_en"), "w", encoding="utf-8") as fh:
        fh.write(logic.catala_library(nodes))
    results["logic"] = data
    m = data["metrics"]
    print("  [logic] %d nodes, %d links (%d cross-web), lineage precision %.2f vs random %.3f; dangling atoms: %s"
          % (m["n_nodes"], m["n_edges"], m["cross_web_edges"], m["lineage"]["precision"], m["lineage"]["random_precision"],
             data["dangling"] or "none"))
    return results


def publish(results=None, do_sync=True):
    if results is None:
        results = json.load(open(RESULTS))
    results = refresh_logic(results)
    json.dump(results, open(RESULTS, "w"), indent=1)
    path = build_report.build(results, footer=open(FOOTER, encoding="utf-8").read())
    print("  [publish] wrote %s (%.0f KB)" % (path, os.path.getsize(path) / 1024))
    if do_sync:
        sync.sync()
    return path


if __name__ == "__main__":
    publish(do_sync="--no-sync" not in sys.argv)
