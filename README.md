# Omamobile (Pixel 6a Edition)

This is a downstream fork of [Omamobile](https://github.com/omamobile/omamobile) (Arch Linux ARM and Hyprland on a mainline kernel) adding patches for *full* support of the Pixel 6a hardware.

<p align="center">
  <img src="docs/screenshots/pixel6a/home.png" width="32%" alt="Home screen: Hyprland 0.57 and Quickshell 0.3 on Arch Linux ARM with Linux 7.3-rc6">
  <img src="docs/screenshots/pixel6a/assistant.png" width="32%" alt="Assistant, on-device: LFM3 1.7B Q4_K_M in llama.cpp, speech input with Whisper base.en. It looks up an invented contact's number and adds bread to a shopping list">
  <img src="docs/screenshots/pixel6a/waydroid.png" width="32%" alt="Android integration via Waydroid 1.6: Signal for Android">
</p>

| | State on that phone |
| --- | --- |
| Desktop, touch, GPU, Wi-Fi | works; animations run at 60 fps with the kernel below |
| Bluetooth | works |
| Motion, rotation, light, pressure and proximity sensors, auto-rotate | works; the screen turns off at the ear during a call |
| Compass | gives a heading with the kernel below; accuracy not checked |
| Speakers and microphones | works, quieter than stock Android |
| Rear flash LED as a torch | works |
| Haptics | works, through feedbackd |
| Cameras (main, ultrawide, front) | works through libcamera, with Google's sensor data from your own factory image |
| Calls and texts | work over LTE (tested on o2, Germany), with earpiece and speakerphone; **emergency calls (911, 112) don't work**, so keep another phone for them |
| Mobile data | works |
| Fingerprint sensor | works, including on the lock screen; **the first start permanently resets the phone's secure storage**, and stock Android may not work properly afterwards |
| NFC | detects cards; reading tags not tested |
| GPS | starts and reports data indoors; not tested outdoors |
| Battery | drains fast, no sleep yet: about 410 mA with the screen off, measured before the modem ran |

**Added to upstream here:**

- [On-Device AI Assistant](https://github.com/lava/omamobile-apps/tree/main/omachat) with MCP tools to control basic phone functionality (messages, calls, contacts, timer, calendar, etc.)
- Quick settings that follow the finger ([#1686](https://github.com/omamobile/omamobile/pull/1686)), and home screen swipes that work when slanted or very quick ([#1711](https://github.com/omamobile/omamobile/pull/1711))
- Recent apps in last-used order with a smooth glide, by W4HO ([#1150](https://github.com/omamobile/omamobile/pull/1150), [#1152](https://github.com/omamobile/omamobile/pull/1152)), and short flicks between the cards
- Back and a swipe up that close any open page, by Somnius ([#1550](https://github.com/omamobile/omamobile/pull/1550))
- A battery widget that fits in landscape ([#1786](https://github.com/omamobile/omamobile/pull/1786)), no keyboard left open on the home screen ([#1787](https://github.com/omamobile/omamobile/pull/1787)), "Open With" ([#1788](https://github.com/omamobile/omamobile/pull/1788)) and icon names that fit the phone, a back arrow that stays a moment ([#1789](https://github.com/omamobile/omamobile/pull/1789)), and a tick under the finger
- Calls and texts on the 6a's modem: VoLTE ([#1785](https://github.com/omamobile/omamobile/pull/1785)), SIM PIN entry, earpiece sound, volume keys that change the call volume, and the screen off at the ear, from johannSo's [#932](https://github.com/omamobile/omamobile/pull/932)
- Speakerphone, by davidsilvasmith and baldarn ([#1276](https://github.com/omamobile/omamobile/pull/1276), [#1338](https://github.com/omamobile/omamobile/pull/1338)), local numbers and short codes, by davidsilvasmith ([#1262](https://github.com/omamobile/omamobile/pull/1262)), and texts that fall back to the older network path, by nesmeck ([#1530](https://github.com/omamobile/omamobile/pull/1530))
- Fingerprint unlock on the 6a, which starts only with the owner's consent, based on Somnius' [#1273](https://github.com/omamobile/omamobile/pull/1273); a full-screen PIN pad over the sensor; and lock screen messages that don't flicker ([#1784](https://github.com/omamobile/omamobile/pull/1784))
- Alarms over the lock screen and open and save dialogs, for the separate [Clock and Files apps](https://github.com/lava/omamobile-apps); both stay idle without them
- A smaller image: no Obsidian, LibreOffice or website shortcuts (not built yet)
- The Pixel 6a's package, started by PeterXMR ([#346](https://github.com/omamobile/omamobile/pull/346)), with firmware extraction, sound profile, power saving and temperature limits, and support for its three cameras in libcamera
- In the [kernel](https://github.com/lava/linux-omamobile/tree/pixel6a): the 6a's touchscreen, GPU, Wi-Fi, cameras, torch ([kernel #550](https://github.com/omamobile/linux-omamobile/pull/550)), haptics, NFC, GPS and fingerprint sensor, and faster screen updates; audio, sensor hub and modem support for its chip by robotosaith; and fixes from [kernel #263](https://github.com/omamobile/linux-omamobile/pull/263), [kernel #381](https://github.com/omamobile/linux-omamobile/pull/381), [kernel #472](https://github.com/omamobile/linux-omamobile/pull/472) and [kernel #510](https://github.com/omamobile/linux-omamobile/pull/510)

The Assistant's language model (LFM3 1.7B, llama.cpp) and the keyboard's speech input (Whisper `base.en`, Voxtype) both run on the phone.

**Building it:**

- **There is no installer or release for the 6a.** The upstream instructions below are for the Pixel 7 Pro; don't flash its images to a 6a.
- **Kernel:** branch [`pixel6a` of lava/linux-omamobile](https://github.com/lava/linux-omamobile/tree/pixel6a), built with `device/bluejay/kernel.config`.
- **Google's firmware isn't included.** `tools/extract-vendor-firmware -d bluejay` takes it from your own factory image.
- **Files that no package owns yet:** [device/bluejay/on-device](device/bluejay/on-device/README.md).

The rest of this page is upstream's README.

## Omamobile

Native Omarchy on mobile devices: Arch Linux ARM, Hyprland and Omarchy's own packages running directly on the device with a mainline kernel, with Android apps in Waydroid as a later goal. The reference device is the Pixel 7 Pro (cheetah, gs201); community ports cover more Pixels, and the first non-Pixel ports are in review ([docs/DEVICES.md](docs/DEVICES.md)).

<p align="center">
  <img src="docs/screenshots/home.png" width="22%" alt="The home screen, with widgets and a dock">
  <img src="docs/screenshots/quick-settings.png" width="22%" alt="Quick settings">
  <img src="docs/screenshots/apps-keyboard.png" width="22%" alt="The app list with the on-screen keyboard and its Mic, Paste and Emoji row">
  <img src="docs/screenshots/terminal-voice.png" width="22%" alt="Voice dictation into an AI agent running in the terminal">
</p>

What works on each phone, and the notes behind it: [docs/DEVICES.md](docs/DEVICES.md). What's next: [docs/ROADMAP.md](docs/ROADMAP.md).

## Quick start

**Installing a release?** Follow [docs/INSTALL.md](docs/INSTALL.md): it installs a downloaded, signed release bundle, with no build and no checkout of this repository. The steps below build everything yourself.

The installer is new: expect rough edges. You need a Pixel 7 Pro with an unlocked bootloader, an Omarchy (Arch) laptop with Docker, `android-tools` and `e2fsprogs`, and Google's factory image for the phone. Stock Android stays on slot A as the way back; installing erases `userdata`. The data on the phone isn't encrypted yet, and the bootloader stays unlocked, so someone who has the phone and a computer can read it ([docs/INSTALL.md](docs/INSTALL.md)). Emergency calls (911, 112) don't work on this phone yet. Keep another phone for emergencies.

```sh
tools/build-packages                 # Omamobile's packages for aarch64 (out/repo)
tools/build-rootfs                   # the root image: Arch Linux ARM, Omarchy, our packages
tools/install-phone --dry-run        # phone in fastboot: checks it, asks for your user, shows every command
tools/install-phone                  # writes only slot B's boot images and userdata
# after the first boot: a read-only backup of the modem's partitions into DIR (below)
tools/phone-provision --first-install --nv-backup DIR FACTORY.zip   # firmware from your own factory image, NV sums from DIR
```

**Back up before you provision.** After the first boot, copy the modem's partitions (`persist`, `modem_a`, `modem_b`, `efs`, `efs_backup`, `modem_userdata`) and `devinfo` off the phone, read-only, into a new directory of your own outside the repository, with a `SHA256SUMS` file. The commands, which check each copy against the phone, are in [REINSTALL-RUNBOOK](device/cheetah/REINSTALL-RUNBOOK.md) section 4a. `tools/phone-provision` doesn't take this backup for you: it holds your IMEI, so you keep it, and never commit, post or attach it. `--nv-backup DIR` puts its six NV checksums on the phone (the modem starts only from copies of its partitions that still match them); the modem's board id is read from the phone's own bootconfig and written on the phone, never printed. A reinstall of your own takes the same steps; only the runbook's reinstall from Phase 0's `phone-config.tar` (a backup of the hand-installed system) restores from that tar instead.

The kernel and boot images come from `bin/omamobile kernel`, `modules`, `initramfs` and `images` (CONTRIBUTING.md §4). Step by step, with what to expect at each point: [device/cheetah/REINSTALL-RUNBOOK.md](device/cheetah/REINSTALL-RUNBOOK.md).

## Layout

| Path | What it is |
| --- | --- |
| `bin/omamobile` | Build and flash tooling: `capture`, `kernel`, `modules`, `initramfs`, `images`, `flash`, `push`, `kexec`, `fastboot` |
| `tools/build-packages`, `tools/build-rootfs`, `tools/install-phone`, `tools/phone-provision`, `tools/make-bundle` | The installer: aarch64 packages and the root image built on the laptop, the narrow fastboot installer, per-phone provisioning, release bundles (`rootfs/` holds the image's package lists; `tests/` their tests) |
| `tools/` | Staged bring-up and capture tools, on-phone probes, firmware extraction from the user's factory image, package and repository helpers |
| `packages/` | pacman packages: `omamobile-shell` (the phone profile for Omarchy's shell), `omamobile-apps` (the mobile apps desktop Omarchy lacks: Camera, Maps, NFC), `omacam` (the camera app, built from its own repository), `omamobile-device-cheetah` (Pixel 7 Pro support), `omamobile-device-felix` (Pixel Fold), `omamobile-sensors` (sensors and auto-rotate through the AoC), `omamobile-gnss` (location on demand), `omamobile-mirror` (the phone's screen and input on a computer over USB, VNC), `omamobile-remote` and a click-patched `wlrctl` (use the phone over ssh from a script or an agent; opt-in, [docs/REMOTE-TESTING.md](docs/REMOTE-TESTING.md)), `omamobile-audio` (PipeWire and speaker protection), `omamobile-speaker-tuning` (stock's speaker tuning, off by default), `omamobile-fingerprint` with a patched `libfprint`, `omamobile-modem` (the modem's vendor chroot profile), `omamobile-modem-sit` (the SIT client daemon; talks to the modem, registration untested), `omamobile-mmd` (ModemManager's D-Bus API in front of it, for GNOME Calls, Chatty and NetworkManager), `neard`, `omamobile-keyring` (the `[omamobile]` repository's signing key), patched `mesa` and `hyprland`. `tools/phone-install-package` builds one on the phone and installs it |
| `patches/omarchy/` | Changes to Omarchy for touch devices, to send upstream (`bridge-*` stopgaps are retained only in the legacy 4.0.6 family); a link to the 4.5 family in `packages/omamobile-omarchy/patches/`. The installed Omarchy version selects the family: phones run 4.5 and `patches/`, where fixes go, and one still on 4.0.6 uses `legacy-4.0.6/` until its next update; the pacman hook re-applies the selected family after upgrades |
| `bin/lineage-ref` | Builds LineageOS for the phone. Used as a rooted reference Android (M0) and, later, for Waydroid images |
| `kernel/configs/` | Our kernel config fragment, merged on top of arm64 `defconfig` |
| `device/cheetah/` | Pixel 7 Pro bring-up notes, one plan per subsystem, overlays, the initramfs and the device descriptor (`device.conf`) |
| `device/<codename>/` | The other devices' descriptors, notes and bring-up plans (`felix`, `oriole`, `flame`, `husky`, `tegu`) |
| `omamobile.conf` | Shared settings (source dir, jobs, container image). Override in `omamobile.local.conf` |
| `docker/` | Ubuntu 24.04 build environment |
| `docs/DEVICES.md` | Supported-devices matrix |
| `docs/ROADMAP.md` | Where things stand and the plan to a working phone |
| `docs/MODEM-HUSKY.md` | The Pixel 8 Pro's modem on test builds: what works, what doesn't, and which PR carries what |
| `docs/POWER-BASELINES.md` | Battery baselines and full discharges, one row per device and run |
| `docs/DEMO.md` | Fictional demo data, screenshots and screen recordings for the website and videos (`tools/phone-demo`) |
| `docs/RELEASES.md` | How builds and releases work for several devices: device descriptors, the kernel package, release bundles |

Large trees live outside the repo: the Android-side sources, images and captures under `~/android/`, and the kernel under `~/omamobile-kernel/` (`~/android/mainline` on setups from before 2026-10-29; the tools find either):

| Path | Contents |
| --- | --- |
| `~/android/omamobile` | LineageOS 24.0 source. Includes Google's GPL Pixel 7 kernel at `out-kernel/google/gs-6.1` |
| `~/omamobile-kernel/linux` | Our kernel repo: branch `omamobile` on mainline v7.3-rc6 (remote `upstream` is Linus's tree), one commit per subsystem so patches can go upstream. Published to [omamobile/linux-omamobile](https://github.com/omamobile/linux-omamobile) on a squashed upstream base; pull requests and the maintainer's fast-forwards (`tools/publish-kernel`) move it forward, and releases are tags on it |
| `~/omamobile-kernel/pmos-tensor` | postmarketOS Tensor kernel, for reference |
| `~/android/reference` | Captures from the phone. Contains serial numbers and partition backups: never commit |
| `~/android/factory` | Verified stock factory images, used to restore the phone |

## Ground rules

- We only ever flash the boot images and userdata. Never `bootloader`, `radio`, `devinfo`, `persist` or calibration partitions.
- **Licensing:** this repository is MIT ([LICENSE](LICENSE)) except where a file's SPDX header says otherwise. Kernel patches (and the board dtbo source) are GPL-2.0. The port of Google's Apache-2.0 boot-control code keeps that licence and Google's notice (`packages/omamobile-device-cheetah/src/omamobile-bootctl.c`). Every file we write carries an SPDX header.
- Google's proprietary firmware and binaries are never committed: our scripts extract them from the user's own factory image.
- No code from unlicensed sources. Google's GPL kernel, upstream Linux, postmarketOS and Mesa are fine.

## Contributing

Bringing up another device, fixing a driver or improving the phone shell: start with [CONTRIBUTING.md](CONTRIBUTING.md). It covers the safety model (stock Android stays on slot A, the read-only storage guard, backups, dead-man switches), the build and flash loop, a step-by-step guide to bringing up a new device, and how to submit kernel and package changes. AI coding agents should also read [AGENTS.md](AGENTS.md). The status of each device is in [docs/DEVICES.md](docs/DEVICES.md), and what's next in [docs/ROADMAP.md](docs/ROADMAP.md).
