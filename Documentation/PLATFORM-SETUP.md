# EDK2 Platform Setup

[Overview](../README.md) · [EC patch](../patches/26.12/0004-x380-ec-version.patch) · [Source revisions](../reference/SOURCES.md)

With the supplied configuration, press **Esc** during firmware startup. Open the setup utility, then **Platform Setup → Devices → Version**. An OS boot menu such as systemd-boot appears later.

On the test machine the field opens for editing and initially contains **`R0SHT57W (1.41)`**. The second character is a zero. The board reads the EC ID during boot. The displayed value is a setup preference. Saving a different string changes neither the controller firmware nor the SMBIOS report.

## Three places to check

| Interface | Expected on the test EC | What it reads |
| --- | --- | --- |
| Devices → Version | `R0SHT57W (1.41)` before any manual edit | Editable EDK2 string, initialized with the board default |
| SMBIOS Type 0 | `Embedded Controller Firmware Revision: 1.41` | Numeric major and minor release bytes |
| SMBIOS Type 11 | `IBM ThinkPad Embedded Controller -[R0SHT57W (1.41)]-` | OEM string built from the detected ID and release |

```bash
sudo dmidecode -t 0 | grep -i 'Embedded Controller'
sudo dmidecode -t 11 | grep -i 'Embedded Controller'
sudo cbmem -c | grep -i 'H8: EC'
sudo cbmem -r 43425442 | strings | grep -E 'ec_version_|R0SHT|The EC firmware version'
```

The boot log can still show `R0SHT57W-0.0, Version 1.01E`. The suffix and the second version come from different H8 fields. The 25-entry lookup matches the **entire eight-character ID** and returns Lenovo's ECP release. For example, `R0SHT35W` maps to 1.19 and `R0SHT57W` to 1.41. An unmapped ID remains visible as an ID and Type 0 uses unknown release bytes. The buffer reserves the ninth byte for a terminator.

## Why the first two approaches changed

| Iteration | Observation | Decision |
| --- | --- | --- |
| First version | SMBIOS was corrected, but the read-only, volatile setup field appeared empty on the test machine. | Keep the SMBIOS implementation. The exact cause of the empty value was not isolated. |
| Second version | A comment displayed the detected string. | The row could no longer be edited. |
| Final version | The owner confirmed the normal editable field and desired text. | Use the standard H8 `SM_DECLARE_VARCHAR` with its original label and help text. |

[EDK2 initializes a variable only when missing](https://github.com/MrChromebox/edk2/blob/7b08bcafb3e46df1a8164780efc3c687512eff88/UefiPayloadPkg/CfrSetupMenuDxe/SetupMenuCfr.c#L406-L434). The Yoga uses `ec_version_R0SHT57W` for this EC instead of reusing the old generic key. Existing edits can persist for that build ID. If the menu differs from Type 11, check the installed build and the saved value first. Avoid clearing all UEFI settings to fix one field.

## Other forms

The board definitions contain **System** options for CPU, graphics, PCIe, power and virtualization. The H8 definitions add **Power**, **Devices**, **Keyboard/Mouse** and **Other**. The firmware hides some entries depending on device presence and configuration. Do not copy settings from another model. The release lookup changes the EC version display only.
