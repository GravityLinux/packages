Name:           gravity-audio
Version:        1
Release:        14.gravity%{?dist}
Vendor:         Gravity Linux
Summary:        Headphone UCM and AOP microphone DSP profiles for Apple Silicon Macs
# UCM files follow alsa-ucm-conf-asahi (BSD-3-Clause) or GPL-2.0-or-later;
# WirePlumber rules and microphone filter graphs follow asahi-audio (MIT).
License:        MIT AND BSD-3-Clause AND GPL-2.0-or-later
URL:            https://github.com/GravityLinux
Source0:        LICENSE
Source1:        LICENSE.alsa-ucm-conf-asahi
Source2:        README.md
Source10:       macaudio-j713.conf
Source11:       macaudio-j713-HiFi.conf
Source12:       macaudio-j713-Headphones.conf
Source13:       aop_audio-j713.conf
Source14:       macaudio-j604.conf
Source15:       macaudio-j604-HiFi.conf
Source16:       macaudio-j604-Headphones.conf
Source17:       aop_audio-j604.conf
Source18:       aop_audio-j614.conf
Source19:       aop_audio-j616.conf
Source20:       wireplumber-gravity-audio.conf
Source21:       aop_audio-j715.conf
Source22:       mic-air.json
Source23:       mic-mbp.json
Source24:       macaudio-j715.conf
Source25:       macaudio-j715-HiFi.conf
Source26:       macaudio-j715-Headphones.conf
Source27:       mic-aop-3ch.json
Source28:       mic-aop-2ch.json
Source29:       aop_headphones.conf
Source30:       aop_headphones-HiFi.conf

BuildArch:      noarch
BuildRequires:  systemd-rpm-macros

# Self-contained M4-family headphone UCM and AOP 3-channel microphone DSP.
# Internal speaker protection and DSP are owned by beatdropd; no dependency on
# legacy asahi-audio or speakersafetyd.
Requires:       alsa-ucm-asahi >= 10
Requires:       lv2-triforce >= 0.2.0
Requires:       pipewire-module-filter-chain-lv2
Requires:       wireplumber >= 0.5.1-2
# Seamless upgrade from the earlier J713-only package name.
Provides:       gravity-audio-j713 = %{version}-%{release}
Obsoletes:      gravity-audio-j713 < %{version}-%{release}
# Replace Gravity's legacy forks of the three packages with Fedora's builds.
Obsoletes:      alsa-ucm-asahi = 10-100.gravity%{?dist}
Obsoletes:      alsa-ucm-asahi = 10-101.gravity%{?dist}
Obsoletes:      alsa-ucm-asahi = 10-102.gravity%{?dist}
Obsoletes:      asahi-audio < 10
Conflicts:      asahi-audio
Obsoletes:      speakersafetyd = 2.0.1-100.gravity%{?dist}
Conflicts:      gravity-alsa-ucm-asahi
Conflicts:      gravity-asahi-audio
Conflicts:      gravity-speakersafetyd

%description
ALSA UCM profiles (headphones and internal microphones) and AOP 3-channel
microphone WirePlumber DSP rules for Apple M4-family Macs (J713, J715, J604,
J614, J616). Internal speaker protection and acoustic DSP are provided by
beatdropd.

%prep
%setup -c -T
cp -p %{sources} .

%build

%install
ucm=%{buildroot}%{_datadir}/alsa/ucm2/conf.d
install -Dpm0644 macaudio-j713.conf "$ucm/macaudio/MacBook Air J713.conf"
install -Dpm0644 macaudio-j713-HiFi.conf $ucm/macaudio/j713/HiFi.conf
install -Dpm0644 macaudio-j713-Headphones.conf $ucm/macaudio/j713/Headphones.conf
install -Dpm0644 aop_audio-j713.conf "$ucm/aop_audio/MacBook Air J713 High-Power Audio Interface.conf"
install -Dpm0644 macaudio-j715.conf "$ucm/macaudio/MacBook Air J715 Headphones.conf"
install -Dpm0644 macaudio-j715-HiFi.conf $ucm/macaudio/j715/HiFi.conf
install -Dpm0644 macaudio-j715-Headphones.conf $ucm/macaudio/j715/Headphones.conf
install -Dpm0644 aop_audio-j715.conf "$ucm/aop_audio/MacBook Air J715 High-Power Audio Interface.conf"
install -Dpm0644 macaudio-j604.conf "$ucm/macaudio/MacBook Pro J604.conf"
install -Dpm0644 macaudio-j604-HiFi.conf $ucm/macaudio/j604/HiFi.conf
install -Dpm0644 macaudio-j604-Headphones.conf $ucm/macaudio/j604/Headphones.conf
install -Dpm0644 aop_audio-j604.conf "$ucm/aop_audio/MacBook Pro J604 High-Power Audio Interface.conf"
install -Dpm0644 aop_audio-j614.conf "$ucm/aop_audio/MacBook Pro J614 High-Power Audio Interface.conf"
install -Dpm0644 aop_audio-j616.conf "$ucm/aop_audio/MacBook Pro J616 High-Power Audio Interface.conf"
install -Dpm0644 aop_headphones.conf "$ucm/AOPHeadphones/AOPHeadphones.conf"
install -Dpm0644 aop_headphones-HiFi.conf "$ucm/AOPHeadphones/HiFi.conf"
install -Dpm0644 wireplumber-gravity-audio.conf %{buildroot}%{_datadir}/wireplumber/wireplumber.conf.d/99-gravity-audio.conf
install -Dpm0644 mic-air.json %{buildroot}%{_datadir}/gravity-audio/mic-air.json
install -Dpm0644 mic-mbp.json %{buildroot}%{_datadir}/gravity-audio/mic-mbp.json
install -Dpm0644 mic-aop-3ch.json %{buildroot}%{_datadir}/gravity-audio/mic-aop-3ch.json
install -Dpm0644 mic-aop-2ch.json %{buildroot}%{_datadir}/gravity-audio/mic-aop-2ch.json

%files
%license LICENSE LICENSE.alsa-ucm-conf-asahi
%doc README.md
"%{_datadir}/alsa/ucm2/conf.d/macaudio/MacBook Air J713.conf"
%{_datadir}/alsa/ucm2/conf.d/macaudio/j713/
"%{_datadir}/alsa/ucm2/conf.d/aop_audio/MacBook Air J713 High-Power Audio Interface.conf"
"%{_datadir}/alsa/ucm2/conf.d/macaudio/MacBook Air J715 Headphones.conf"
%{_datadir}/alsa/ucm2/conf.d/macaudio/j715/
"%{_datadir}/alsa/ucm2/conf.d/aop_audio/MacBook Air J715 High-Power Audio Interface.conf"
"%{_datadir}/alsa/ucm2/conf.d/macaudio/MacBook Pro J604.conf"
%{_datadir}/alsa/ucm2/conf.d/macaudio/j604/
"%{_datadir}/alsa/ucm2/conf.d/aop_audio/MacBook Pro J604 High-Power Audio Interface.conf"
"%{_datadir}/alsa/ucm2/conf.d/aop_audio/MacBook Pro J614 High-Power Audio Interface.conf"
"%{_datadir}/alsa/ucm2/conf.d/aop_audio/MacBook Pro J616 High-Power Audio Interface.conf"
%{_datadir}/alsa/ucm2/conf.d/AOPHeadphones/
%{_datadir}/wireplumber/wireplumber.conf.d/99-gravity-audio.conf
%{_datadir}/gravity-audio/

%changelog
* Sat Jan 02 2027 Cody Ho <codyho@stanford.edu> - 1-14.gravity
- Normalize AOPHeadphones volume scaling: park CS42L84 Jack DAC at 232
  (-12 dB) in BootSequence and EnableSequence instead of exposing the
  hardware mixer (+12 dB max at 100%) to PipeWire, and force soft-mixer
  in WirePlumber so 0-100% scales smoothly up to -12 dB.

* Sat Jan 02 2027 Cody Ho <codyho@stanford.edu> - 1-13.gravity
- Add generic ALSA UCM2 profile for AOPHeadphones (CS42L84 3.5mm headphone
  jack across M4/M4 Pro/M4 Max/M5 Pro Macs including Mac mini J773g),
  mapping PipeWire volume control to Jack DAC and initializing BootSequence
  to -8 dB (240) with ASP RX CH1/CH2 routing.

* Fri Jan 01 2027 Cody Ho <codyho@stanford.edu> - 1-12.gravity
- WirePlumber: match raw AppleAOPMic capture devices (M5 Air J813/J815 3ch
  and MacBook Neo J700 2ch) and apply +40 dB mono gain + 120 Hz HPF filters
  (mic-aop-3ch.json, mic-aop-2ch.json), hiding RawMics.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 1-11.gravity
- Obsolete and conflict with Fedora asahi-audio (< 10) so plain dnf update
  migrates cleanly to gravity-audio + beatdropd without --allowerasing.

* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 1-10.gravity
- Promote to stable Gravity repository.

* Fri Dec 04 2026 Cody Ho <codyho@cs.stanford.edu> - 1-9.gravity.experimental
- Enable node.software-dsp in WirePlumber main profile so the triforce
  beamforming microphone filter-chain actually loads and hides RawMics.
* Fri Dec 04 2026 Cody Ho <codyho@cs.stanford.edu> - 1-8.gravity.experimental
- Rename gravity-audio-j713 to gravity-audio (with Provides/Obsoletes for
  seamless upgrades) and add J715 headphone-only macaudio UCM profile.
* Thu Dec 04 2026 Cody Ho <codyho@cs.stanford.edu> - 1-7.gravity.experimental
- Bundle minimal MIT 3-channel AOP microphone beamforming graphs
  (mic-air.json, mic-mbp.json) and RawMics WirePlumber rule directly; drop
  Requires: asahi-audio completely so Experimental images stay free of
  legacy asahi-audio while supporting J713/J715/J604/J614/J616 microphones.
* Wed Dec 02 2026 Gravity Linux maintainers - 1-6.gravity.experimental
- Trim gravity-audio-j713 to headphones and AOP microphone profiles only;
  delegate internal speaker protection and DSP to beatdropd

* Sun Nov 15 2026 Niklas Sheth <hi@niklassheth.com> - 1-5.gravity
- Require LSP 1.2.24 for the true-peak limiter mode
- Rely on asahi-audio for the PipeWire LV2 module dependency

* Sun Nov 15 2026 Niklas Sheth <hi@niklassheth.com> - 1-4.gravity
- Add the J713 2.8 kHz fourth-order crossover and reduce input drive by 3.5 dB
- Retain the 9/6 V final ceilings and the 4096-frame thermal profile

* Sat Nov 14 2026 Niklas Sheth <hi@niklassheth.com> - 1-3.gravity
- Retain the Fedora 4096-frame speaker-protection cadence

* Sat Nov 14 2026 Niklas Sheth <hi@niklassheth.com> - 1-2.gravity
- Own the J713 speaker graph with final 9 V woofer and 6 V tweeter peak ceilings
- Use the M4 tweeter thermal model and 130/120 C woofer/tweeter limits
- Keep Fedora packages unchanged and generate only the microphone alias

* Mon Nov 09 2026 Niklas Sheth <niklassheth@gmail.com> - 1-1.gravity
- Ship the J713 (MacBook Air 13", M4) UCM profiles, DSP rules and
  speakersafetyd profile as an add-on to Fedora's alsa-ucm-asahi, asahi-audio
  and speakersafetyd, replacing Gravity's forks of those packages
