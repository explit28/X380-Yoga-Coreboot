#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the exact bytes and order of all three X380 Yoga SPD records."""
import argparse
import hashlib
from pathlib import Path


def verify(root, data):
    if len(data) != 1536:
        raise ValueError(f"Expected 1536 bytes, found {len(data)}")
    for index, number in enumerate((12, 13, 16)):
        name = f"spd-{number}.hex"
        expected = bytes.fromhex((root / "spd/ddr4/set-0" / name).read_text())
        record = data[index * 512:(index + 1) * 512]
        if record != expected:
            raise ValueError(f"Slot {index} differs from {name}")
        print(f"Slot {index}  {name}  {hashlib.sha256(record).hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coreboot", type=Path)
    parser.add_argument("spd", type=Path)
    args = parser.parse_args()
    try:
        verify(args.coreboot, args.spd.read_bytes())
    except (OSError, ValueError) as err:
        parser.exit(1, f"Check failed: {err}\n")
