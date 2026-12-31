# Lenovo ThinkPad X380 Yoga mit coreboot

[English](README.md) · [Bauanleitung](Documentation/BUILD.md) · [Kompatibilität](Documentation/HARDWARE-COMPATIBILITY.md) · [Änderungen](Documentation/RELEASE-NOTES.md)

Auf dem Testgerät mit i7-8650U erkannte die ursprüngliche Konfiguration nur 8 der verlöteten 16 GiB. Die Speichererkennung liest jetzt die Bestückung über fünf GPIOs aus. Linux meldet zwei Kanäle mit je 8 GiB bei 2400 MT/s.

<p align="center">
  <img src="https://github.com/user-attachments/assets/1c4089f3-9e29-48c0-89da-51a202832287" width="65%" alt="Lenovo ThinkPad X380 Yoga">
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/0b2c4ca6-2524-4605-ba88-a64fea172049" width="100%" alt="LA-F421P motherboard">
</p>

*Lenovo ThinkPad X380 Yoga (oben) und LA-F421P-Mainboard (unten).*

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
