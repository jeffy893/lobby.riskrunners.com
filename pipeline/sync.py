"""Final pipeline step: copy the dashboard into the MinutePen docs tree and link it from the R+Tactics dashboard.

Run standalone (without re-running the pipeline):  python3 -m pipeline.sync
Set MINUTEPEN_DIR to override the target. Skips quietly if the directory does not exist.
"""
import os
import shutil
import time

from . import config

MINUTEPEN = os.environ.get(
    "MINUTEPEN_DIR",
    "/Users/jefferson/Library/Mobile Documents/com~apple~CloudDocs/000_AA_MinutePen")
REL = "docs/000_coderepo/00_riskrunners-repo/lobby.riskrunners.com/index.html"
LINK_MARK = "lobby.riskrunners.com/index.html"
ANCHOR = '    <a class="card" href="Integral-Mass-Brand.html">'
CARD = '''    <a class="card featured standout" target="_blank" rel="noopener" href="%s">
      <span class="num">&#127963;</span><span class="body"><div class="name">Lobby RiskRunners &mdash; Institutionalization Forecast (POC)</div><div class="path">Ideological lineage and early-warning dashboard &middot; lobby.riskrunners.com/index.html</div></span><span class="arrow">&rarr;</span>
    </a>
''' % REL


def sync():
    if not os.path.isdir(MINUTEPEN):
        print("  [sync] MinutePen directory not found, skipping")
        return None
    src = os.path.join(config.OUT, "index.html")
    dst = os.path.join(MINUTEPEN, REL)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)

    dash = os.path.join(MINUTEPEN, "R-Tactics.html")
    html = open(dash, encoding="utf-8").read()
    if LINK_MARK in html:
        status = "link already present"
    elif ANCHOR not in html:
        status = "WARNING: anchor not found in R-Tactics.html; link not added"
    else:
        shutil.copyfile(dash, dash + ".bak-" + time.strftime("%Y-%m-%d"))
        open(dash, "w", encoding="utf-8").write(html.replace(ANCHOR, CARD + ANCHOR, 1))
        status = "link added"
    print("  [sync] copied to %s; R-Tactics.html: %s" % (dst, status))
    return dst


if __name__ == "__main__":
    sync()
