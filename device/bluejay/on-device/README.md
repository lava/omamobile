<!-- SPDX-License-Identifier: MIT -->
# Files added by hand on one Pixel 6a

This branch collects what runs on a single retail Pixel 6a (G1AZG,
MP1.0). It isn't meant for merging as it is.

- **Kernel:** branch `on-device` of `lava/linux-omamobile`, built with
  `device/bluejay/kernel.config`. It has no sound card for the 6a yet.
- **This folder:** files that no package owns yet, at their paths on the
  phone. `omamobile-aoc-start` and `omamobile-aoc.service` are raven's,
  unchanged.

| File | What for |
| --- | --- |
| `etc/modprobe.d/omamobile-aoc.conf` | AoC modules load only through the start script, the speaker amplifiers only through `omamobile-speaker-protection` |
| `etc/modprobe.d/omamobile-bluejay-wireless.conf` | Wi-Fi and Bluetooth options; not named `omamobile-bluejay.conf`, which in `/etc` would hide the package's file |
| `etc/modprobe.d/omamobile-charger.conf` | 500 mA input limit from USB, temperature bands |
| `etc/systemd/system/omamobile-aoc.service` | starts the AoC at boot |
| `usr/bin/omamobile-aoc-start` | the hang-safe start script |

**Speakers:** keep them at stage media, the default, and run them only with
the protection firmware and the phone's own factory calibration.

**Not here:** Google's Wi-Fi, Bluetooth, AoC and speaker firmware and the
sensor registry. They come from the phone's own factory image, with
`tools/extract-vendor-firmware -d bluejay`.

**Not working:** the magnetometer (omamobile #348).
