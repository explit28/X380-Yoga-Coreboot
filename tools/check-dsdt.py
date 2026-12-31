#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check battery V3 markers in the X380 Yoga iasl disassembly."""
import argparse
import re
from pathlib import Path


def check(ok, message):
    if not ok:
        raise ValueError(message)


def check_dsl(text):
    # iasl disassembly, ignoring trailing namespace annotations.
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)

    def method(name):
        hits = list(re.finditer(r"\bMethod\s*\(\s*" + name + r"\s*,[^)]*\)\s*\{", text))
        check(len(hits) == 1, "Missing or duplicate ASL method " + name)
        start = hits[0].end()
        depth = 1
        for i in range(start, len(text)):
            depth += int(text[i] == "{") - int(text[i] == "}")
            if not depth:
                return re.sub(r"\s+", "", text[start:i])
        raise ValueError("Malformed method " + name)

    check(re.search(r"Name\s*\(X0BU,\s*0xFF\)", text, re.I), "Missing X0BU")
    check("Sleep(0x14)" in method("BPAG"), "Missing 20 ms page delay")
    bsta = method("BSTA")
    check("X0BU!=0xFF" in bsta and "Arg0==Zero" in bsta and
          re.search(r"Local1=X0BU\}Else\{BPAG\(\(Arg0\|One\)\).*?Local1=BAMA", bsta)
          and "BPAG(Arg0)" in bsta and bsta.count("Local1=BAMA") == 1,
          "BAT0 still switches to the management page or cache test missing")
    check("X0BU=Local0" in method("BINX"), "Missing unit cache")
    reset = method("_Q4A")
    check("Acquire(ECLK,0xFFFF)X0BU=0xFFRelease(ECLK)Notify(BAT0,0x81)" in reset,
          "Missing BAT0 invalidation before notification")
    print("OK: BPAG 20 ms, BAT0 cache, BINX update, single _Q4A with invalidation.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dsl", type=Path)
    try:
        check_dsl(parser.parse_args().dsl.read_text())
    except (OSError, ValueError) as err:
        parser.exit(1, f"Check failed: {err}\n")
