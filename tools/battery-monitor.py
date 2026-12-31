#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read the X380 Yoga BAT0 energy interface at 15-second intervals."""
import argparse
import datetime
import time
from pathlib import Path

BATTERY = Path("/sys/class/power_supply/BAT0/uevent")


def sample(text, previous, design, now):
    fields = dict(line.split("=", 1) for line in text.splitlines() if "=" in line)

    def get(key):
        return fields["POWER_SUPPLY_" + key]

    status = get("STATUS")
    pct, uv, energy, full, nominal = (int(get(k)) for k in (
        "CAPACITY", "VOLTAGE_NOW", "ENERGY_NOW", "ENERGY_FULL", "ENERGY_FULL_DESIGN"))
    issues = []
    if not (0 <= pct <= 100 and 0 <= energy <= full and full > 0):
        issues.append("range")
    if not 10_000_000 <= uv <= 19_000_000:
        issues.append("voltage")
    if full > 0 and abs(100 * energy / full - pct) > 2:
        issues.append("ratio")
    if previous and now - previous[0] < 60 and abs(pct - previous[2]) > 5:
        issues.append("jump")
    if design is not None and nominal != design:
        issues.append("design")
    line = f"{status} {pct}% {uv / 1e6:.3f} V {energy / 1e6:.3f}/{full / 1e6:.3f} Wh"
    return (now, status, pct), nominal, line, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=int, default=30)
    args = parser.parse_args()
    if not 1 <= args.minutes <= 720:
        parser.error("Choose 1 to 720 minutes")
    stop = time.monotonic() + args.minutes * 60
    prev = baseline = None
    samples = bad = 0
    while time.monotonic() < stop:
        stamp = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        try:
            state, design, line, flags = sample(BATTERY.read_text(), prev, baseline, time.monotonic())
            samples += 1
            if baseline is None:
                baseline = design
            if flags or not prev or state[1:] != prev[1:]:
                print(stamp, line, ",".join(flags) or "ok", flush=True)
            prev = state
            bad += bool(flags)
        except (KeyError, ValueError, OSError) as exc:
            print(stamp, "Read error or unexpected units", exc, flush=True)
            bad += 1
            if not samples:
                break
        time.sleep(max(0, min(15, stop - time.monotonic())))
    print(f"Samples {samples}, flagged or unreadable {bad}")
    return int(bool(bad) or not samples)


if __name__ == "__main__":
    raise SystemExit(main())
