"""Render the single-file static dashboard: data JSON + template (CSS and JS inlined, no external requests)."""
import json
import os

from . import config

TEMPLATE = os.path.join(os.path.dirname(__file__), "template.html")


def build(results, footer=""):
    results = dict(results)
    results["catala"] = open(os.path.join(config.ROOT, "rules", "lobbying_limits.catala_en")).read()
    blob = json.dumps(results, separators=(",", ":")).replace("</", "<\\/")
    html = open(TEMPLATE).read().replace("/*__DATA__*/null", blob)
    html = html.replace("<!--__FOOTER__-->", footer, 1)
    media = open(os.path.join(os.path.dirname(__file__), "media.js"), encoding="utf-8").read()
    html = html.replace("<!--__MEDIA__-->", "<script>\n" + media.replace("</", "<\\/") + "\n</script>", 1)
    path = os.path.join(config.OUT, "index.html")
    open(path, "w").write(html)
    # GitHub Pages serves the repository root (with CNAME, icons, share image and media/)
    open(os.path.join(config.ROOT, "index.html"), "w").write(html)
    return path
