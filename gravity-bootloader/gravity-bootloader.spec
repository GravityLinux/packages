%global commit 8ab345fcfbba23a64acda047004285ce296ac3ee
%global debug_package %{nil}
%global upstream_name graviton
%global buildflags RELEASE=1 LOGO=gravity

# We need to vendor fatfs because Graviton stage1 relies on unreleased changes
# (notably, the lfn feature): https://github.com/rafalh/rust-fatfs/issues/81
%global fatfs_commit 4eccb50d011146fbed20e133d33b22f3c27292e7

%global _description %{expand:
Graviton is the Gravity Linux bootloader (forked from m1n1) that bridges the
Apple (XNU) boot ecosystem to the Linux boot ecosystem.}

%global srcversion 2.0

Name:           gravity-bootloader
Vendor:         Gravity Linux
Version:        %(echo '%{srcversion}' | tr '-' '~')
Release:        1.gravity%{?dist}
Summary:        Bootloader and experimentation playground for Apple Silicon

# The fork's own sources are GPL-2.0-or-later (the SPTM emulator and sapt are
# GPL-2.0-only); code from before the relicensing and from upstream m1n1 stays
# MIT, and vendored projects retain their licenses.
# See the "License" section in README.md for the breakdown
#
# The following breakdown only covers the rust dependencies
# MIT
# MIT OR Apache-2.0
# LICENSE.dependencies contains a full license breakdown of the rust dependencies
License:        GPL-2.0-or-later AND GPL-2.0-only AND MIT AND CC0-1.0 AND OFL-1.1-RFN AND Zlib AND (BSD-2-Clause OR GPL-2.0-or-later) AND (BSD-3-Clause OR GPL-2.0-or-later) AND MIT AND (MIT OR Apache-2.0) AND CC-BY-4.0
URL:            https://github.com/GravityLinux/bootloader
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        https://github.com/rafalh/rust-fatfs/archive/%{fatfs_commit}/rust-fatfs-%{fatfs_commit}.tar.gz
# * Vendor git dependency rust-fatfs and ensure its dependencies are
#   included as well.
Patch:          m1n1-1.6.1-rust-deps.patch

BuildRequires:  gcc
BuildRequires:  gzip
BuildRequires:  make
BuildRequires:  python3

# For the bootloader logos and the framebuffer console
BuildRequires:  adobe-source-code-pro-fonts
BuildRequires:  coreutils
BuildRequires:  fontconfig
BuildRequires:  gravity-logos >= 20260915-101.gravity
BuildRequires:  ImageMagick >= 7

# For the udev rule
BuildRequires:  systemd-rpm-macros

# For the rust dependencies
BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  rust-std-static-aarch64-unknown-none-softfloat

# Graviton is a bootloader and runs on aarch64 metal, but we declare the package as
# noarch to support remote debugging/development usecases via gravity-bootloader-tools
BuildArch:      noarch
# The aarch64-unknown-none-softfloat rust target is only available on aarch64
ExclusiveArch:  aarch64 noarch
# Ensure we obsolete the old arched packages; drop once f45 is EOL
Provides:       m1n1 = %{version}-%{release}
Obsoletes:      m1n1 < %{version}-%{release}
Provides:       bootloader = %{version}-%{release}
Obsoletes:      bootloader < %{version}-%{release}

# These are bundled, modified and statically linked into Graviton
Provides:       bundled(arm-trusted-firmware)
Provides:       bundled(dwc3)
Provides:       bundled(dlmalloc)
Provides:       bundled(PDCLib)
Provides:       bundled(libfdt)
Provides:       bundled(minilzlib)
Provides:       bundled(tinf)

%description    %_description

%package        stage1
Provides:       m1n1-stage1 = %{version}-%{release}
Obsoletes:      m1n1-stage1 < %{version}-%{release}
Provides:       bootloader-stage1 = %{version}-%{release}
Obsoletes:      bootloader-stage1 < %{version}-%{release}
Summary:        %{summary}
# The following breakdown only covers the rust dependencies
# Apache-2.0 OR MIT
# MIT
# MIT OR Apache-2.0
License:        GPL-2.0-or-later AND GPL-2.0-only AND MIT AND CC0-1.0 AND OFL-1.1-RFN AND Zlib AND (BSD-2-Clause OR GPL-2.0-or-later) AND (BSD-3-Clause OR GPL-2.0-or-later) AND (Apache-2.0 OR MIT) AND MIT AND (MIT OR Apache-2.0) AND CC-BY-4.0
# LICENSE.dependencies contains a full license breakdown of the rust dependencies

# This is vendored and statically linked into Graviton when building for stage 1
Provides:       bundled(crate(fatfs))= 0.4.0

%description    stage1 %_description

This package contains the stage1 build of Graviton that is used by the Gravity Linux
installer.

%package        tools
Provides:       m1n1-tools = %{version}-%{release}
Obsoletes:      m1n1-tools < %{version}-%{release}
Provides:       bootloader-tools = %{version}-%{release}
Obsoletes:      bootloader-tools < %{version}-%{release}
Summary:        Developer tools for Graviton
License:        GPL-2.0-or-later AND MIT
Requires:       %{name} = %{version}-%{release}
Requires:       python3
Requires:       python3dist(construct)
Requires:       python3dist(pyserial)
Requires:       systemd-udev

%description    tools %_description

This package contains various developer tools for Graviton.

%prep
%autosetup -N -n bootloader-%{commit}
mkdir -p rust/vendor/rust-fatfs
tar -xf %{SOURCE1} -C rust/vendor/rust-fatfs --strip-components 1
%autopatch -p1
%dnl delete rust/Cargo.lock to avoid the locked versions and drop it from
%dnl RUST_LIB's dependencies as the package build is one shot
/usr/bin/rm -f rust/Cargo.lock
sed -ie 's;\(^build/$(RUST_LIB):.*\) rust/Cargo.lock$;\1;' Makefile

# Use our logos
# Carry attribution with the embedded artwork in both binary packages.
mkdir gravity-artwork-notices
cp %{_datadir}/gravity-logos/{LICENSE,README.md,TRADEMARKS.md} gravity-artwork-notices/
pushd data
ln -s %{_datadir}/pixmaps/bootloader/bootlogo_128.png gravity_128.png
ln -s %{_datadir}/pixmaps/bootloader/bootlogo_256.png gravity_256.png
popd

# Use our fonts
font="$(fc-match "Source Code Pro:bold" 'file' | cut -d= -f2)"
if [ ! -e "$font" ]; then
    echo "Failed to find font"
    exit 1
fi

pushd font
rm SourceCodePro-Bold.ttf font.bin font_retina.bin
./makefont.sh 8 16 12 "$font" font.bin
./makefont.sh 16 32 25 "$font" font_retina.bin
popd

# Generate rust dependencies
%cargo_prep

%generate_buildrequires
cd rust
%cargo_generate_buildrequires -f chainload

%build
%make_build %{buildflags} CHAINLOADING=1
mv build build-stage1
pushd rust
%{cargo_license_summary} -f chainload
%{cargo_license} -f chainload > ../build-stage1/LICENSE.dependencies
popd

%make_build %{buildflags}
pushd rust
%{cargo_license_summary}
%{cargo_license} > ../build/LICENSE.dependencies
popd

%install
install -Dpm0644 -t %{buildroot}%{_libdir}/%{upstream_name} \
  build/%{upstream_name}.bin build/%{upstream_name}-nologo.bin
# Install backwards compatibility symlinks for /usr/lib64/graviton and legacy
# /usr/lib64/m1n1/m1n1.bin paths referenced by older sysconfig files.
if [ ! -d %{buildroot}%{_exec_prefix}/lib64/%{upstream_name} ]; then
  mkdir -p %{buildroot}%{_exec_prefix}/lib64/%{upstream_name}
  ln -s %{_libdir}/%{upstream_name}/%{upstream_name}.bin \
    %{buildroot}%{_exec_prefix}/lib64/%{upstream_name}/%{upstream_name}.bin
fi
mkdir -p %{buildroot}%{_exec_prefix}/lib64/m1n1
ln -s %{_libdir}/%{upstream_name}/%{upstream_name}.bin \
  %{buildroot}%{_exec_prefix}/lib64/m1n1/m1n1.bin
install -Dpm0644 -t %{buildroot}%{_libdir}/%{upstream_name}-stage1 \
  build-stage1/%{upstream_name}.bin build-stage1/%{upstream_name}-nologo.bin \
  build-stage1/%{upstream_name}-96.macho.gz build-stage1/%{upstream_name}-128.macho.gz
install -Ddpm0755 %{buildroot}%{_libexecdir}/%{upstream_name}
cp -pr proxyclient tools %{buildroot}%{_libexecdir}/%{upstream_name}/
install -Dpm0644 -t %{buildroot}%{_udevrulesdir} udev/80-graviton.rules
install -Dpm0644 graviton.conf.example %{buildroot}%{_sysconfdir}/graviton.conf

%pretrans -p <lua>
-- Migrate an existing regular /etc/m1n1.conf before RPM unpacks /etc/graviton.conf
-- so user customizations are preserved and /etc/m1n1.conf becomes a compat symlink.
local st = posix.stat("/etc/m1n1.conf")
if st and st.type == "regular" and not posix.stat("/etc/graviton.conf") then
    os.rename("/etc/m1n1.conf", "/etc/graviton.conf")
end

%post
if [ ! -e %{_sysconfdir}/m1n1.conf ] && [ ! -L %{_sysconfdir}/m1n1.conf ]; then
    ln -s graviton.conf %{_sysconfdir}/m1n1.conf
fi

%files
%license LICENSE.GPL2 LICENSE.MIT 3rdparty_licenses/LICENSE.* build/LICENSE.dependencies
%license gravity-artwork-notices
%doc README.md
%doc graviton.conf.example
%{_libdir}/%{upstream_name}/
%{_exec_prefix}/lib64/%{upstream_name}
%{_exec_prefix}/lib64/m1n1
%config(noreplace) %{_sysconfdir}/graviton.conf
%ghost %{_sysconfdir}/m1n1.conf

%files stage1
%license LICENSE.GPL2 LICENSE.MIT 3rdparty_licenses/LICENSE.* rust/vendor/rust-fatfs/LICENSE.txt build-stage1/LICENSE.dependencies
%license gravity-artwork-notices
%doc README.md
%{_libdir}/%{upstream_name}-stage1/

%files tools
%{_libexecdir}/%{upstream_name}/
%{_udevrulesdir}/80-graviton.rules

%changelog
* Wed Dec 23 2026 Cody Ho <codyho@cs.stanford.edu> - 2.0-1.gravity
- Bump Graviton to 2.0 and pin GravityLinux/bootloader main (8ab345fc):
  - Fix raw-boot M4 sysreg detection by probing AGTCNTRDIR, CTXR_D, and
    L2C_ERR_STS instead of only SPRR_CONFIG_EL1.
  - Require [_base, _end) containment inside CTXR-D so raw-booted Neo
    never mistakes the 800 KiB ADT CTXR-D range for a locked EL2 window.

* Wed Dec 23 2026 Cody Ho <codyho@cs.stanford.edu> - 1.6.1-120.gravity
- Pin GravityLinux/bootloader main (458b60d6): Graviton rebrand, nosptm Mach-O
  CTXR-D payload/chainload/restricted-exec-pool support, 96M/128M compressed
  stage1 images, and apple,fixed-dp PHY retention.

* Sun Dec 13 2026 Niklas Sheth <hi@niklassheth.com> - 1.6.1-119.gravity
- Pin GravityLinux/bootloader main (fb1d12f4): restore PCIe adapter tunables
  for USB4/Thunderbolt PCIe tunneling.

* Fri Dec 11 2026 Cody Ho <codyho@cs.stanford.edu> - 1.6.1-118.gravity
- Pin GravityLinux/bootloader main (adab5e25): J773s dcpext1 display support,
  non-blocking DockChannel UART writes and masked FIFO polling, uartproxy
  short-write retries, and gated DockChannel UART init.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 1.6.1-117.gravity
- Promote to stable Gravity repository.

* Fri Dec 04 2026 Cody Ho <codyho@cs.stanford.edu> - 1.6.1-116.gravity.experimental
- Rebase m1n1-1.6.1-rust-deps.patch onto bootloader 5b9c348d (preserving sha1_smol dependency)

* Wed Dec 02 2026 Gravity Linux maintainers - 1.6.1-115.gravity.experimental
- Pin GravityLinux/bootloader PR_audio_calibration (5b13a57c on main 96e1e997)
  adding /chosen Apple audio calibration and speaker identity forwarding for beatdropd

* Tue Nov 10 2026 Niklas Sheth <hi@niklassheth.com> - 1.6.1-114.gravity
- Use the MacBook Air GPU power curves and limit configured by macOS.

* Mon Nov 09 2026 Niklas Sheth <niklassheth@gmail.com> - 1.6.1-113.gravity
- Rebase the M4 changes onto the current GravityLinux/bootloader main
  (79ff30c70f06), which adds the SPTM emulator and hypervisor updates, T8140
  USB support and framebuffer/memory mapping changes. The M4 boot changes are
  the same as in 112, and the source keeps m1n1.conf.example, which main had
  removed, so /etc/m1n1.conf is still installed.
- The bootloader's own sources moved from MIT to GPL-2.0-or-later; update the
  License tags (MIT remains for older and upstream m1n1 code).

* Sun Nov 08 2026 Niklas Sheth <niklassheth@gmail.com> - 1.6.1-112.gravity
- kboot: program the AOP DART's DAPF on T8132 (m4/t8132-aop-dapf dde1a8ec,
  on release/m4-bootloader-rc-v4). Without it the AOP never answers and the
  J713 built-in microphones stay dead.
- isp: set up the T8132 ISP heap (m4/t8132-isp-20261108 d1055cd7); without it
  the bootloader disables the J713 camera node. Built from
  m4/bootloader-112-20261108 0503deb0 (both merged).

* Sun Nov 08 2026 Niklas Sheth <niklassheth@gmail.com> - 1.6.1-111.gravity
- Build the M4 release line (release/m4-bootloader-rc-v4 ac499036) from
  source: the 110.m4.5 kboot fixes and T8132 SLC, plus the T8132 cpufreq
  init, which 110.m4.5 lacked ("Chip 0x8132 is unsupported"). Sorts above
  the prebuilt 110.m4.5, which it replaces.
- Drop m1n1-no-display.patch: the M4 source defines NO_DISPLAY itself.

* Sat Sep 19 2026 Gravity Linux maintainers - 1.6.1-110.gravity
- Keep DCP firmware compatibility at 26.6.2 instead of translating to 26.6.0

* Fri Sep 18 2026 Gravity Linux maintainers - 1.6.1-109.gravity
- Refresh Gravity bootloader source pin to 2f43e0664445

* Fri Sep 18 2026 Gravity Linux maintainers - 1.6.1-108.gravity
- Pin M4 NVMe support and DCP compatibility for macOS 26.6.2

* Thu Sep 17 2026 Gravity Linux maintainers - 1.6.1-107.gravity
- Pin M4 GPU handoff and macOS 26.6.2 firmware setup fixes

* Thu Sep 17 2026 Gravity Linux maintainers - 1.6.1-106.gravity
- Apply packaging-only NO_DISPLAY patch to both boot stages

* Wed Sep 16 2026 Gravity Linux maintainers - 1.6.1-105.gravity
- Pin freestanding bit-count fix for the GCC bootloader link failure

* Tue Sep 15 2026 Gravity Linux maintainers - 1.6.1-104.gravity
- Rename RPMs to gravity-bootloader; retain bootloader repository and runtime paths

* Tue Sep 15 2026 Gravity Linux maintainers - 1.6.1-102.gravity
- Rename packages to bootloader and use GravityLinux/bootloader sources
- Preserve m1n1 runtime paths and provide compatibility package names

* Tue Sep 15 2026 Gravity Linux maintainers - 1.6.1-101.gravity
- Include CC BY 4.0 artwork licensing and attribution in branded binaries

* Tue Sep 15 2026 Gravity Linux maintainers - 1.6.1-100.gravity
- Build Gravity M4 fork with Gravity boot logos
