# SPDX-License-Identifier: GPL-2.0-or-later
%global commit 632571c36580eb41717145316762b81bdfc7624d

Name:           libfprint
Vendor:         Gravity Linux
Version:        1.94.100
Release:        100.gravity%{?dist}
Summary:        Toolkit for fingerprint scanner (with Apple Silicon Touch ID support)

# Most of the code is LGPL-2.1-or-later
# libfprint/nbis is NIST-PD
License:        LGPL-2.1-or-later AND NIST-PD
URL:            https://github.com/GravityLinux/libfprint
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        50-gravity-apple-mesa.conf
Source2:        gravity-apple-mesa-fprintd.cil

ExclusiveArch:  aarch64

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  git
BuildRequires:  openssl-devel
BuildRequires:  pkgconfig(glib-2.0) >= 2.50
BuildRequires:  pkgconfig(gio-2.0) >= 2.44.0
BuildRequires:  pkgconfig(gusb) >= 0.3.0
BuildRequires:  pkgconfig(nss)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  gtk-doc
BuildRequires:  libgudev-devel
# For udev.pc and systemd unitdir macros
BuildRequires:  systemd
BuildRequires:  systemd-rpm-macros
BuildRequires:  gobject-introspection-devel
BuildRequires:  selinux-policy
BuildRequires:  selinux-policy-devel
# For internal CI tests; umockdev 0.13.2 has an important locking fix
BuildRequires:  python3-cairo python3-gobject cairo-devel
BuildRequires:  umockdev >= 0.13.2

Provides:       libfprint(apple-mesa) = %{version}-%{release}
Requires:       (%{name}-selinux = %{version}-%{release} if selinux-policy-targeted)

%description
libfprint offers support for consumer fingerprint reader devices, including
Gravity Linux's apple_mesa driver for Apple Silicon Touch ID sensors over
spidev and SEP RPMSG.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%package        tests
Summary:        Tests for the %{name} package
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    tests
The %{name}-tests package contains tests that can be used to verify
the functionality of the installed %{name} package.

%package        selinux
Summary:        SELinux policy module for Apple Silicon Touch ID in fprintd
BuildArch:      noarch
License:        GPL-2.0-or-later
Requires:       %{name} = %{version}-%{release}
%selinux_requires_min

%description    selinux
SELinux CIL policy module allowing Fedora's confined fprintd_t domain to
access Apple Silicon Touch ID spidev/SEP rpmsg character devices and read-only
factory calibration data from Apple_APFS_ISC.

%prep
%autosetup -S git -n %{name}-%{commit}

%build
# Include the virtual image driver for integration tests
%meson -Ddrivers=all
%meson_build

%install
%meson_install
# Relocate modprobe.d config from /etc to distro /usr/lib/modprobe.d
if [ -f %{buildroot}%{_sysconfdir}/modprobe.d/apple-mesa-spidev.conf ]; then
    install -Dpm0644 %{buildroot}%{_sysconfdir}/modprobe.d/apple-mesa-spidev.conf \
        %{buildroot}%{_modprobedir}/apple-mesa-spidev.conf
    rm -f %{buildroot}%{_sysconfdir}/modprobe.d/apple-mesa-spidev.conf
    rmdir --ignore-fail-on-non-empty %{buildroot}%{_sysconfdir}/modprobe.d %{buildroot}%{_sysconfdir}
fi
install -Dpm0644 %{SOURCE1} %{buildroot}%{_unitdir}/fprintd.service.d/50-gravity-apple-mesa.conf
install -Dpm0644 %{SOURCE2} %{buildroot}%{_datadir}/selinux/packages/targeted/gravity-apple-mesa-fprintd.cil

%ldconfig_scriptlets

%post selinux
%selinux_modules_install %{_datadir}/selinux/packages/targeted/gravity-apple-mesa-fprintd.cil

%postun selinux
%selinux_modules_uninstall gravity-apple-mesa-fprintd

%files
%license COPYING
%doc NEWS THANKS AUTHORS README.md
%{_libdir}/*.so.*
%{_libdir}/girepository-1.0/*.typelib
%{_udevhwdbdir}/60-autosuspend-libfprint-2.hwdb
%{_udevrulesdir}/70-libfprint-2.rules
%{_modprobedir}/apple-mesa-spidev.conf
%{_unitdir}/fprintd.service.d/50-gravity-apple-mesa.conf
%{_datadir}/metainfo/org.freedesktop.libfprint.metainfo.xml

%files devel
%doc HACKING.md
%{_includedir}/*
%{_libdir}/*.so
%{_libdir}/pkgconfig/%{name}-2.pc
%{_datadir}/gir-1.0/*.gir
%{_datadir}/gtk-doc/html/libfprint-2/

%files tests
%{_libexecdir}/installed-tests/libfprint-2/
%{_datadir}/installed-tests/libfprint-2/

%files selinux
%{_datadir}/selinux/packages/targeted/gravity-apple-mesa-fprintd.cil

%changelog
* Fri Jan 01 2027 Cody Ho <codyho@stanford.edu> - 1.94.100-100.gravity
- Package GravityLinux/libfprint apple-mesa rebased on upstream v1.94.100
  (commit 632571c).
- Add fprintd.service drop-in allowing char-rpmsg and read-only block-blkext
  access and ordering after apple-xarmd.service.
- Add conditional libfprint-selinux subpackage with CIL rules for fprintd_t.
