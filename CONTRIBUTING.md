# Reporting an X380 Yoga problem

Use a short description of the symptom. Add the source revision, patch numbers, EDK2 revision, board type, RAM capacity, OS and whether the issue appeared during cold boot, reboot or resume. Specify what you expected and how someone could reproduce the observation.

For battery issues, attach a few lines from the [monitor](tools/battery-monitor.py) around the jump. For memory issues, include only part numbers, capacity, speed and channel locators. For the setup field, report the detected EC build ID, Type 0 revision, Type 11 EC string and any manual edit.

**Keep personal data private.** Do not upload a ROM, a complete DMI dump, a terminal history, a device profile or a full boot log. Check photos for barcodes, serial numbers, UUIDs, network addresses and reflections. A configuration can include device paths and unique identifiers.

For code changes, include the base commit and report precisely which checks passed. Separate source checks, successful builds and hardware observations. A successful build alone does not establish that a device can boot.
