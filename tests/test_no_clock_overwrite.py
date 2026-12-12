"""Dec 12: recheck_ticket.price_check and ml_check both did `now, was = ...` inside a loop over legs, overwriting
the `now` clock parameter with a price -- the next leg crashed, main() swallowed it and the re-check read
"no leg affected". This guard fails if any tool rebinds a clock / fetch parameter inside a loop."""
import ast
import glob
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCH = {"now", "get", "fetch", "today"}


def rebinds(src):
    out = []
    for fn in ast.walk(ast.parse(src)):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        params = {a.arg for a in fn.args.args + fn.args.kwonlyargs} & WATCH
        for loop in ast.walk(fn):
            if not isinstance(loop, (ast.For, ast.While)):
                continue
            for n in ast.walk(loop):
                targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AugAssign) else []
                for tg in targets:
                    names = [tg] if isinstance(tg, ast.Name) else [e for e in getattr(tg, "elts", []) if isinstance(e, ast.Name)]
                    out += [(fn.name, x.id, n.lineno) for x in names if x.id in params]
    return out


class ClockOverwriteTest(unittest.TestCase):
    def test_guard_catches_the_dec12_bug(self):
        src = "def f(legs, now=None):\n    for L in legs:\n        now, was = 1, 2\n"
        self.assertEqual(rebinds(src), [("f", "now", 3)])

    def test_no_tool_rebinds_its_clock_in_a_loop(self):
        bad = []
        for p in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py")) + glob.glob(os.path.join(ROOT, "*.py"))):
            try:
                bad += [(os.path.basename(p),) + r for r in rebinds(open(p).read())]
            except SyntaxError:
                continue
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
