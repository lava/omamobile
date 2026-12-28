<!-- SPDX-License-Identifier: MIT -->
# Lenovo Yoga Smart Tab (YT-X705F/L/X, `ytx705`): bring-up notes

Started 2026-12-27. Nothing has been run on our tablet yet. "Reported" means someone else's
result on their own tablet; "checked" means we read it in source or in the stock device tree.

Lenovo has no separate code name: Android's device name is the model number and the vendor
kernel calls the board `P407`. `ytx705` covers all three variants, as in the TWRP tree.

## Hardware

| Part | What it is | Source |
| --- | --- | --- |
| SoC | Snapdragon 439 (SDM439, msm-id 353), 8x Cortex-A53, Adreno 505, arm64 | checked, stock DT |
| PMICs | PM8953 + PMI632 | checked, stock DT |
| Panel | BOE 1200x1920 with FocalTech FT8201, 4-lane DSI video, mounted upside down | checked / reported |
| Touch | FT8201 at I2C 0x38 (78b7000), IRQ GPIO 65, reset GPIO 64 | checked |
| Speakers | 2x TI TAS2562. Left 0x4e, right 0x4c in the shipped DT; the vendor source has 0x4c and 0x4f, so probe the bus | checked |
| Microphones | The stock DT has DSP Group DBMD2 and DBMD4 voice DSPs on SPI (`spi@7af8000`, own firmware files), and digital mic pins on GPIO 89/90 (`dmic0`). Which mics go where is unknown | checked, stock DT |
| Fuel gauge | TI BQ27541 at I2C 0x55 (78b6000) | checked |
| Charging | PMI632, plus SMB1355 parallel charger nodes at 0x08 and 0x0c | checked, fitted chips unknown |
| Cameras | Rear Samsung S5K4H7, front S5KC505A | checked |
| Wi-Fi/BT | WCNSS with WCN3680 or WCN3660B: the two ports disagree | reported |
| Storage | eMMC, single slot (no A/B), microSD card detect on GPIO 67 | reported / checked |
| Keys | Volume up GPIO 91, volume down PM8953 RESIN, power PM8953 PON | checked / reported |

The variants are X705F (Wi-Fi), X705L (LTE) and X705X. The stock DTBO has board-ids
`<8 1>`, `<8 2>` and `<8 3>` with the same nodes for all the parts above.

## What already exists

1. **s1makof/yoga-tab-postmarketos** (X705X, 2026-10-22). Reported working: panel, brightness,
   touch, GPU up to 450 MHz, Wi-Fi on 2.4 and 5 GHz. Not working: audio, cameras, auto-rotate.
   Untested: Bluetooth, LTE, suspend. 27 kernel patches on msm89x7-mainline 7.1.3.
2. **BenMacha/postmarketos-lenovo-ytx705** (X705L, 2026-10-27). Its own DSI attempt stays black, so it
   uses the bootloader framebuffer. Useful for its documented boot chain, including a RAM-only boot.
3. **Vendor kernel 4.9** (Lenovo-TB-X505X). It contains this tablet as board `p407`: the panel, touch,
   amp, gauge and SD GPIOs match the shipped stock DTBO.
4. **Omamobile** has no Yoga Smart Tab port and no SDM439 device tree. Its closest relative is the
   Moto G6 Play (`jeter`, MSM8920). Kernels outside `linux-omamobile` are accepted for ports in progress.

## Plan

1. **Identify and back up.** Confirm the variant and stock build, unlock, boot lk2nd from RAM, copy every
   partition except `userdata`.
2. **First light from RAM.** 7.1.3 kernel + 27 patches, booted through lk2nd without flashing.
3. **Omarchy root.** Arch Linux ARM + Omamobile packages, first on a microSD card if possible.
4. **Forward-port** the kernel series to Omamobile's 7.3 tree and clean it up for submission.
5. **Remaining hardware**, in the order below.

## Open work

| # | Item | State | Size |
| --- | --- | --- | --- |
| 1 | X705F/L support in the DTS | The good display port was tested on X705X only | small |
| 2 | Kernel on 7.3 | 7.3 has `msm8937.dtsi`, but lacks SDM439 itself: `sdm439.dtsi`, RPM power domains, CPU clocks, GPU IOMMU, 12nm DSI PHY and panel driver. The commits are in msm89x7-mainline `v7.1.3-r1` | large |
| 3 | Squash the display series | 27 patches include debug steps that later ones remove | medium |
| 4 | Mesa with freedreno | Omamobile's Mesa has no Adreno driver; open PRs #500, #1140, #1514 | build only |
| 5 | Hyprland on Adreno 505 | GNOME is reported to work; no Hyprland result found for this GPU | test |
| 6 | eMMC storage guard | Omamobile PR #1072, still open; needed before eMMC is writable | small |
| 7 | Single-slot policy entry | Omamobile requires a CONTRIBUTING 3.1 entry before any flash | docs |
| 8 | Device descriptor and package | `device/<codename>/` and `omamobile-device-<codename>` | medium |
| 9 | Fuel gauge | `bq27xxx` driver is in mainline; needs a DT node. The port estimates charge from voltage | small |
| 10 | Charging | Find out who controls it under mainline. Do before long unattended runs | medium |
| 11 | Speakers | `tas2562` driver is in mainline; needs ADSP, MI2S routing and a sound card node | medium |
| 12 | Microphones | Try the `dmic0` path first; mics behind the DBMD2/DBMD4 DSPs need a driver port from the vendor kernel plus firmware from the tablet | large |
| 13 | Auto-rotate, light sensor | Not in the stock DT, so probably behind the ADSP sensor core | medium |
| 14 | Suspend | Untested with the real display driver | medium |
| 15 | Bluetooth | Untested | small |
| 16 | Cameras | No driver for either sensor in the 7.3 tree | large |

## Safety

- `fastboot oem unlock-go` wipes the tablet. `fastboot flashing unlock` is reported to be refused.
- Back up before the first flash. `persist`, `modemst1`, `modemst2`, `fsg` hold IMEI and calibration:
  keep them private and never write them.
- Never relock the bootloader with a non-stock image installed.
- Fastboot: from power off, hold Volume Down + Power.
- s1makof's route overwrites `dtbo`. BenMacha's repacked lk2nd does not, so we use that one first.
- Way back: the backed-up `boot` and `dtbo`, or Lenovo's Rescue and Smart Assistant on Windows.

## Sources

- <https://github.com/s1makof/yoga-tab-postmarketos> (kernel patches in the `v0.1-beta` release)
- <https://github.com/BenMacha/postmarketos-lenovo-ytx705>
- <https://github.com/msm89x7-mainline/linux>, tag `v7.1.3-r1`
- <https://github.com/Lenovo-TB-X505X/android_kernel_lenovo_TB-X505X>, board `p407`
- <https://github.com/burn-sie/twrp_device_lenovo_YTX705> (stock kernel and DTBO)

## First boot on a YT-X705F (2026-12-27)

Unit: YT-X705F (EEA), 4 GB RAM, stock build `YT-X705F_S001137_220721_ROW`.

- Unlock: `fastboot oem unlock-go`; the tablet wipes itself and boots with state `orange`.
- The stock aboot picks base DTB 5 and DTBO entry 21 (board-id `<8 1>`).
- lk2nd (8b46487c, msm8952, built with `LK2ND_QCDTBS=` and repacked with the stock
  base DTB) starts with `fastboot boot`; nothing is flashed. It reports the panel
  `mdss_dsi_boe_ft8201_1200p_video`.
- All partitions except userdata were read back with `fastboot fetch` from lk2nd.
  `boot` needs the `lk2nd` pseudo-partition prepended.
- Linux 7.1.3 (msm89x7 v7.1.3-r1 plus the 27 s1makof patches) boots from lk2nd with a
  RAM-only initramfs: 8 CPUs, 3.7 GB RAM, eMMC in HS400, USB gadget serial.
- Display: the msm driver and the FT8201 panel show a correct test pattern at 1200x1920.
- Touch: works, loaded after the display driver. Untested in the other order.
- Orientation: the panel is mounted upside down. The DT says `rotation = <180>` and the
  touch axes are upright, so touch is 180 degrees from the raw framebuffer. Hyprland
  needs matching monitor and touch transforms; landscape on the kickstand needs another
  90 degrees.
- GPU (Adreno 505): the tablet reset when the GPU was used again after its first
  runtime suspend. Mainline a5xx skips the zap shader resume call only for the Adreno
  506; the downstream driver sets `ADRENO_CPZ_RETENTION` for the 505 too. With the 505
  added to that check, kmscube runs through repeated suspends and pinned at 300 and
  450 MHz (Mesa 25.1.9, freedreno FD505).
- GPU firmware comes from the tablet's own vendor partition: `a530_pm4.fw`,
  `a530_pfp.fw` and `a506_zap.*`.
- Wi-Fi: wcn36xx starts with `wcnss.*` from the modem partition and the NV file from
  persist (the copy in vendor is only a link). A scan sees 2.4 and 5 GHz networks.
  Connecting to a network works in the full system.
- Battery: the port's `adc-battery` node binds to `generic-adc-battery`. The voltage is
  plausible, the percentage is not (11-14 % where Android said 58 %).
- Charging does not work: with 5 V on USB the battery voltage falls slowly. The status
  says "Charging" anyway, so do not trust it. The device tree has no PMI632 charger node.
- lk2nd's default ramdisk address (0x83600000) leaves about 36 MB before protected
  memory. Larger RAM-only images need another address; 0xb4000000 works.
- Hyprland 0.49 (Alpine 3.22, Mesa 25.1.9) runs with rounding, blur, shadows and
  animations, without GPU errors. Omamobile's own Hyprland and Mesa versions are untested.
- Landscape on the kickstand: monitor `transform, 3` with `input:touchdevice:transform = 1`.
  Checked by eye and by tapping: the picture is upright and touch matches it.
- The full Omamobile 0.1.0 image runs with its root disk served over USB (NBD), kernel
  7.1.3: desktop, touch and Wi-Fi work. The internal storage stays read-only.
- ufw needs these kernel modules, all in `kernel/configs/omamobile.config` but not in the
  7.1.3 port's config: `IP6_NF_MATCH_RT` and `NETFILTER_XT_MATCH_{LIMIT,HL,STATE,OWNER,RECENT}`.
  Without them the first-boot step "services and firewall" fails, the SSH rule is never
  saved and incoming connections stay blocked. With them ufw stops and starts cleanly
  and SSH works on `usb0`.
- Bluetooth: `hci0` powers on and a scan finds devices. Pairing is untested.
- Speakers: two TAS2562 amplifiers at 0x4e (left, reset GPIO 16) and 0x4c (right, reset
  GPIO 20) on the I2C bus at 0x7af6000, fed by quinary MI2S (GPIO 85-88) through the
  ADSP. A device tree for them is written but has not run yet. The ADSP firmware
  (`adsp.*`) comes from the modem partition.
- Not tested yet: speakers, microphones, sensors, system suspend.
