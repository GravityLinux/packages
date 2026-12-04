%bcond check 1

Name:           beatdropd
Version:        0.1.0
Release:        2.gravity.experimental%{?dist}
Vendor:         Gravity Linux
Summary:        Unified speaker safety and acoustic DSP daemon for Apple Silicon Macs

License:        GPL-2.0-or-later
URL:            https://github.com/GravityLinux/beatdropd
Source0:        %{name}-%{version}.tar.gz

ExclusiveArch:  aarch64

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  gcc
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  systemd-rpm-macros

Requires:       pipewire
Requires:       wireplumber
Requires:       systemd-udev
Requires:       python3-gravity_firmware >= 20260915-107.gravity
# Replace speakersafetyd cleanly on systems migrating to beatdropd.
Conflicts:      speakersafetyd

%description
beatdropd provides real-time speaker protection (thermal, excursion, velocity,
and power-rail safety) and acoustic DSP for Apple Silicon Macs on Linux, paired
with a native PipeWire sink bridge. Per-model speaker tuning configs are
compiled locally by gravity-beatdrop-extract; no Apple tuning blobs are
distributed in this package.

%prep
%autosetup -n %{name}-%{version} -p1
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires -f pipewire

%build
%cargo_build -f pipewire
%{cargo_license_summary -f pipewire}
%{cargo_license -f pipewire} > LICENSE.dependencies

%if %{with check}
%check
%cargo_test -f pipewire
%endif

%install
install -Dpm0755 target/rpm/%{name} %{buildroot}%{_bindir}/%{name}
install -Dpm0644 deploy/beatdropd.service %{buildroot}%{_unitdir}/beatdropd.service
install -Dpm0644 deploy/beatdropd-pipewire.service %{buildroot}%{_userunitdir}/beatdropd-pipewire.service
install -Dpm0644 deploy/99-beatdropd.conf %{buildroot}%{_datadir}/wireplumber/wireplumber.conf.d/99-beatdropd.conf
install -Dpm0644 deploy/beatdropd.sysusers %{buildroot}%{_sysusersdir}/beatdropd.conf
install -Dpm0644 deploy/95-beatdropd.rules %{buildroot}%{_udevrulesdir}/95-beatdropd.rules
install -dm0755 %{buildroot}%{_sharedstatedir}/beatdropd

%pre
%sysusers_create_compat deploy/beatdropd.sysusers

%post
%systemd_post beatdropd.service
%systemd_user_post beatdropd-pipewire.service
# On live Apple Silicon systems, compile the host's AID<n>.json config if missing.
# Prefer Tier 1 (<ESP>/gravity/all_firmware.tar.gz) when available, falling back
# to Tier 2 (local macOS volume) and Tier 3 (Apple OTA CDN).
if [ -d /proc/device-tree ] && [ -x %{_bindir}/gravity-beatdrop-extract ]; then
    (
        esp_dir=/run/.beatdrop-esp
        umount_esp=0
        cleanup() {
            if [ "$umount_esp" = 1 ]; then
                umount "$esp_dir" 2>/dev/null || :
                rmdir "$esp_dir" 2>/dev/null || :
            fi
        }
        trap cleanup EXIT
        all_fw=""
        if [ -r /usr/share/gravity-scripts/functions.sh ]; then
            . /usr/share/gravity-scripts/functions.sh
            if mount_sys_esp "$esp_dir" 2>/dev/null; then
                umount_esp=1
                if [ -f "$esp_dir/gravity/all_firmware.tar.gz" ]; then
                    all_fw="$esp_dir/gravity/all_firmware.tar.gz"
                fi
            fi
        fi
        if [ -n "$all_fw" ]; then
            %{_bindir}/gravity-beatdrop-extract --output-dir %{_sharedstatedir}/beatdropd --all-firmware "$all_fw" --fetch-apple >/dev/null 2>&1 || :
        else
            %{_bindir}/gravity-beatdrop-extract --output-dir %{_sharedstatedir}/beatdropd --fetch-apple >/dev/null 2>&1 || :
        fi
    )
fi

%preun
%systemd_preun beatdropd.service
%systemd_user_preun beatdropd-pipewire.service

%postun
%systemd_postun_with_restart beatdropd.service
%systemd_user_postun_with_restart beatdropd-pipewire.service

%files
%license LICENSE
%license LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_unitdir}/beatdropd.service
%{_userunitdir}/beatdropd-pipewire.service
%{_datadir}/wireplumber/wireplumber.conf.d/99-beatdropd.conf
%{_sysusersdir}/beatdropd.conf
%{_udevrulesdir}/95-beatdropd.rules
%dir %attr(0755,beatdropd,beatdropd) %{_sharedstatedir}/beatdropd

%changelog
* Wed Dec 02 2026 Gravity Linux maintainers - 0.1.0-1.gravity.experimental
- Initial experimental package of beatdropd with native PipeWire sink bridge
- Replaces speakersafetyd and per-model speaker LV2 filter graphs across all Apple Silicon Macs
