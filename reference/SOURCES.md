# Sources and scope

[Overview](../README.md) · [Test record](../Documentation/RELEASE-NOTES.md)

## Firmware references

| Source | Use in this project |
| --- | --- |
| [coreboot e28e52d7d5](https://github.com/coreboot/coreboot/tree/e28e52d7d54aef69f7c4400caed830d008406b39) | Fixed source base for all four patches, 30 December 2026 |
| [Original X380 Yoga port](https://review.coreboot.org/c/coreboot/+/94130) | Board-level starting point. The original test report covers 8 GiB. |
| [DDR4 review 98389, patch set 1](https://review.coreboot.org/c/coreboot/+/98389/1) | Revision `b51adb2a175984315e2ba85cdc5649babf0443f2`. Patch 1 carries the source diff. The review was open when checked on 31 December 2026. |
| [USB-C query split 98565](https://review.coreboot.org/c/coreboot/+/98565) | The BAT0 attach/detach handler for this board is in `queries_usbc.asl`. |
| [Lenovo DS502333](https://support.lenovo.com/us/en/downloads/ds502333) | X380 Yoga ECP ID mapping in the project source, based on the 24 April 2025 release table. |
| [H8 setup defaults](https://github.com/coreboot/coreboot/blob/e28e52d7d54aef69f7c4400caed830d008406b39/src/ec/lenovo/h8/cfr.c) | Standard Version label and editable string control |
| [EDK2 setup implementation](https://github.com/MrChromebox/edk2/blob/7b08bcafb3e46df1a8164780efc3c687512eff88/UefiPayloadPkg/CfrSetupMenuDxe/SetupMenuCfr.c#L919-L1016) | UEFI variable and HII string behaviour, pinned revision dated 20 November 2026 |
| [ReBIOS v0.16.0](https://github.com/ReBIOS-Project/ReBIOS/releases/tag/v0.16.0) | Optional legacy boot application used in the separate local workflow |

The public series was assembled from the submitted memory diff, the project WWAN and H8 switch changes, the battery V3 revisions adapted to the USB-C query split, and the final EC display code. The battery traces, boot observations and photographs are project records. No machine-specific Git history or compiled image is distributed.

## Licensing

Code in this repository is provided under the [GNU GPL version 2](../COPYING) unless marked otherwise. Existing upstream files retain their SPDX notices and copyrights, including GPL-2.0-or-later notices in generated memory files. The photographs are contributed by ExPLIT for this documentation and are separate from the software license. External projects and firmware inputs retain their own terms.
