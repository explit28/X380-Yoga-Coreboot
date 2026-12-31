# BAT0 reporting on the X380 Yoga

[Overview](../README.md) · [ACPI patch](../patches/26.12/0003-x380-battery.patch) · [Monitor](../tools/battery-monitor.py)

## How the problem looked

A sudden low-battery warning could disappear when the power adapter was connected. The inconsistent values were already present in Linux BAT0 readings. Replacing the pack alone did not explain the reports. The issue also appeared with an original Lenovo battery.

These two excerpts come from separate discharge tests. Full energy was 47.23 Wh in both.

| Build | Time | Charge | Energy | Voltage | Power |
| --- | --- | ---: | ---: | ---: | ---: |
| 26.12-103 | 21:23:16 | 89% | 42.260 Wh | 16.716 V | 9.009 W |
| 26.12-103 | 21:23:31 | 9% | 4.221 Wh | 16.609 V | 0 W |
| 26.12-103 | 21:24:01 | 89% | 42.120 Wh | 16.678 V | 10.323 W |
| 26.12-104 | 21:46:57 | 81% | 38.460 Wh | 16.382 V | 9.730 W |
| 26.12-104 | 21:47:12 | 1215% | 573.760 Wh | 16.312 V | 0 W |
| 26.12-104 | 21:47:27 | 81% | 38.360 Wh | 16.379 V | 9.991 W |

The first sequence shows a factor-of-ten drop. In the second, the reported remaining energy exceeds the full energy by more than twelve times. Percentage and energy can agree with each other while both are physically implausible. The monitor therefore also looks for jumps, range errors and changes in design energy.

## What changed

1. **26.12-103** introduced a 20 ms wait after page selection in `BPAG`. The first trace shows that delay alone was insufficient.
2. **26.12-104** cached the power unit in `X0BU` during `BINX`, but still selected the management page during each status read. Large outliers persisted.
3. **26.12-105** changed `BSTA` to skip that page when the BAT0 unit is known. The dynamic page is still selected on each read. The recorded discharge went from 69% to 61% without an observed jump in that interval.
4. **26.12 export** keeps the three changes together. The upstream H8 query split moved the attach/detach handler to `queries_usbc.asl`. In `_Q4A`, the code resets the cache to `0xff` under `ECLK` before notifying BAT0. Other boards keep the original logic.

The sequence is consistent with occasional stale EC page data. The available observations cannot establish the exact controller timing. The patch changes reads of battery information. It does not change charge thresholds or filter low-battery warnings.

## Repeat the test

From this repository on Linux, first check the installed ACPI table. The first command checks for the cache marker only. For a stronger check install ACPICA tools and disassemble the live table.

```bash
sudo grep -ao 'X0BU' /sys/firmware/acpi/tables/DSDT
work=$(mktemp -d)
sudo cat /sys/firmware/acpi/tables/DSDT > "$work/dsdt.aml"
iasl -d "$work/dsdt.aml"
python3 tools/check-dsdt.py "$work/dsdt.dsl"
python3 tools/battery-monitor.py --minutes 120 | tee "$work/battery.log"
```

The monitor reads once every 15 seconds and prints status or percentage changes and anomalies. It expects energy-based BAT0 data like the reference pack. A change to charge-based units is reported for investigation. It does not inhibit sleep. Test unplugging, reconnecting AC, resume and a cold boot. Stop before the battery is depleted.

One apparent shutdown at 61% was a suspend request from GNOME's `gsd-power`. The configured inactivity timeout was 900 seconds. That is consistent with idle sleep, although the log does not identify the exact trigger.

```bash
sudo journalctl -b | grep -Ei 'suspend requested|PM: suspend|critical battery'
gsettings get org.gnome.settings-daemon.plugins.power sleep-inactive-battery-timeout
gsettings get org.gnome.settings-daemon.plugins.power sleep-inactive-battery-type
```
