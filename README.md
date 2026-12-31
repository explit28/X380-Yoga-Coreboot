# Lenovo ThinkPad X380 Yoga — coreboot & EDK2

**26.12 series** · **16 GiB hardware tested** · **Editable EC version in Platform Setup** · 31 December 2026

[Build guide](Documentation/BUILD.md) · [Platform Setup](Documentation/PLATFORM-SETUP.md) · [Hardware](Documentation/HARDWARE-COMPATIBILITY.md) · [Battery diagnostics](Documentation/BATTERY.md) · [Changes](Documentation/RELEASE-NOTES.md) · [Deutsch](README.de.md)

<p align="center">
  <img src="https://github.com/user-attachments/assets/1c4089f3-9e29-48c0-89da-51a202832287" width="65%" alt="Lenovo ThinkPad X380 Yoga">
</p>

<p align="center">
<img width="2048" height="1090" alt="X380_Yoga_Mobo_SPI" src="https://github.com/user-attachments/assets/20094fcd-8565-4484-a2df-f47d98ea1e6d" />
</p>

*Lenovo ThinkPad X380 Yoga (top) and LA-F421P motherboard (bottom).*

The X380 Yoga originally booted with half its installed memory available. The [upstream board variant](https://github.com/coreboot/coreboot/tree/e28e52d7d54aef69f7c4400caed830d008406b39/src/mainboard/lenovo/sklkbl_thinkpad/variants/x380_yoga) at this revision chose a single SPD profile. This project reads the board straps, selects the matching DDR4 timings and reports the fitted components to the OS. It also brings up the WWAN PCIe port, improves battery readings and displays the Lenovo EC build ID alongside its release number.

## What changes on the Yoga

| Area | Result on the project machine | Details |
| --- | --- | --- |
| Soldered DDR4 | Two 8 GiB channels at 2400 MT/s. Six part numbers share three SPD profiles. | [Strap table](Documentation/MEMORY.md) |
| Platform Setup | **Devices → Version** opens an editable field with the detected default `R0SHT57W (1.41)` on this EC. | [Menu and SMBIOS](Documentation/PLATFORM-SETUP.md) |
| Battery | BAT0 reuses the unit read during battery identification. This avoids an unnecessary EC page switch on routine reads. | [Trace and tests](Documentation/BATTERY.md) |
| WWAN | A Fibocom L850-GL appeared as Intel XMM7360 on PCIe. Network registration is a separate test. | [Radio diagnostics](Documentation/HARDWARE-COMPATIBILITY.md#wwan) |
| Boot | EDK2 starts Arch Linux from NVMe. The local build workflow can add ReBIOS for optional SeaBIOS booting. | [Build choices](Documentation/BUILD.md#personal-builds) |

## Start here

This repository contains **four source patches** for one exact coreboot revision, a [configuration fragment](configs/x380-yoga-edk2.config), photographs and read-only checks. The public source can be prepared independently of any private profile. The [test record](Documentation/RELEASE-NOTES.md) separates observations on the laptop from checks of this exported series.

```bash
git clone https://github.com/explit28/X380-Yoga-Coreboot.git
cd X380-Yoga-Coreboot
sha256sum -c SHA256SUMS
```

Follow the [build guide](Documentation/BUILD.md) in a fresh checkout. If you already run this port, start with the [live checks](Documentation/HARDWARE-COMPATIBILITY.md#live-checks).

**Before any firmware update**, confirm your exact board and flash layout and prepare an external recovery path. Images from earlier experiments used different offsets. This project distributes no ROMs, device profiles, licensed firmware inputs or flashing scripts. Device identity stays local to the Python build workflow.

## Documentation & Manuals

- [Lenovo X380 Yoga Hardware Maintenance Manual (HMM) and User Guide](https://pcsupport.lenovo.com/us/en/products/laptops-and-netbooks/thinkpad-x-series-laptops/thinkpad-x380-yoga/20lj/document-userguide) — official Lenovo documentation for machine types 20LH and 20LJ.
- Compal STORM3 / LA-F421P Rev. 1.0 — motherboard schematic reference (not distributed here).
- [LA-F421P schematic and CAD boardview archive](https://enginerys.com/board/la-f421p/) · [Alternative boardview source](https://hanizet.com/board/la-f421p/) — external third-party references; download access and redistribution rights have not been verified.

## Source and credits

- [Original X380 Yoga port by Abdelkader Boudih](https://review.coreboot.org/c/coreboot/+/94130) and [coreboot board documentation](https://github.com/coreboot/coreboot/blob/e28e52d7d54aef69f7c4400caed830d008406b39/Documentation/mainboard/lenovo/skylake.md)
- [DDR4 review 98389](https://review.coreboot.org/c/coreboot/+/98389) · [Patch series](patches/26.12/) · [Source revisions](reference/SOURCES.md)
- [MrChromebox EDK2](https://github.com/MrChromebox/edk2/tree/7b08bcafb3e46df1a8164780efc3c687512eff88) · [ReBIOS](https://github.com/ReBIOS-Project/ReBIOS/releases/tag/v0.16.0) · [Related NEC VersaPro VX-2 project](https://github.com/explit28/NEC-VX2-Coreboot)
- [Reporting a problem](CONTRIBUTING.md) · [Licensing and photos](reference/SOURCES.md#licensing)

Independent community project by [ExPLIT](https://github.com/explit28). Lenovo and ThinkPad are trademarks of their respective owners.
