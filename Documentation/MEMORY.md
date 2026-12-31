# Soldered DDR4 on the X380 Yoga

[Overview](../README.md) · [Patch 1](../patches/26.12/0001-x380-ddr4.patch) · [Gerrit 98389](https://review.coreboot.org/c/coreboot/+/98389)

## Why the first boot showed 8 GiB

Linux initially showed 7.66 GiB usable. SMBIOS reported two 4 GiB channels. In the pinned upstream tree, both channels pointed at SPD slot 0 with a single entry, `spd-12.hex`. The test board has Samsung K4AAG165WB-MCRC chips. With the right profile the system reports two 8 GiB channels. Changing a displayed part number alone cannot correct memory initialization.

## Reading the board

Romstage samples `GPP_F16` through `GPP_F19` as MEMORYID bits 0 through 3. `GPP_F20` selects the second channel. If high, channel 1 receives the same SPD pointer as channel 0. If low, the second pointer is zero. An unlisted ID stops initialization. Verify the chip markings before adding a mapping.

| MEMORYID | Manufacturer | Package marking or part | CBFS index | DDR4 set 0 |
| --- | --- | --- | --- | --- |
| 0x7 | Micron | MT40A512M16JY-083E:B | 0 | spd-12.hex |
| 0xb | SK hynix | H5ANAG6NAMR-UHC | 2 | spd-16.hex |
| 0xc | Micron | MT40A1G16WBU-083E:B | 1 | spd-13.hex |
| 0xd | SK hynix | H5AN8G6NAFR-UHC | 0 | spd-12.hex |
| 0xe | Samsung | K4AAG165WB-MCRC | 1 | spd-13.hex |
| 0xf | Samsung | K4A8G165WC-BCRC | 0 | spd-12.hex |

The six mappings describe supported inputs in code. The physical result recorded here covers the 16 GiB Samsung unit. Ramstage reads the ID again and fills the manufacturer and part number for populated CBMEM entries. It leaves the capacity and training results to the memory controller. For example, Micron and Samsung share index 1. Seeing that index alone cannot identify the package.

## Verify the build

From the patched coreboot checkout, regenerate the two tables in a disposable copy if needed. The generator uses its TGL DDR4 data set for this Kaby Lake-R board.

```bash
m=src/mainboard/lenovo/sklkbl_thinkpad/variants/x380_yoga/memory
make -C util/spd_tools
util/spd_tools/bin/part_id_gen TGL ddr4 "$m" "$m/mem_parts_used.txt"
git diff -- "$m"
```

After the local source commit, regeneration should leave the directory unchanged. With the configured 512-byte SPD size, three profiles occupy 1536 bytes. Check their **contents and order** with the verifier in the [build guide](BUILD.md#check-the-output).

On the machine, inspect Type 17 and compare both locators to physical population. Run a full memory diagnostic after any initialization change, then cold boot and test suspend/resume. A photograph of the first pass only establishes that the diagnostic started.
