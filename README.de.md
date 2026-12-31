# Lenovo ThinkPad X380 Yoga mit coreboot

[English](README.md) · [Bauanleitung](Documentation/BUILD.md) · [Kompatibilität](Documentation/HARDWARE-COMPATIBILITY.md) · [Änderungen](Documentation/RELEASE-NOTES.md)

Auf dem Testgerät mit i7-8650U erkannte die ursprüngliche Konfiguration nur 8 der verlöteten 16 GiB. Die Speichererkennung liest jetzt die Bestückung über fünf GPIOs aus. Linux meldet zwei Kanäle mit je 8 GiB bei 2400 MT/s.

<p align="center">
  <img src="https://github.com/user-attachments/assets/1c4089f3-9e29-48c0-89da-51a202832287" width="65%" alt="Lenovo ThinkPad X380 Yoga">
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/20094fcd-8565-4484-a2df-f47d98ea1e6d" width="100%" alt="LA-F421P-Mainboard mit markiertem Main-BIOS- und Thunderbolt-SPI-Flash">
</p>

*Lenovo ThinkPad X380 Yoga (oben) und LA-F421P-Mainboard mit markierten SPI-Flash-Bausteinen U49 (Main BIOS) und UT2 (Thunderbolt) (unten).*

## Was die vier Patches ändern

1. **DDR4** – Sechs Speicherbausteine verwenden drei SPD-Profile. Die [Zuordnung](Documentation/MEMORY.md) erklärt, weshalb der Profilindex allein den Hersteller nicht verrät.
2. **WWAN** – Der PCIe-Port RP12 versorgt den WWAN-Steckplatz. Die Firmware berücksichtigt, dass das Yoga keinen mechanischen Funkschalter hat. Der Nachweis einer Mobilfunkverbindung steht noch aus.
3. **Akku** – Die Firmware merkt sich die Einheit der BAT0-Messwerte und spart einen Seitenwechsel im Embedded Controller. Der [Messleitfaden](Documentation/BATTERY.md) zeigt die früheren Ausreißer und den Test nach dem Update.
4. **EC-Version** – Unter **Platform Setup → Devices → Version** steht auf dem Testgerät wieder ein editierbares Feld mit `R0SHT57W (1.41)`. Eine Eingabe dort ändert nur den gespeicherten Menüwert. Die EC-Firmware und die von SMBIOS gemeldete Version bleiben unverändert.

## Auf dem Yoga prüfen

```bash
sudo dmidecode -s bios-version
sudo dmidecode -t 0 | grep -i 'Embedded Controller'
sudo dmidecode -t 11 | grep -i 'Embedded Controller'
sudo dmidecode -t 17 | grep -E 'Size:|Manufacturer:|Part Number:|Configured Memory Speed:'
python3 tools/battery-monitor.py --minutes 30
```

Der Monitor liest den Akku alle 15 Sekunden und zeigt Änderungen sowie auffällige Messwerte. Er hält das Gerät nicht wach. Ein einzelner Test kann sporadische Fehler übersehen.

## Öffentlicher Quellcode und private Geräteprofile

Die [englische Anleitung](Documentation/BUILD.md) beschreibt den Aufbau in einem separaten coreboot-Verzeichnis. Die persönliche Zuordnung von Seriennummer, Modell, SKU, Mainboard-Seriennummer und UUID erfolgt lokal mit `coreboot-profile.py`. Das öffentliche Konfigurationsfragment ersetzt keine geprüfte Gerätekonfiguration.

**Kein fertiges ROM enthalten.** Bei früheren Builds lagen die Flashbereiche an unterschiedlichen Adressen. Vor jedem Update müssen Position und Größe auf dem Gerät und im neuen Image übereinstimmen. Bewahre die Sicherung des eigenen Chips und die Geräteprofile privat auf.

## Dokumentation und Handbücher

- [Lenovo X380 Yoga – Hardware Maintenance Manual (HMM) und Benutzerhandbuch](https://pcsupport.lenovo.com/us/en/products/laptops-and-netbooks/thinkpad-x-series-laptops/thinkpad-x380-yoga/20lj/document-userguide) – offizielle Lenovo-Dokumentation für die Maschinentypen 20LH und 20LJ.
- Compal STORM3 / LA-F421P Rev. 1.0 – Mainboard-Schaltplan (hier nicht bereitgestellt).
- [LA-F421P – Schaltplan und CAD-Boardview](https://enginerys.com/board/la-f421p/) · [Alternative Boardview-Quelle](https://hanizet.com/board/la-f421p/) – externe Drittanbieter; Downloadzugang und Weiterverbreitungsrechte wurden nicht überprüft.
