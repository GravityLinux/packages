%global pypi_name gravity_firmware
%if 0%{?__isa_bits} == 32
%global libsymbolsuffix %{nil}
%else
%global libsymbolsuffix ()(64bit)
%endif

Name:           gravity-scripts
Vendor:         Gravity Linux
Version:        20260915
Release:        117.gravity%{?dist}
Summary:        Miscellaneous admin scripts for Gravity Linux

License:        MIT AND GPL-2.0-or-later
URL:            https://github.com/GravityLinux/scripts
Source0:        %{name}-%{version}.tar.gz
Source:         update-graviton.sysconfig
Source2:        15-update-graviton.install

BuildArch:      noarch
Conflicts:      asahi-scripts

BuildRequires:  make
BuildRequires:  sed
BuildRequires:  systemd-rpm-macros
BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3dist(setuptools)
BuildRequires:  python3dist(asn1)

Requires:       bash
Requires:       coreutils
Requires:       grep
Requires:       sed
Requires:       systemd-udev
Requires:       util-linux-core

%description
This package contains miscellaneous admin scripts for Gravity Linux.

%package -n     gravity-fwupdate
Summary:        Gravity Linux firmware extractor

Requires:       %{name} = %{version}-%{release}
Requires:       python3-%{pypi_name} = %{version}-%{release}

%description -n gravity-fwupdate
Gravity Linux firmware updater.

%package -n     python3-%{pypi_name}
Summary:        Gravity Linux firmware extraction tools
License:        MIT AND GPL-2.0-or-later
Requires:       liblzfse.so.1%{libsymbolsuffix}
Requires:       liblzraven.so.0%{libsymbolsuffix}
Requires:       python3dist(asn1)
Requires:       tar
Conflicts:      python3-asahi_firmware

%description -n python3-%{pypi_name}
Extract machine-specific firmware and speaker tuning configs saved by the Swift
macOS installer using gravity-fwextract and gravity-beatdrop-extract. This
replaces the binary package formerly built from the retired gravity-installer
source RPM. No Apple firmware or tuning data is distributed.

%package -n     dracut-gravity
Summary:        Dracut config for Apple Silicon Macs

Requires:       dracut
Requires:       linux-firmware-vendor = %{version}-%{release}

%description -n dracut-gravity
Dracut config for Apple Silicon Macs.

%package -n     linux-firmware-vendor
Summary:        Ensure /lib/firmware/vendor exists for firmware handoff
Requires:       linux-firmware

%description -n linux-firmware-vendor
This package ensures /lib/firmware/vendor exists so that firmware can be handed
over properly from the initramfs.

%package -n     update-graviton
Summary:        Keep Graviton up to date

Provides:       update-m1n1 = %{version}-%{release}
Obsoletes:      update-m1n1 < %{version}-%{release}
Requires:       %{name} = %{version}-%{release}
Requires:       bash
Requires:       gzip
Requires:       gravity-bootloader
Requires:       uboot-images-armv8
# grubby's /usr/lib/kernel/install.d/10-devicetree.install creates the
# /boot/dtb symlink update-graviton uses to construct the 2nd stage Graviton image
Requires:       grubby

%description -n update-graviton
Keep Graviton up to date on Apple Silicon systems.

%package -n     gravity-battery
Summary:        Gravity Linux battery charge control scripts

Requires:       %{name} = %{version}-%{release}
Requires:       systemd
Requires:       systemd-udev

%description -n gravity-battery
Gravity Linux battery charge control scripts restore charge_control_end_threshold
on system start.

%prep
%autosetup -p1
# Use Fedora's ASN.1 library, as in the previous firmware-tool package.
rm %{pypi_name}/asn1.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%make_install install-fedora \
  PREFIX="%{_prefix}" \
  BIN_DIR="%{_sbindir}" \
  INSTALL_FIRMWARE=0 \
  CONFIG_DIR="%{_sysconfdir}/sysconfig"
%pyproject_install
%pyproject_save_files %{pypi_name}

install -Ddpm0755 %{buildroot}%{_prefix}/lib/firmware/vendor
install -Dpm0644 %SOURCE1 %{buildroot}%{_sysconfdir}/sysconfig/update-graviton
# Install kernel-install script
install -Dpm0755 -t %{buildroot}%{_kernel_install_dir} %{SOURCE2}

%check
%pyproject_check_import
make check PYTHON=%{python3}

%transfiletriggerin -n gravity-fwupdate -- %{_sbindir}/gravity-fwupdate %{_bindir}/gravity-fwextract
%{_sbindir}/gravity-fwupdate || :

# This needs to be a separate trigger because we can't use python3_sitearch here
%transfiletriggerin -n gravity-fwupdate -- /usr/lib/python
grep -q 'gravity_firmware' && %{_sbindir}/gravity-fwupdate || :

# We can't use _libdir here because it gets incorrectly expanded to /usr/lib
%transfiletriggerin -n update-graviton -- /usr/lib/graviton /usr/lib64/graviton /usr/lib/m1n1 /usr/lib64/m1n1 /usr/share/uboot/apple_m1 /etc/graviton.conf /etc/m1n1.conf
%{_sbindir}/update-graviton || :

%files
%license LICENSE
%{_datadir}/%{name}/
%{_sbindir}/gravity-diagnose
%{_udevhwdbdir}/65-autosuspend-override-gravity-sdhci.hwdb

%files -n gravity-fwupdate
%license LICENSE
%{_sbindir}/gravity-fwupdate

%files -n python3-%{pypi_name} -f %{pyproject_files}
%license LICENSE
%doc docs/swift-firmware-handoff.md
%{_bindir}/gravity-fwextract
%{_bindir}/gravity-beatdrop-extract

%files -n dracut-gravity
%license LICENSE
%{_prefix}/lib/dracut/dracut.conf.d/10-gravity.conf
%{_prefix}/lib/dracut/modules.d/91kernel-modules-gravity/
%{_prefix}/lib/dracut/modules.d/99gravity-firmware/

%files -n linux-firmware-vendor
%license LICENSE
%dir %{_prefix}/lib/firmware/vendor

%files -n update-graviton
%license LICENSE
%config(noreplace) %{_sysconfdir}/sysconfig/update-graviton
%{_kernel_install_dir}/15-update-graviton.install
%{_sbindir}/update-graviton
%{_sbindir}/update-m1n1

%files -n gravity-battery
%{_unitdir}/macsmc-battery-charge-control-end-threshold.path
%{_unitdir}/macsmc-battery-charge-control-end-threshold.service
%{_udevrulesdir}/93-macsmc-battery-charge-control.rules
%ghost %config(noreplace) %{_sysconfdir}/udev/macsmc-battery.conf

%changelog
* Sat Jan 02 2027 Cody Ho <codyho@stanford.edu> - 20260915-117.gravity
- Pin GravityLinux/scripts main (1e3706c): add dracut pre-pivot/emergency
  hook to dump bounded Stage 2 (phram MTD) and initramfs dmesg logs to
  EFI/gravity/logs/.

* Fri Jan 01 2027 Cody Ho <codyho@cs.stanford.edu> - 20260915-116.gravity
- Pin GravityLinux/scripts main (46afdbc): carry dangling /boot/dtb symlink
  handling, hostonly dracut-gravity inclusion, and gravity-diagnose updates
  upstream instead of as local RPM patches.

* Wed Dec 23 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-115.gravity
- Pin GravityLinux/scripts main (6263e4a): Graviton rebrand (update-graviton
  with update-m1n1 compatibility and gravity-diagnose Graviton checks).

* Fri Dec 18 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-114.gravity
- Pin main @ b34d5ae: add Centauri N1 and M5 / M5 Pro (j813, j873s) profiles,
  add gravity_firmware.lzraven for macOS 27+ pbzm/LZRAVEN OTA decompression,
  and select macOS 27.3 OTAs automatically on M5/M6 boards.
- Require liblzraven.so.0()(64bit) in python3-gravity_firmware.

* Tue Dec 08 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-113.gravity
- Pin main @ 6e4b877: fetch *-appl.plist (including *-aufx-flow-appl.plist
  for LSM2 prop 6632 on AID37/42/44) and late-bucket vendor strips in Tier 3 OTA,
  fail closed on missing prop 6632 without host /System/Library leakage, verify
  compiled SHA-256s with delete-and-regenerate on mismatch, and keep beatdrop
  extraction non-fatal in gravity-fwupdate.

* Tue Dec 08 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-112.gravity
- Pin experimental @ 82fecde: load Apple public Root CAs (G1/G2/G3) on top of
  the system CA store in gravity-beatdrop-extract so gdmf.apple.com Tier 3 OTA
  fallback passes TLS verification on Linux/Fedora.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-111.gravity
- Promote to stable Gravity repository.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-110.gravity.experimental
- Pin experimental @ f14e380: extract per-slot tone enable_ar/AR, VirtBass
  fractional orders, ControlFreak true_peak/de-esser/limiter_enabled, exact
  XTC FIRs, MbComp sat/ovs, and LSM2 masking/bands for beatdropd

* Fri Dec 04 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-109.gravity.experimental
- Pin experimental @ d4271ad: return 0 from info() when quiet is set so
  update-m1n1 --quiet succeeds cleanly under set -e

* Wed Dec 02 2026 Gravity Linux maintainers - 20260915-107.gravity.experimental
- Build python3-gravity_firmware directly from gravity-scripts (retiring gravity-installer)
- Add beatdropd speaker tuning extractor (gravity-beatdrop-extract), Neo MTP initramfs retry,
  Neo oca2/wcal Wi-Fi calibration validation, and all M4 board firmware profiles

* Wed Nov 11 2026 Niklas Sheth <hi@niklassheth.com> - 20260915-106.gravity
- Select the J713 firmware profile and require the extractor that supports it.

* Tue Nov 10 2026 Niklas Sheth <hi@niklassheth.com> - 20260915-105.gravity
- Update diagnostics for the normal kernel packages and the audio add-on.

* Sun Nov 08 2026 Niklas Sheth <niklassheth@gmail.com> - 20260915-104.gravity
- gravity-diagnose: check the page size and P3S support instead of a "+16k"
  kernel name, accept T8132 with 26.6.2 firmware and the DEFAULTKERNEL values
  kernel-16k-core, kernel-p3s and kernel-core, check metapackage-core instead
  of the base metapackage, and list the current package names

* Sun Nov 08 2026 Niklas Sheth <niklassheth@gmail.com> - 20260915-103.gravity
- dracut-gravity: include the firmware module in hostonly builds off-device (image builds failed)

* Tue Sep 15 2026 Gravity Linux maintainers - 20260915-102.gravity
- Require gravity-bootloader under its final package name

* Tue Sep 15 2026 Gravity Linux maintainers - 20260915-101.gravity
- Depend on the renamed bootloader package and update diagnostics

* Tue Sep 15 2026 Gravity Linux maintainers - 20260915-100.gravity
- Package Gravity firmware consumers and retain Fedora integration
