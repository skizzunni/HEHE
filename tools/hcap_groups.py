"""The rule-48 lines and the OFF lines from a saved `candidates.py --ml` output, one short line each.

    python3 tools/hcap_groups.py work/slate_dec22/ml_0325.txt

Audit C (slate pre-work) lists which games fall in the rule-48 groups; the --ml output runs 80+ lines of
300+ characters, so the groups were picked out by hand each morning (Dec 22).
"""
import re
import sys

LINE = re.compile(r"^## (?P<game>.+?) \((?P<lg>\w+)\): (?P<pick>.+?)(?: \((?P<tags>.*))?$")


def groups(lines):
    """[(kind, 'lg: pick -- game [extra]')] for RULE 48 / OFF lines; kind is 'group', 'split' or 'off'."""
    out = []
    for raw in lines:
        m = LINE.match(raw.rstrip("\n"))
        if not m:
            continue
        pick, tags = m.group("pick"), m.group("tags") or ""
        if pick.startswith("OFF:"):
            out.append(("off", f"{m.group('lg')}: {pick[4:].split(' -- ')[0].strip()} -- {m.group('game')} "
                               f"({pick.split(' -- ', 1)[-1]})"))
            continue
        if "RULE 48" not in tags:
            continue
        kind = "split" if "split" in tags.split(")")[0] else "group"
        extra = [t for t in ("WAITS for goalies", "WEAK ON THE ROAD", "WEAK AT HOME") if t in tags]
        b2b = re.search(r"BACK-TO-BACK: (.+?) played last night", tags)
        if b2b:
            # Dec 22: a bare 'BACK-TO-BACK' did not say whether the pick or its opponent played last night
            side = "pick" if pick.startswith(b2b.group(1)) else "opponent"
            extra.insert(0, f"B2B {side}: {b2b.group(1)}")
        out.append((kind, f"{m.group('lg')}: {pick} -- {m.group('game')}" + (f" [{', '.join(extra)}]" if extra else "")))
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    with open(argv[1]) as f:
        rows = groups(f)
    for kind in ("group", "split", "off"):
        sel = [t for k, t in rows if k == kind]
        if sel:
            print({"group": "RULE 48 groups:", "split": "Rule 48 but split by side:", "off": "OFF (rule 21 etc.):"}[kind])
            for t in sel:
                print("  " + t)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
