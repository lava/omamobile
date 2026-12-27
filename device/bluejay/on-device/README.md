<!-- SPDX-License-Identifier: MIT -->
# Files added by hand on one Pixel 6a

This branch collects what runs on a single retail Pixel 6a (G1AZG, MP1.0).
It isn't meant for merging as it is.

- **Kernel:** branch `on-device` of `lava/linux-omamobile`, built with
  `device/bluejay/kernel.config`.
- **Packages built from here:** `omamobile-shell` 0.2.190,
  `omamobile-device-bluejay` 0.1.0 and `omamobile-sensors` 0.2.5.
- **This folder:** files that no package owns yet, at their paths on the
  phone. `omamobile-aoc-start` and `omamobile-aoc.service` are raven's,
  unchanged.

| File | What for |
| --- | --- |
| `etc/modprobe.d/omamobile-aoc.conf` | AoC modules load only through the start script; the speaker amplifiers never load |
| `etc/modprobe.d/omamobile-bluejay.conf` | Wi-Fi and Bluetooth options |
| `etc/modprobe.d/omamobile-charger.conf` | 500 mA input limit from USB, temperature bands |
| `etc/systemd/system/omamobile-aoc.service` | starts the AoC at boot |
| `usr/bin/omamobile-aoc-start` | the hang-safe start script |

**Not here:** Google's Wi-Fi, Bluetooth and AoC firmware and the sensor
registry. They come from the phone's own factory image, with
`tools/extract-vendor-firmware -d bluejay`.

**Not working:** the magnetometer (omamobile #348). The speakers and
microphones are off: that work is untested and on neither branch.
