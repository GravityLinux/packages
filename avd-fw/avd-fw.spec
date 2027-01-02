%global commit 09e88568aebbb04c75a3ccb60e6e2ee41765da5e
%global debug_package %{nil}
%bcond patent_codecs 1

Name:           avd-fw
Vendor:         Gravity Linux
Version:        0.2
Release:        2.20261128git09e8856.gravity%{?dist}
Summary:        Open-source firmware for the Apple Video Decoder (AVD)

License:        MIT
URL:            https://github.com/sofus13/avd-fw
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch0:         0001-avd-cm3-keep-vector-table-first-and-lld-compat.patch

BuildArch:      noarch

BuildRequires:  clang
BuildRequires:  lld
BuildRequires:  llvm
BuildRequires:  meson >= 1.4.0
BuildRequires:  ninja-build

%description
Open-source Cortex-M3 firmware for the Apple Video Decoder (AVD) hardware
block on Apple Silicon Macs (M1-M5 and A18 Pro / MacBook Neo), enabling
stateless V4L2 hardware video decoding via the apple-avd kernel driver.

%prep
%autosetup -n avd-fw-%{commit} -p1
# Provide a deterministic version string when building from a git archive tarball.
sed -i 's|version: run_command.*|version: '\''09e8856'\'',|' meson.build

%build
# Bare-metal Cortex-M3 cross-build: do not inherit host aarch64/x86_64 flags.
unset CFLAGS CXXFLAGS LDFLAGS
export CFLAGS="-Os"
export LDFLAGS="-fuse-ld=lld"
meson setup build \
    --cross-file=./llvm.ini \
    --prefix=%{_prefix} \
%if %{with patent_codecs}
    -Dvideo-codecs=all
%else
    -Dvideo-codecs=all_free
%endif
ninja -C build

%install
DESTDIR=%{buildroot} ninja -C build install

%files
%license LICENSE
%dir %{_prefix}/lib/firmware/apple
%{_prefix}/lib/firmware/apple/avd-fw-v*.bin

%changelog
* Sun Dec 06 2026 Cody Ho <codyho@cs.stanford.edu> - 0.2-2.20261128git09e8856.gravity
- Promote to stable Gravity repository.

* Thu Dec 03 2026 Cody Ho <codyho@cs.stanford.edu> - 0.2-1.20261128git09e8856.gravity.experimental
- Initial package of open-source AVD firmware (avd-next-fw 09e8856) matching
  the kernel's bits/220-avd driver (H.264, HEVC, VP9, AV1 on M1-M5 & Neo).
