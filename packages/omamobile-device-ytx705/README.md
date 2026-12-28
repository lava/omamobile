<!-- SPDX-License-Identifier: MIT -->
# omamobile-device-ytx705

Omamobile support for the Lenovo Yoga Smart Tab (YT-X705F, Snapdragon 439). Early
bring-up, RAM-only: see [the port notes](../../device/ytx705/NOTES.md).

- `hypr/device.lua`: landscape on the kickstand, with the same transform for touch.
  Needs a kernel whose device tree inverts both touch axes.
- `vendor/udev`: storage guard. The whole eMMC and its boot areas are inaccessible, and
  desktop automounters see only `userdata`.
- `vendor/systemd`, `vendor/NetworkManager`: USB networking, the power key, and system
  suspend off until it is tested.
- `ucm2`: the built-in speakers, with a capped level. Needs a kernel that describes them.
- `uwsm/env.d`: Chromium without GPU rasterization, which hangs in Mesa's shader compiler.
- `src/reboot-to.c`, `bin/omamobile-setup-system`: as in the other device packages.

The GPU and Wi-Fi firmware is not included; it comes from the tablet's own partitions.
