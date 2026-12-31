# SPDX-License-Identifier: GPL-2.0-only
"""Offline regression tests. No access to sysfs or a firmware image required."""
import runpy
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sample = runpy.run_path(str(TOOLS / "battery-monitor.py"))["sample"]
check_dsl = runpy.run_path(str(TOOLS / "check-dsdt.py"))["check_dsl"]
verify = runpy.run_path(str(TOOLS / "check-spd.py"))["verify"]


def reading(pct, energy):
    return f"""POWER_SUPPLY_STATUS=Discharging
POWER_SUPPLY_CAPACITY={pct}
POWER_SUPPLY_VOLTAGE_NOW=16609000
POWER_SUPPLY_ENERGY_NOW={energy}
POWER_SUPPLY_ENERGY_FULL=47230000
POWER_SUPPLY_ENERGY_FULL_DESIGN=51000000
POWER_SUPPLY_SERIAL_NUMBER=REDACTED"""


class Monitor(unittest.TestCase):
    def test_factor_ten_jump(self):
        prev, design, line, flags = sample(reading(89, 42260000), None, None, 0)
        self.assertEqual(flags, [])
        self.assertNotIn("REDACTED", line)
        self.assertIn("jump", sample(reading(9, 4221000), prev, design, 15)[3])

    def test_impossible_energy(self):
        self.assertIn("range", sample(reading(1215, 573760000), None, None, 1)[3])

    def test_voltage_design_and_ratio(self):
        data = reading(80, 42260000).replace("16609000", "255000")
        self.assertEqual(set(sample(data, None, 44840000, 0)[3]), {"voltage", "design", "ratio"})

    def test_missing_values(self):
        with self.assertRaises(KeyError):
            sample("", None, None, 0)


class Tables(unittest.TestCase):
    def test_spd_records(self):
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / "spd/ddr4/set-0"
            directory.mkdir(parents=True)
            data = b""
            for i in (12, 13, 16):
                record = bytes([i]) * 512
                (directory / f"spd-{i}.hex").write_text(record.hex())
                data += record
            verify(Path(root), data)
            for bad in (data[:-1], data[512:] + data[:512]):
                with self.assertRaises(ValueError):
                    verify(Path(root), bad)

    def test_acpi_markers(self):
        text = """
        Name (X0BU, 0xFF)
        Method (BPAG, 1) { Sleep (0x14) }
        Method (BSTA, 4) {
            If (((Arg0 == Zero) && (X0BU != 0xFF))) { Local1 = X0BU }
            Else { BPAG ((Arg0 | One)) Local1 = BAMA }
            BPAG (Arg0)
        }
        Method (BINX, 2) { X0BU = Local0 }
        Method (_Q4A, 0) {
            Acquire (ECLK, 0xFFFF) X0BU = 0xFF Release (ECLK) Notify (BAT0, 0x81)
        }
        """
        check_dsl(text)
        for marker in ("X0BU = 0xFF", "Sleep (0x14)", "Local1 = X0BU", "X0BU = Local0"):
            with self.assertRaises(ValueError):
                check_dsl(text.replace(marker, "/* " + marker + " */"))
