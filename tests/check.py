"""Every check of the package: python tests/check.py

Exit 0: all passed. Exit 1: something failed. Exit 2: nothing failed, but a part is not there
yet, so the package is not proven.
"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from checks import (NotThere, generated, manifests, neutral, new_folder, nothing_lost,  # noqa: E402
                    private, skills, slices, team_table_matches, text)

CHECKS = (manifests, neutral, team_table_matches, generated, new_folder, text, skills,
          nothing_lost, private)
LABELS = {"passed": "PASS", "failed": "FAIL", "not there yet": "NOT THERE YET"}
SHOWN = 40


def results(root):
    for check in CHECKS:
        try:
            found = check.run(root)
        except NotThere as reason:
            yield check.TITLE, "not there yet", str(reason)
        except Exception as error:  # a check that cannot finish has not passed
            yield check.TITLE, "failed", "%s: %s" % (type(error).__name__, error)
        else:
            detail = "\n".join(found[:SHOWN])
            if len(found) > SHOWN:
                detail += "\nand %d more" % (len(found) - SHOWN)
            yield check.TITLE, "failed" if found else "passed", detail
    for result in slices.run_all(root):
        yield result


def main():
    counts = dict.fromkeys(LABELS, 0)
    for name, state, detail in results(HERE.parent):
        counts[state] += 1
        print("%s  %s" % (LABELS[state], name))
        if detail:
            print("    " + detail.replace("\n", "\n    "))
    print("%d passed, %d failed, %d not there yet"
          % (counts["passed"], counts["failed"], counts["not there yet"]))
    return 1 if counts["failed"] else 2 if counts["not there yet"] else 0


if __name__ == "__main__":
    sys.exit(main())
