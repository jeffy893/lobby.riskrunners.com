"""Last step: render the dashboard from saved results, add the footer, and sync to MinutePen.

Runs at the end of run_pipeline.py. To run it alone, without rerunning the models or Bedrock:

    python3 -m pipeline.publish            # render out/index.html from out/results.json, then sync
    python3 -m pipeline.publish --no-sync  # render only
"""
import json
import os
import sys

from . import build_report, config, sync

FOOTER = os.path.join(os.path.dirname(__file__), "footer.html")


def publish(results=None, do_sync=True):
    if results is None:
        results = json.load(open(os.path.join(config.OUT, "results.json")))
    path = build_report.build(results, footer=open(FOOTER, encoding="utf-8").read())
    print("  [publish] wrote %s (%.0f KB)" % (path, os.path.getsize(path) / 1024))
    if do_sync:
        sync.sync()
    return path


if __name__ == "__main__":
    publish(do_sync="--no-sync" not in sys.argv)
