# 26.12 source series · 31 December 2026

[Overview](../README.md) · [Build guide](BUILD.md) · [References](../reference/SOURCES.md)

This is a public reconstruction of the board changes with device personalization removed. The following entries distinguish results from the owner's development machine from validation of the distributed files.

## Hardware observations

| Stage | Result |
| --- | --- |
| Early 26.09 work | Fixed SPD reported 8 GiB. Testing the matching profile gave 16 GiB. This led to the strap-based [memory patch](MEMORY.md). |
| 26.12-68 | PCIe WWAN work enabled inspection of the XMM7360 endpoint. |
| 26.12-103 through 105 | Three [battery experiments](BATTERY.md) narrowed the problem to unnecessary page switching. |
| 26.12-113 | A later machine reading showed a Li-poly pack with 51 Wh design energy. |
| 26.12-202 | The H8 log showed the EC build ID, but SMBIOS Type 0 still reported 0.0. |
| EC menu V3 | The owner confirmed the editable field and desired appearance after testing V3. The final short build number was not recorded. |

## Patch order

| Patch | Files and behaviour |
| --- | --- |
| [01 · DDR4](../patches/26.12/0001-x380-ddr4.patch) | GPIO straps, channel selection, generated SPD sources and CBMEM identification from review 98389 |
| [02 · WWAN](../patches/26.12/0002-x380-wwan.patch) | RP12, GPP_B6 clock request and the X380-only hardware switch selection |
| [03 · Battery](../patches/26.12/0003-x380-battery.patch) | 20 ms page delay, cached BAT0 unit and invalidation on attach/detach |
| [04 · EC revision](../patches/26.12/0004-x380-ec-version.patch) | SMBIOS Type 0, Type 11 and an editable setup field keyed by EC ID |

## Export checks

- Applied all four patches to a clean source snapshot of `e28e52d7d54aef69f7c4400caed830d008406b39` and compared all 15 resulting files. The staged source diff passed whitespace checks.
- Ran `make olddefconfig` on the public fragment and verified the board, EDK2, SMMSTORE, H8 radio switch selection and CFR settings.
- Regenerated both memory tables with `part_id_gen` and compared them byte for byte. Verified all three records of the generated 1536-byte SPD against the [reference hashes](../reference/SPD.txt).
- Built the H8, CFR, board EC and GPIO objects with the host compiler. Compiled and disassembled the DSDT with iASL 20250404. Checked the battery code and confirmed that WLSW returns One.
- Simulated 25 mapped EC IDs, eight unknown or malformed IDs and 25 generic H8 cases. Checked the serialized menu field, defaults and SMBIOS outputs.

These checks used a host toolchain for component tests. The full public image has not been built or flashed as a separate release. The archive excludes the private branch and machine-specific firmware inputs. The project makes no stability claim across all board variants.

## Repeat the offline tool tests

From the repository root, run `python3 -B -m unittest discover -s tests -v`. The tests cover the original capacity jumps, invalid voltage and energy readings, missing telemetry, swapped or incomplete SPD records and missing ACPI markers. They use synthetic inputs and redacted measurements.
