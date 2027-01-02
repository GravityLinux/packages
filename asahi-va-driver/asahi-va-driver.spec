%global commit 60e1558f1585ebc9519843cb753e957a7cbb1373
Name:           asahi-va-driver
Vendor:         Gravity Linux
Version:        2.0
Release:        2.20261203git60e1558.gravity%{?dist}
Summary:        VA-API backend driver for Apple Silicon V4L2 stateless video decoders

License:        GPL-3.0-or-later
URL:            https://github.com/AsahiLinux/asahi-va-driver
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

ExclusiveArch:  aarch64

BuildRequires:  gcc
BuildRequires:  kernel-headers
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libva) >= 1.10.0

Requires:       avd-fw
Requires:       libva >= 1.10.0

%description
asahi-va-driver is a VA-API (libva) backend driver (asahi_drv_video.so) that
bridges VA-API clients such as Firefox, mpv, and FFmpeg to the V4L2 stateless
Request API exposed by the Apple Video Decoder (AVD) kernel driver, enabling
hardware H.264, HEVC, VP9, and AV1 video decoding on Apple Silicon.

%prep
%autosetup -n asahi-va-driver-%{commit} -p1

%build
%meson
%meson_build

%install
%meson_install

%files
%license COPYING
%doc README
%{_libdir}/dri/asahi_drv_video.so

%changelog
* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 2.0-2.20261203git60e1558.gravity
- Promote to stable Gravity repository.

* Thu Dec 03 2026 Cody Ho <codyho@cs.stanford.edu> - 2.0-1.20261203git60e1558.gravity.experimental
- Initial package of AsahiLinux/asahi-va-driver (asahi_drv_video.so) for
  AVD VA-API hardware video decoding (H.264, HEVC, VP9, AV1).
