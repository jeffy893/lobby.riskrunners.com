"""Check that the Python mirror (pipeline/compliance.py) agrees with the Catala source
(rules/lobbying_limits.catala_en) on the shared test cases.

Needs Catala (opam switch "catala"). Skips if clerk is absent.
Run from the repo root: python3 -m unittest tests.test_catala_conformance
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from pipeline import compliance

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "rules", "lobbying_limits.catala_en")


def _money(x):
    return "${:,}".format(int(x))


def build_source():
    with open(SRC) as fh:
        src = fh.read()
    lim = ["      output of LobbyLimit with {\n        -- exempt_purpose_expenditures: %s\n        -- direct_lobbying: %s\n"
           "        -- grassroots_lobbying: %s\n      }" % (_money(e), _money(d), _money(g)) for e, d, g in compliance.CASES]
    cei = ["      output of CeilingTest with {\n        -- total_lobbying: %s\n        -- total_lobbying_nontaxable: %s\n"
           "        -- total_grassroots: %s\n        -- total_grassroots_nontaxable: %s\n      }" % tuple(_money(v) for v in c)
           for c in compliance.CEILING_CASES]
    return src + """
# Conformance (generated)

```catala
declaration scope Conformance:
  output limits content list of LobbyLimit
  output ceilings content list of CeilingTest

scope Conformance:
  definition limits equals [
%s
  ]
  definition ceilings equals [
%s
  ]
```
""" % (";\n".join(lim), ";\n".join(cei))


def find_clerk():
    c = shutil.which("clerk")
    if c:
        return c
    home = os.path.expanduser("~/.opam/catala/bin/clerk")
    return home if os.path.exists(home) else None


def money_list(text, field):
    return [float(v.replace(",", "")) for v in re.findall(r"\b%s:\s*\$([\d,]+\.\d+)" % field, text)]


class CatalaConformance(unittest.TestCase):
    def test_python_mirror_matches_catala(self):
        clerk = find_clerk()
        if not clerk:
            self.skipTest("clerk (Catala) not installed")
        tmp = tempfile.mkdtemp()
        with open(os.path.join(tmp, "conformance.catala_en"), "w") as fh:
            fh.write(build_source())
        env = dict(os.environ)
        env["PATH"] = os.path.dirname(clerk) + os.pathsep + env.get("PATH", "")
        out = subprocess.run([clerk, "run", "conformance.catala_en", "-s", "Conformance"], cwd=tmp, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(out.returncode, 0, out.stdout[-3000:])
        text = out.stdout
        for field in ["lobbying_nontaxable_amount", "grassroots_nontaxable_amount", "excess_lobbying_expenditures",
                      "excise_tax", "total_lobbying"]:
            got = money_list(text, field)
            # CeilingTest has an input named total_lobbying but inputs are not printed; outputs only
            self.assertEqual(len(got), len(compliance.CASES), field)
            for k, (e, d, g) in enumerate(compliance.CASES):
                self.assertAlmostEqual(compliance.lobby_limit(e, d, g)[field], got[k], places=2,
                                       msg="%s case %r" % (field, (e, d, g)))
        risk = re.findall(r"exemption_at_risk:\s*(true|false)", text)
        self.assertEqual(len(risk), len(compliance.CEILING_CASES))
        for k, c in enumerate(compliance.CEILING_CASES):
            self.assertEqual(compliance.ceiling_test(*c)["exemption_at_risk"], risk[k] == "true", "ceiling %r" % (c,))
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
