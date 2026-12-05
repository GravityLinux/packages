# Set only after the packaged artwork has been relicensed and reviewed.
%{!?gravity_artwork_license:%{error:Set gravity_artwork_license after reviewing the artwork license}}
Name:           gravity-logos
Vendor:         Gravity Linux
Version:        20260915
Release:        102.gravity%{?dist}
Summary:        Gravity Linux boot and desktop artwork
License:        %{gravity_artwork_license}
URL:            https://github.com/GravityLinux/artwork
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
Provides:       system-logos
Provides:       system-logos(bootloader)
Conflicts:      fedora-logos

%description
Gravity Linux logos for the bootloader and desktop. Artwork copyright licensing
and Gravity trademarks are separate; consult the source license.

%prep
%autosetup

%build

%install
# Stable path for consumers that embed these images in another binary.
install -d %{buildroot}%{_datadir}/gravity-logos
install -pm0644 LICENSE README.md TRADEMARKS.md %{buildroot}%{_datadir}/gravity-logos/
install -Dpm0644 logos/png_128/GravityLinux_logomark.png %{buildroot}%{_datadir}/pixmaps/bootloader/bootlogo_128.png
install -Dpm0644 logos/png_256/GravityLinux_logomark.png %{buildroot}%{_datadir}/pixmaps/bootloader/bootlogo_256.png
install -Dpm0644 logos/icns/GravityLinux_logomark.icns %{buildroot}%{_datadir}/pixmaps/bootloader/gravity.icns
install -Dpm0644 logos/svg/GravityLinux_logomark.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/gravity-logo-icon.svg
install -Dpm0644 logos/svg/GravityLinux_logomark.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/distributor-logo.svg
install -Dpm0644 logos/svg/GravityLinux_logomark.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/places/start-here.svg
for sz in 16 32 48 64 128 256; do
    install -Dpm0644 "logos/png_${sz}/GravityLinux_logomark.png" \
        "%{buildroot}%{_datadir}/icons/hicolor/${sz}x${sz}/places/start-here.png"
done
install -Dpm0644 logos/boot_logo.ppm %{buildroot}%{_datadir}/pixmaps/bootloader/boot_logo.ppm

%files
%license LICENSE README.md TRADEMARKS.md logos/licenses/*
%{_datadir}/gravity-logos/
%{_datadir}/pixmaps/bootloader/
%{_datadir}/icons/hicolor/scalable/apps/gravity-logo-icon.svg
%{_datadir}/icons/hicolor/scalable/apps/distributor-logo.svg
%{_datadir}/icons/hicolor/scalable/places/start-here.svg
%{_datadir}/icons/hicolor/*/places/start-here.png

%changelog
* Sat Dec 05 2026 Cody Ho <codyho@cs.stanford.edu> - 20260915-102.gravity
- Install start-here and distributor-logo icons in hicolor so KDE Plasma Kickoff and desktop menus display the Gravity Linux logomark

* Tue Sep 15 2026 Gravity Linux maintainers - 20260915-101.gravity
- Adopt CC BY 4.0 artwork and ship notices for embedding consumers

* Tue Sep 15 2026 Gravity Linux maintainers - 20260915-100.gravity
- Package Gravity bootloader and desktop artwork
