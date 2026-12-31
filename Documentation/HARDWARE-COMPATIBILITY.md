# Hardware and validation

[Overview](../README.md) · [Memory](MEMORY.md) · [Battery](BATTERY.md) · [Platform Setup](PLATFORM-SETUP.md)

The main development system is a ThinkPad X380 Yoga with a Core i7-8650U, Intel UHD Graphics 620, 16 GiB soldered DDR4, a Full HD panel and a 16 MiB SPI device. A separate 8 GiB machine was available as a reference. A result below belongs to the tested configuration unless stated otherwise.

| Component | Evidence | What remains to check |
| --- | --- | --- |
| NVMe and UEFI | Arch Linux booted from the internal NVMe drive with EDK2. | Other drive models and boot paths |
| Internal display | 1920 × 1080 desktop under GNOME and Wayland. The i915 log reported 337.5 MHz CDCLK. | External displays and docking |
| DDR4 | 2 × 8 GiB at 2400 MT/s, Samsung memory identification and Memtest86+ startup | Other strap combinations on physical boards |
| Battery | BAT0 reported Li-poly and 51 Wh design energy on the reference pack. | Extended charge and discharge cycles on additional machines |
| EC reporting | Owner confirmed the editable **Devices → Version** field after V3. | Additional EC releases on real hardware |
| Wireless LAN | Wi-Fi used for network access and SSH. | Other WLAN cards |
| Bluetooth, camera, pen and touch | USB enumeration observed. | Full functional testing and tablet transitions |
| Fingerprint | Validity 138a:009d returned a match with python-validity and open-fprintd. GNOME login was intermittent. | Reliable unlock after reboot and resume |
| Suspend | Kernel entered deep sleep and the machine resumed during testing. | Repeat cycles and shutdown/reboot reliability |
| Thunderbolt | The base board definition uses RP9. This series leaves it unchanged. | Dock hotplug and external PCIe devices |
| Audio | The original port reports CX8200 audio working. | Playback, microphone and jack detection on this exported series |

## Live checks

Read these outputs locally. Review logs and photographs before sharing them.

```bash
sudo dmidecode -s bios-version
sudo dmidecode -t 17 | grep -E 'Size:|Locator:|Manufacturer:|Part Number:|Configured Memory Speed:'
free -h
sudo dmidecode -t 11 | grep -i 'Embedded Controller'
sudo journalctl -b -k | grep -Ei 'ACPI.*error|thermal|i915.*error|battery'
```

A boot version string can refer to more than one locally built image. Keep the upstream commit, ordered patch checksums, payload revision, private configuration and image SHA-256 together.

## WWAN

[Patch 2](../patches/26.12/0002-x380-wwan.patch) enables one lane at RP12. It assigns CLKREQ and clock source 1 using index 11 and sets GPP_B6 to native function 1. The existing USB path is separate. The Yoga also selects `H8_NO_WLAN_SWITCH` so the H8 `WLSW` method reports the absent mechanical switch as on.

```bash
lspci -nnk -d 8086:7360
rfkill list
ls -l /dev/wwan*
mmcli -L
```

Check one layer at a time. An Intel XMM7360 in PCI enumeration confirms that the host sees the device. Inspect the bound driver and ports next. A ModemManager entry, SIM readiness, network registration and a working data session are additional milestones. Some of these checks require optional Linux utilities. A different modem can use a different transport.

The project observed PCI enumeration and later WWAN ports. Neither establishes working mobile data. Never publish SIM, subscriber or modem identifiers in a bug report.
