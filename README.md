# Gravity Linux RPM packaging

## Packages

| Package | Role |
| --- | --- |
| `kernel` | `kernel-16k` + `kernel-headers` (Linux 7.3 + P3S & Apple silicon, Fedora 16K config + `gravity.config` / `gravity-trim.config`) |
| `mesa` | System Mesa GL/Vulkan drivers (`asahi`, `gravity`) + `gravity-flatpak-graphics` Flatpak extension |
| `mesa-fex-guest` | x86_64/i686 Apple GPU Mesa trees for FEX (built in `fedora-44-x86_64` only) |
| `gravity-x86-mesa` | Repacks `mesa-fex-guest` into `gravity-x86-mesa` and `fex-guestos-mesa` noarch RPMs |
| `uboot-tools` | `uboot-tools` and `uboot-images-armv8` (`apple_m1`) |
| `gravity-bootloader` | Graviton (`m1n1`) stage 1/2 bootloader and tools |
| `gravity-scripts` | `gravity-scripts`, `gravity-fwupdate`, `dracut-gravity`, `update-graviton`, `python3-gravity_firmware`, `linux-firmware-vendor`, `gravity-battery` |
| `gravity-platform-metapackage` | Platform metapackages (core, audio, desktop, FEX, Mesa) |
| `gravity-repos` | Gravity COPR repo config and signing key |
| `gravity-remix-scripts` | First-boot / ESP extra-RPM, swap, and sleep policy scripts |
| `gravity-release` | Release identity and edition defaults |
| `gravity-appstream-metadata` | OS identity for software centers |
| `gravity-logos` | Bootloader and desktop logos |
| `gravity-audio` | Headphone/AOP mic UCM profiles and WirePlumber beamforming rules |
| `beatdropd` | Internal speaker protection and acoustic DSP daemon |
| `apple-xarmd` | Apple SEP Gigalocker (`xarm`) anti-replay storage daemon |
| `libfprint` | Fingerprint library with Apple Silicon Touch ID (`apple_mesa`) driver, `fprintd` drop-in, and SELinux module |
| `liblzraven` | Apple firmware decompression library |
| `avd-fw` | Apple Video Decoder firmware extraction/packaging helpers |
| `asahi-va-driver` | VA-API hardware video decode driver |
| `gravity-x86` | FEX x86 rootfs service and binfmt rules for 4K processes on P3S |
| `steam` | ARM64 Steam launcher and Proton defaults |

## Building

All packages are self-contained Fedora RPM specs using COPR's built-in `rpkg`
SRPM method (`Subdirectory = <pkg>`, `Spec File = <pkg>.spec`) and standard
Fedora packaging workflow. Every package builds in `fedora-44-aarch64` except
`mesa-fex-guest` (`fedora-44-x86_64` only); `mesa` needs networking enabled on
aarch64 (`--enable-net on`) to fetch the pinned Flatpak SDK.

To build an SRPM locally:

```sh
spectool -g -C <pkg> <pkg>/<pkg>.spec
rpmbuild -bs --define "_sourcedir $PWD/<pkg>" --define "_srcrpmdir $PWD/dist" <pkg>/<pkg>.spec
```

## x86 Mesa for FEX

- `mesa-fex-guest` builds x86_64 and i686 Mesa from the same `GravityLinux/mesa`
  commit in `fedora-44-x86_64`.
- `gravity-x86-mesa` (noarch, `fedora-44-aarch64`) repacks that COPR RPM into
  `gravity-x86-mesa` and `fex-guestos-mesa`, requiring the matching
  `gravity-mesa-revision` from `mesa-dri-drivers`.

On a Mesa update: update `%global gravity_git_ref` (and Release) in
`mesa/mesa.spec` and `mesa-fex-guest/mesa-fex-guest.spec`, build both, then
update `gravity_git_ref`, `mesa_fex_copr_build`, `Version`, and
`mesa_fex_release` in `gravity-x86-mesa/gravity-x86-mesa.spec` and publish all
three together.

## Build order

Most packages are independent; only these build-time dependency chains are ordered:

- `gravity-logos` → `gravity-bootloader`
- `mesa-fex-guest` (`fedora-44-x86_64`) → `gravity-x86-mesa` (`fedora-44-aarch64`) — publish alongside the matching `mesa`
- `kernel` (`kernel-headers`) → `mesa`, `asahi-va-driver` (when UAPI headers change)
