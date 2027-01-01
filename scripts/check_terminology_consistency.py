#!/usr/bin/env -S uv run

from __future__ import annotations

import re
import sys

from sep_common import ROOT

RETIRED_TERMS = re.compile(r"\b(?:NetRead|NetWrite|StateRead|StateWrite)\b|cost\s*<=")


def main() -> int:
    glossary = ROOT / "GLOSSARY.md"
    failed = False
    for number, line in enumerate(glossary.read_text(encoding="utf-8").splitlines(), start=1):
        for match in RETIRED_TERMS.finditer(line):
            print(f"{glossary.name}:{number}: retired term `{match[0]}`", file=sys.stderr)
            failed = True

    if failed:
        return 1

    print("Terminology consistency check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
