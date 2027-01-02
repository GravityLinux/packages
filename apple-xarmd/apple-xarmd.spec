# SPDX-License-Identifier: GPL-2.0-or-later
%global commit 6ddc0e49d0c520d42a0c85acee95fed706afa79e
%bcond check 1

Name:           apple-xarmd
Version:        0.1.0
Release:        1.gravity%{?dist}
Vendor:         Gravity Linux
Summary:        Apple SEP Gigalocker (xarm) anti-replay storage daemon

License:        GPL-2.0-or-later
URL:            https://github.com/GravityLinux/xarmd
Source0:        %{url}/archive/%{commit}/xarmd-%{commit}.tar.gz
Source1:        apple-xarmd.service
Source2:        90-apple-xarmd.rules

ExclusiveArch:  aarch64

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  gcc
BuildRequires:  systemd-rpm-macros

Requires:       systemd-udev

%description
apple-xarmd services Apple Secure Enclave Processor (SEP) anti-replay storage
requests over the apple-sep-xarm RPMSG endpoint, persisting Gigalocker (.gl)
slots via O_DIRECT on the internal Apple_APFS_ISC partition.

%prep
%autosetup -n xarmd-%{commit} -p1
%cargo_prep

%build
%cargo_build

%if %{with check}
%check
%cargo_test
%endif

%install
install -Dpm0755 target/rpm/%{name} %{buildroot}%{_libexecdir}/%{name}
install -Dpm0644 %{SOURCE1} %{buildroot}%{_unitdir}/apple-xarmd.service
install -Dpm0644 %{SOURCE2} %{buildroot}%{_udevrulesdir}/90-apple-xarmd.rules

%post
%systemd_post apple-xarmd.service
if [ -d /sys/class/rpmsg ] && command -v udevadm >/dev/null 2>&1; then
    udevadm trigger --subsystem-match=rpmsg --attr-match=name=apple-sep-xarm || :
fi

%preun
%systemd_preun apple-xarmd.service

%postun
%systemd_postun_with_restart apple-xarmd.service

%files
%license LICENSE
%doc README.md
%{_libexecdir}/%{name}
%{_unitdir}/apple-xarmd.service
%{_udevrulesdir}/90-apple-xarmd.rules

%changelog
* Fri Jan 01 2027 Cody Ho <codyho@stanford.edu> - 0.1.0-1.gravity
- Initial Gravity Linux package of apple-xarmd (6ddc0e4) with udev-triggered
  systemd service.
