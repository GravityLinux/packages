# Gravity Linux RPM packaging

Twenty self-contained Fedora 44 RPM source packages for Gravity Linux
(aarch64, plus `mesa-fex-guest` on x86_64 for FEX). Each directory contains a
standard `.spec` file and its packaging sources, pinned directly in the spec
so every package builds with standard `spectool` + `rpmbuild` or COPR's
built-in `rpkg` SRPM method — no custom wrapper script or `sources.json`.

## Packages

| Source RPM | Main output / role | Packaging baseline |
| --- | --- | --- |
| kernel | kernel-16k, core, modules, modules-core, modules-extra, devel (provides kernel(p3s)): the one release kernel for every board (Linux 7.3 + P3S, M4) | Fedora 7.3.3-200.fc44 SRPM on Linux 7.3 |
| mesa | Fedora Mesa libraries, DRI and Vulkan drivers; gravity-flatpak-graphics hardware extensions for freedesktop 25.08/26.08 and Fedora f45 | Fedora 44 dist-git and Gravity SDK build |
| mesa-fex-guest | x86_64 and i686 builds of the same Mesa source, assembled into the two x86 trees below (built in the fedora-44-x86_64 chroot only) | Gravity |
| gravity-x86-mesa | gravity-x86-mesa and fex-guestos-mesa: the x86 trees of the pinned mesa-fex-guest build, repacked as noarch packages for gravity-x86's FEX root filesystem and Steam's FEX tool | Gravity |
| uboot-tools | uboot-tools, uboot-images-armv8 | Asahi packaging plus six Gravity patches |
| gravity-bootloader | gravity-bootloader, gravity-bootloader-stage1, gravity-bootloader-tools | Fedora 44 m1n1 packaging, pinned M4 fork |
| gravity-scripts | gravity-scripts, gravity-fwupdate, dracut-gravity, update-m1n1, linux-firmware-vendor, gravity-battery | Fedora packaging and Gravity consumers |
| gravity-installer | python3-gravity_firmware and gravity-fwextract | Linux half of installer packaging |
| gravity-platform-metapackage | core, audio, plasma, desktop, fex, mesa integration | Asahi platform dependencies plus Gravity packages |
| gravity-repos | Gravity repository configuration and signing key | Gravity |
| gravity-remix-scripts | ESP extra-RPM installation (swap: Fedora default zram, SWAP-POLICY.md); sleep allowed only where suspend-to-idle works (SLEEP-POLICY.md) | Asahi first-boot scripts |
| gravity-release | common, basic and KDE release identity/defaults | Asahi release packaging |
| gravity-appstream-metadata | OS identity for software centers | Gravity |
| gravity-logos | Bootloader and desktop logos | Gravity artwork |
| gravity-audio | Apple M4-family headphone UCM and AOP microphone DSP profiles (speakers handled by beatdropd) | Gravity |
| gravity-x86 | gravity-x86: FEX x86 programs with 4K pages on P3S kernels (rootfs service, binfmt rules) | Gravity |
| steam | steam and steam-gravity-proton-default: launcher for Valve's native ARM64 Steam client. Each user's first start downloads the client from Valve and the ARM64 Proton build from Gravity Linux; neither is packaged | Gravity |

U-Boot's AArch64 image build is limited to `apple_m1`; host utilities are retained.

The package/dependency set retains Asahi's KDE platform dependencies, including
older Apple hardware support. Ordinary Fedora packages such as
tiny-dfr, GRUB, shim, linux-firmware, wireless-regdb,
muvm and FEX are consumed from Fedora unless we need downstream changes.
A dependency's presence does not establish M4 hardware support.

Internal speaker protection and acoustic DSP are provided by `beatdropd`.
`gravity-audio` provides self-contained headphone UCM profiles, AOP microphone
UCM profiles, and 3-channel microphone beamforming WirePlumber rules for Apple
M4-family Macs (J713, J715, J604, J614, J616); see
[gravity-audio](gravity-audio/README.md).

AVD firmware packaging is excluded from this release. Bluetooth is not a release
requirement. Extracted Apple firmware and IPSWs must never enter this repository,
an SRPM, or COPR. The installer creates the machine-specific firmware archive;
the Linux firmware-tool RPM only contains extraction code. The macOS installer
bundle and bootloader release assets are built separately.

## Build SRPMs locally

Use Fedora 44 for authoritative builds:

```sh
sudo dnf install rpm-build rpmdevtools redhat-rpm-config \
  systemd-rpm-macros python3-rpm-macros pyproject-rpm-macros \
  cargo-rpm-macros rust-srpm-macros mock copr-cli
```

Every package directory is self-contained:

```sh
spectool -g -C uboot-tools uboot-tools/uboot-tools.spec
rpmbuild -bs --define "_sourcedir $PWD/uboot-tools" --define "_srcrpmdir $PWD/dist" uboot-tools/uboot-tools.spec
```

For `kernel`, `kernel/kernel-aarch64-16k-fedora.config` is Fedora's untouched
upstream 16K baseline config, and `kernel/gravity.config` +
`kernel/gravity-trim.config` are small Gravity fragments merged on top in
`%prep` via Fedora's `merge.py` (see `kernel/TRIMMING.md`). Bumping the
Gravity kernel commit only requires updating `%global gravity_commit`,
`%global gravity_release`, and `%changelog` in `kernel/kernel.spec`.

For Mesa, keep Fedora's complete subpackage split and Rust dependency
packaging. Pinning a new source version may require adapting the Meson options,
vendored dependency versions and file lists. A source pin alone is not a build
test.

The aarch64 Mesa build also produces `gravity-flatpak-graphics`, automatically
selected by Flatpak and required by the platform Mesa metapackage. It compiles
the same Mesa source in the pinned freedesktop SDK; binary-build networking must
be enabled for SDK acquisition (`copr-cli build --enable-net on`). See
[mesa/README-flatpak-graphics.md](mesa/README-flatpak-graphics.md) for its
runtime layouts, compiler pins and native validation command.

## x86 Mesa for FEX

x86 programs run through FEX need x86_64 and i686 builds of the system Mesa's
source. Every x86 binary in the packages that carry them is built by COPR:

- `mesa-fex-guest` builds the same pinned `GravityLinux/mesa` commit in the
  `fedora-44-x86_64` chroot. It builds x86_64 and, with `-m32` against Fedora's
  i686 packages from the same repositories, i686 Mesa, and assembles the two
  trees with Fedora's x86 libraries installed in that build root
  ([mesa-fex-guest/README.md](mesa-fex-guest/README.md)).
- `gravity-x86-mesa` (noarch, built in `fedora-44-aarch64`) fetches that COPR
  `mesa-fex-guest` RPM via `Source0`, verifies `MANIFEST-*.json` matches
  `%global gravity_git_ref`, and installs its trees as `gravity-x86-mesa` and
  `fex-guestos-mesa`. It requires `gravity-mesa-revision` = the commit both
  were built from, which `mesa-dri-drivers` provides.

On a Mesa update:
1. Update `%global gravity_git_ref` (and Release) in `mesa/mesa.spec` and
   `mesa-fex-guest/mesa-fex-guest.spec`, then build both on COPR.
2. Once `mesa-fex-guest` succeeds, update `gravity_git_ref`,
   `mesa_fex_copr_build`, `Version`, and `mesa_fex_release` in
   `gravity-x86-mesa/gravity-x86-mesa.spec` and build `gravity-x86-mesa`.

## COPR and build order

Use [Git-backed COPR builds](COPR.md) to build directly from GitHub with
COPR's built-in `rpkg` method (`Subdirectory = PACKAGE`,
`Spec File = PACKAGE.spec`).

Create one project with the `fedora-44-aarch64` and `fedora-44-x86_64`
chroots. Configure that project to make already built packages available to
subsequent builds. Build `mesa-fex-guest` in `fedora-44-x86_64` only (its
spec is `ExclusiveArch: x86_64`) and every other package in
`fedora-44-aarch64` only.

1. Independent: kernel, mesa, mesa-fex-guest, uboot-tools, beatdropd,
   liblzraven, avd-fw, asahi-va-driver, gravity-logos, gravity-release,
   gravity-appstream-metadata, gravity-remix-scripts, gravity-x86,
   gravity-audio, steam.
2. gravity-bootloader after gravity-logos. gravity-x86-mesa after mesa and
   mesa-fex-guest succeeded and its COPR build ID is updated in
   `gravity-x86-mesa/gravity-x86-mesa.spec`.
3. gravity-scripts after gravity-bootloader, uboot-images-armv8, and
   liblzraven are available for installation tests.
4. gravity-repos after project/key configuration; gravity-platform-metapackage
   last, then test the complete image dependency transaction.

The binary build can run without network access once all source inputs are
included in the SRPM (except `mesa` on aarch64 for the Flatpak SDK). Keep COPR
tokens in the user's COPR configuration, outside Git. Snapshot final
SRPMs/RPMs to Gravity release storage before shipping; COPR retention is not a
release archive.

## Image integration and validation

Install `gravity-platform-metapackage`, `gravity-release-kde`, and
`gravity-release-identity-kde` in the KDE image. The metapackage brings in
Gravity repositories, release identity, logos and first-boot scripts alongside
Asahi platform dependencies. Fedora's base/update repositories remain enabled.

The boot consumer uses:
- `/usr/lib64/m1n1/m1n1.bin`
- `/usr/share/uboot/apple_m1/u-boot-nodtb.bin`
- Apple DTBs from `/boot/dtb`
- the Gravity system ESP selected by the existing Gravity scripts

Keep Apple hardware identifiers, historical changelogs and upstream credits.
They are not distro fallback paths. Gravity extras use `/boot/efi/gravity/extras`.
The old Fedora Asahi branding repair and macOS-27 migration actions are omitted
for these new installs.

Before shipping, require successful native Fedora mock/COPR binary builds,
inspection of the RPM file lists/dependencies, a complete image dependency
transaction, and a hardware boot/update test. In particular, verify the 16K M4
kernel config, m1n1/DTB/U-Boot assembly, firmware handoff, and that the Gravity
repository wins over Fedora for the forked packages.

See [UPSTREAM.md](UPSTREAM.md) for imported packaging provenance.
