%global commit f872eb0b1ba3c6ee429a5cbe2973b90be13d049f
%bcond check 1

Name:           beatdropd
Version:        0.1.0
Release:        12.gravity%{?dist}
Vendor:         Gravity Linux
Summary:        Unified speaker safety and acoustic DSP daemon for Apple Silicon Macs

License:        GPL-2.0-or-later
URL:            https://github.com/GravityLinux/beatdropd
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

ExclusiveArch:  aarch64

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  gcc
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  systemd-rpm-macros

Requires:       pipewire
Requires:       wireplumber
Requires:       systemd-udev
Requires:       python3-gravity_firmware >= 20260915-113.gravity
Requires(post): python3-gravity_firmware >= 20260915-113.gravity
# Replace speakersafetyd cleanly on systems migrating to beatdropd.
Obsoletes:      speakersafetyd < 10
Conflicts:      speakersafetyd

%description
beatdropd provides real-time speaker protection (thermal, excursion, velocity,
and power-rail safety) and acoustic DSP for Apple Silicon Macs on Linux, paired
with a native PipeWire sink bridge. Per-model speaker tuning configs are
compiled locally by gravity-beatdrop-extract; no Apple tuning blobs are
distributed in this package.

%prep
%autosetup -n beatdropd-%{commit} -p1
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
install -Dpm0755 deploy/beatdropd-ensure-config %{buildroot}%{_libexecdir}/beatdropd-ensure-config
install -Dpm0644 deploy/beatdropd-setup.service %{buildroot}%{_unitdir}/beatdropd-setup.service
install -Dpm0644 deploy/beatdropd-setup-online.service %{buildroot}%{_unitdir}/beatdropd-setup-online.service
install -Dpm0644 deploy/beatdropd.service %{buildroot}%{_unitdir}/beatdropd.service
install -Dpm0644 deploy/beatdropd-pipewire.service %{buildroot}%{_userunitdir}/beatdropd-pipewire.service
install -Dpm0644 deploy/85-beatdropd.preset %{buildroot}%{_presetdir}/85-beatdropd.preset
install -Dpm0644 deploy/85-beatdropd-user.preset %{buildroot}%{_userpresetdir}/85-beatdropd-user.preset
install -Dpm0644 deploy/99-beatdropd.conf %{buildroot}%{_datadir}/wireplumber/wireplumber.conf.d/99-beatdropd.conf
install -Dpm0644 deploy/beatdropd.sysusers %{buildroot}%{_sysusersdir}/beatdropd.conf
install -Dpm0644 deploy/95-beatdropd.rules %{buildroot}%{_udevrulesdir}/95-beatdropd.rules
install -dm0755 %{buildroot}%{_sharedstatedir}/beatdropd

%pre
%sysusers_create_compat deploy/beatdropd.sysusers

%post
%systemd_post beatdropd-setup.service beatdropd-setup-online.service beatdropd.service
%systemd_user_post beatdropd-pipewire.service
# On live Apple Silicon systems, compile the host's AID<n>.json config if missing.
# Prefer Tier 1 (<ESP>/gravity/all_firmware.tar.gz) when available, falling back
# to Tier 2 (local macOS volume) and Tier 3 (Apple OTA CDN).
if command -v logger >/dev/null 2>&1; then
    BEATDROPD_RESTART_ON_EXTRACT=1 %{_libexecdir}/beatdropd-ensure-config 2>&1 | logger -t beatdropd-ensure-config || :
else
    BEATDROPD_RESTART_ON_EXTRACT=1 %{_libexecdir}/beatdropd-ensure-config >/dev/null 2>&1 || :
fi

%preun
%systemd_preun beatdropd-setup.service beatdropd-setup-online.service beatdropd.service
%systemd_user_preun beatdropd-pipewire.service

%postun
%systemd_postun beatdropd-setup.service beatdropd-setup-online.service
%systemd_postun_with_restart beatdropd.service
%systemd_user_postun_with_restart beatdropd-pipewire.service

%files
%license LICENSE
%license LICENSE.dependencies
%doc README.md
%{_bindir}/%{name}
%{_libexecdir}/beatdropd-ensure-config
%{_unitdir}/beatdropd-setup.service
%{_unitdir}/beatdropd-setup-online.service
%{_unitdir}/beatdropd.service
%{_userunitdir}/beatdropd-pipewire.service
%{_presetdir}/85-beatdropd.preset
%{_userpresetdir}/85-beatdropd-user.preset
%{_datadir}/wireplumber/wireplumber.conf.d/99-beatdropd.conf
%{_sysusersdir}/beatdropd.conf
%{_udevrulesdir}/95-beatdropd.rules
%dir %attr(0755,beatdropd,beatdropd) %{_sharedstatedir}/beatdropd

%changelog
* Tue Dec 08 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-12.gravity
- Pin beatdropd main f872eb0: delete stale/mismatched configs before regenerating,
  stage-verify before atomic install into /var/lib/beatdropd, and reset/restart
  failed beatdropd.service on dnf update.
- Require python3-gravity_firmware >= 20260915-113.gravity (including Requires(post))
  for the *-aufx-flow-appl.plist Tier 3 OTA and hash-verification fixes.
- Log %%post beatdropd-ensure-config output to syslog instead of /dev/null.

* Tue Dec 08 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-11.gravity
- Pin beatdropd main f99d9f6: allow hardware apple,speaker-id on single-tuning
  boards (e.g. 13-inch M4 MacBook Air J713 / AID37) whose macOS tuning bundle
  ships only a unified general strip, while keeping strict exact-match
  fail-closed behavior on multi-vendor boards.

* Tue Dec 08 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-10.gravity
- Pin beatdropd main b45df62: switch beatdropd-setup-online.service to
  Type=exec with Restart=on-failure (10s x 12) so slow Wi-Fi/DNS association
  retries cleanly and restarts beatdropd once online.
- Require python3-gravity_firmware >= 20260915-112.gravity (Apple Root CA TLS
  fix for gdmf.apple.com) and pass BEATDROPD_RESTART_ON_EXTRACT=1 in %%post so
  failed upgrades recover immediately on dnf update.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-9.gravity
- Pin beatdropd main 2f9b216:
  - 2ee460a: achieve 0-ULP bit-exact parity across all 10 DSP stages
    (Norm, Tone1/2/3, LSM)
  - 2f9b216: harden LSM/Tone/IPC/config fail-closed safety paths, validate
    config_valid in beatdropd-ensure-config, and clear all dead code & clippy lints

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-8.gravity
- Obsolete speakersafetyd (< 10) so plain dnf update replaces it cleanly.
- Pin beatdropd main 5ca30dd and package beatdropd-setup-online.service so
  upgraded installs without ESP AudioTunings automatically fetch tunings
  and start beatdropd once online.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-7.gravity
- Promote to stable Gravity repository.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-6.gravity.experimental
- Pin beatdropd main 97570ea (modular bit-exact clean-room 10-stage DSP,
  linear-phase 5-band LSM2 mechanical limiter with DFT SFM masking, mono
  Norm/Tone parity, Norm/ToneMeister/ControlFreak/LSM Pdef residual fixes,
  auto-reextraction of stale configs, and refreshed fleet config schema & hashes)
- Require python3-gravity_firmware >= 20260915-110.gravity for paired extractor

* Fri Dec 04 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-5.gravity.experimental
- Pin beatdropd main 67eaff7 (separate PipeWire stream pause from explicit
  desktop mute, raise idle hold to 3 s, add 3-period silent clock-settle
  pre-roll and 10 ms raised-cosine fade-in/out ramps to eliminate speaker pops)

* Fri Dec 04 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-4.gravity.experimental
- Pin beatdropd main 13e07d5 (MCA V/I sense 14.0 V / 3.75 A defaults, DMA skew
  tolerance, PCM discovery ranking, idle sense drop/prepare, dBV_rms -> Vpk fix,
  and conservative per-driver max hardware Vfs resolution)

* Fri Dec 04 2026 Gravity Linux maintainers - 0.1.0-3.gravity.experimental
- Add 85-beatdropd{,-user}.preset so beatdropd services are enabled by default on fresh images
- Add beatdropd-setup.service and /usr/libexec/beatdropd-ensure-config for first-boot offline ESP config extraction

* Wed Dec 02 2026 Gravity Linux maintainers - 0.1.0-1.gravity.experimental
- Initial experimental package of beatdropd with native PipeWire sink bridge
- Replaces speakersafetyd and per-model speaker LV2 filter graphs across all Apple Silicon Macs
