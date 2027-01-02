%global commit 37eef0fa439e41f822bee97f359d652f5dbc4a7a
%bcond check 1

Name:           liblzraven
Version:        0.1.0
Release:        1.gravity%{?dist}
Vendor:         Gravity Linux
Summary:        Clean-room Rust library and CLI for Apple LZRAVEN (0xD05) and pbzm

License:        GPL-2.0-or-later
URL:            https://github.com/GravityLinux/liblzraven-rs
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

ExclusiveArch:  aarch64 x86_64

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  gcc

%description
Clean-room Rust encoder and decoder for Apple LZRAVEN (COMPRESSION_LZRAVEN,
0xD05) streams and pbzm OTA containers, providing liblzraven.so.0 (C ABI)
and the lzraven command-line tool.

%package devel
Summary:        Development headers and pkg-config file for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Development headers, unversioned shared library symlink, and pkg-config
metadata for building C/C++ programs against %{name}.

%prep
%autosetup -n liblzraven-rs-%{commit} -p1
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires

%build
%cargo_build

%if %{with check}
%check
%cargo_test
%endif

%install
install -Dpm0755 target/rpm/liblzraven.so %{buildroot}%{_libdir}/liblzraven.so.%{version}
ln -s liblzraven.so.%{version} %{buildroot}%{_libdir}/liblzraven.so.0
ln -s liblzraven.so.0 %{buildroot}%{_libdir}/liblzraven.so
install -Dpm0755 target/rpm/lzraven %{buildroot}%{_bindir}/lzraven
install -Dpm0644 include/lzraven.h %{buildroot}%{_includedir}/lzraven.h
install -dpm0755 %{buildroot}%{_libdir}/pkgconfig
cat > %{buildroot}%{_libdir}/pkgconfig/lzraven.pc <<EOF
prefix=%{_prefix}
exec_prefix=%{_prefix}
libdir=%{_libdir}
includedir=%{_includedir}

Name: liblzraven
Description: Clean-room Rust library for Apple LZRAVEN (0xD05) and pbzm
Version: %{version}
Libs: -L\${libdir} -llzraven
Cflags: -I\${includedir}
EOF

%files
%license LICENSE
%doc README.md SOURCES.md
%{_libdir}/liblzraven.so.0
%{_libdir}/liblzraven.so.%{version}
%{_bindir}/lzraven

%files devel
%license LICENSE
%{_includedir}/lzraven.h
%{_libdir}/liblzraven.so
%{_libdir}/pkgconfig/lzraven.pc

%changelog
* Fri Dec 18 2026 Cody Ho <codyho@cs.stanford.edu> - 0.1.0-1.gravity
- Initial Gravity Linux package of liblzraven (liblzraven.so.0, lzraven CLI,
  and -devel headers/pkg-config) pinned to GravityLinux/liblzraven-rs 37eef0f.
