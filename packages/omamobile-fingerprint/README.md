<!-- SPDX-License-Identifier: MIT -->
# omamobile-fingerprint

Runs the device's vendor fingerprint HAL and storage proxy inside a mount and
PID namespace chroot, bridged to `fprintd`'s `omamobile_udfps` driver.

## Prebuilt Bionic helpers

The Pixel prebuilts (`prebuilt/omamobile-fp-shim.so` and
`prebuilt/omamobile-fp-bridge`) are required by `./install`.

For the Samsung Galaxy S20 FE (`r8q`), `prebuilt/omamobile-fp-shim-r8q.so` and
`prebuilt/omamobile-fp-bridge-r8q` are optional and built by the owner from
their own extracted vendor image (`tools/extract-fingerprint-vendor-r8q` and
`fingerprint/Makefile.r8q`), then copied into `prebuilt/` before packaging.

## Pixel 6a: Trusty writes its persistent store

On the 6a, Trusty writes its tamper-proof store (`persist-ss/0`, our copy of
`persist:/ss/0`) in normal runs, so the runner records its own runs' changes:
at a clean stop, or at the next start after a run that never stopped cleanly.
A change from anywhere else still stops the service. From then on, stock
Android's own `persist:/ss/0` is older than the RPMB, so expect trouble with
stock's secure storage. Never put an older copy back, and never delete
`/var/lib/omamobile-fp`.

A copy written by 0.1.30 or older has no such record. After a reboot, before
the service has started, accept it once as root:

    /usr/lib/omamobile-fp/omamobile-fp-chroot adopt-tdp --linux-wrote-it

## Samsung Galaxy S20 FE (`r8q`) QSEE opt-in

Because `qseecomd` binds the UFS RPMB device inside the chroot,
`omamobile-fp-chroot-r8q` refuses to start unless `/etc/omamobile/fp-qsee-enable`
exists. Create that file explicitly once the phone is provisioned and you want
to opt in to QSEE fingerprint authentication.
