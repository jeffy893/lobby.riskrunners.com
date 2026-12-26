"""Check that the Python logic engine agrees with the generated Catala library on every node.

For each node it evaluates three worlds (the world when the node appeared, twenty years earlier, and today),
plus the emergence world with contested premises switched off. Needs clerk (opam switch "catala").
Run from the repo root: python3 -m unittest tests.test_logic_conformance
"""
import math
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from pipeline import logic, logic_library as L


def worlds_for(nodes, sim):
    cases = []
    for n in nodes:
        rec = sim["record"][n["id"]]
        y0 = max(L.START, int(math.floor(n["year"] - 20)))
        envs = [(rec["inputs_at_emergence"] or {}, True), (sim["snapshots"][y0], True), (sim["final"], True)]
        if n["contested"]:
            envs.append((rec["inputs_at_emergence"] or {}, False))
        for env, contested in envs:
            inputs = {a: bool(env.get(a, False)) for a in n["inputs"]}
            out, _ = logic.eval_node(n, inputs, contested)
            cases.append((n, inputs, contested, out))
    return cases


def build_source(nodes, cases):
    decl, defs = [], []
    for k, (n, inputs, contested, _) in enumerate(cases):
        fields = ["        -- %s: %s" % (a, "true" if v else "false") for a, v in inputs.items()]
        if n["contested"]:
            fields.append("        -- include_contested: %s" % ("true" if contested else "false"))
        decl.append("  output r_%d content %s" % (k, logic.scope_name(n["id"])))
        defs.append("  definition r_%d equals output of %s with {\n%s\n  }" % (k, logic.scope_name(n["id"]), "\n".join(fields)))
    return logic.catala_library(nodes) + "\n# Conformance (generated)\n\n```catala\ndeclaration scope Conformance:\n%s\n\nscope Conformance:\n%s\n```\n" % (
        "\n".join(decl), "\n".join(defs))


def find_clerk():
    c = shutil.which("clerk")
    if c:
        return c
    home = os.path.expanduser("~/.opam/catala/bin/clerk")
    return home if os.path.exists(home) else None


class LogicConformance(unittest.TestCase):
    def test_python_engine_matches_catala(self):
        clerk = find_clerk()
        if not clerk:
            self.skipTest("clerk (Catala) not installed")
        nodes = logic.load_nodes()
        sim = logic.simulate(nodes)
        cases = worlds_for(nodes, sim)
        tmp = tempfile.mkdtemp()
        with open(os.path.join(tmp, "logic.catala_en"), "w") as fh:
            fh.write(build_source(nodes, cases))
        env = dict(os.environ)
        env["PATH"] = os.path.dirname(clerk) + os.pathsep + env.get("PATH", "")
        out = subprocess.run([clerk, "run", "logic.catala_en", "-s", "Conformance"], cwd=tmp, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(out.returncode, 0, out.stdout[-4000:])
        sections = re.split(r"\br_(\d+) =", out.stdout)
        got = {}
        for i in range(1, len(sections), 2):
            got[int(sections[i])] = {k: v == "true" for k, v in re.findall(r"-- (\w+): (true|false)", sections[i + 1])}
        self.assertEqual(len(got), len(cases))
        mismatches = []
        for k, (n, inputs, contested, expect) in enumerate(cases):
            if got[k] != expect:
                mismatches.append((n["id"], contested, expect, got[k]))
        self.assertEqual(mismatches, [], mismatches[:5])
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
