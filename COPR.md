# Git-backed COPR builds

COPR project: `adevwithanidea/gravity`.
Packaging repository: `https://github.com/GravityLinux/packages.git`.

COPR clones the packaging repository and runs `.copr/Makefile` to prepare
the SRPM on its own worker, then builds and signs the binary RPMs. There is
no local SRPM upload in this workflow. `sources.json` pins separate source
repositories; `downloads.lock.json` pins downloaded inputs.

## First Git-backed build

Publish the packaging commits and make the repository publicly readable over
HTTPS. An unauthenticated `git ls-remote` must work. For packages with Git source
recipes, also publish the pinned source commit at the URL in `sources.json`.
Local source checkouts are not available on COPR workers.

In the project's new-build form, choose the SCM/Git source type:

| Field | Value for gravity-repos |
| --- | --- |
| Clone URL | `https://github.com/GravityLinux/packages.git` |
| SCM type | `git` |
| Committish | Full published packaging commit SHA |
| Subdirectory | Leave empty |
| Spec File | `gravity-repos/gravity-repos.spec` |
| SRPM build method | `make_srpm` (shown as "make srpm" in some interfaces) |
| Chroot | `fedora-44-aarch64` |

For another package, change Spec File to `PACKAGE/PACKAGE.spec`. Do not use
a raw spec URL: the shared builder needs the rest of this repository, including
source pins, patches, configuration and the signing key.

For the bootloader, use `gravity-bootloader/gravity-bootloader.spec`. Its source repository is
`https://github.com/GravityLinux/bootloader.git`. RPMs are named `gravity-bootloader`,
`gravity-bootloader-stage1` and `gravity-bootloader-tools`; upstream binary names, Python module
names and installed `/usr/lib64/m1n1` paths remain compatible with the boot chain.

Use `gravity-repos` for the first SCM smoke test: all its source inputs are
contained in this repository. Submit dependencies in the order documented in
README.md. New builds must use a new RPM Release when package contents change.

The SRPM preparation worker can fetch sources and install preparation tools.
Mesa's aarch64 binary build needs `--enable-net on` to download its pinned
Flatpak compiler SDK; its compiler sandbox is disconnected from the network.
Other binary builds can keep networking disabled. The Mesa SRPM builds
`gravity-flatpak-graphics` alongside the host drivers from the same source;
there is no separate graphics payload build or upload. See
`gravity-flatpak-graphics/README.md`.

## Release build order

1. Build kernel (kernel-16k and its module packages), mesa, mesa-fex-guest,
   uboot-tools, liblzraven, gravity-installer, gravity-logos, gravity-release,
   gravity-appstream-metadata, gravity-remix-scripts, gravity-x86,
   gravity-audio and steam independently.
2. Build gravity-bootloader after gravity-logos; build gravity-x86-mesa after
   both Mesa builds and the reviewed RPM pin described below.
3. Build gravity-scripts after gravity-bootloader, uboot-images-armv8,
   liblzraven and python3-gravity_firmware are available for installation tests.
4. Build gravity-repos after project/key configuration, and
   gravity-platform-metapackage last; validate the complete upgrade and image
   dependency transactions before publishing the set.

## x86 Mesa (mesa-fex-guest and gravity-x86-mesa)

The project needs a second chroot for one package. In Settings / Project
Details, under Chroots, also tick `fedora-44-x86_64` and save. Leave the
other settings as they are. `fedora-44-i386` is not needed: the i686 Mesa is
built in the x86_64 chroot.

| Package | Spec File | Chroot |
| --- | --- | --- |
| mesa-fex-guest | `mesa-fex-guest/mesa-fex-guest.spec` | `fedora-44-x86_64` only |
| gravity-x86-mesa | `gravity-x86-mesa/gravity-x86-mesa.spec` | `fedora-44-aarch64` only |

Select only `fedora-44-aarch64` for every other package. (A build of
mesa-fex-guest in `fedora-44-aarch64` is skipped: its spec is
`ExclusiveArch: x86_64`.)

For each Mesa update:

1. Build `mesa` (aarch64) and `mesa-fex-guest` (x86_64) from the packaging
   commit that pins the new Mesa. They are independent.
2. Once mesa-fex-guest has succeeded, run `make pin` in a Fedora checkout of
   that commit and commit the changes to `sources.json` and
   `downloads.lock.json`.
3. Build `gravity-x86-mesa` (aarch64) from that commit.
4. Publish the three builds together: `gravity-x86-mesa` and
   `fex-guestos-mesa` require the matching `mesa-dri-drivers`.

`make pin` reads the build list through COPR's public API (no login) and
downloads the RPM from the build's result directory, or from the chroot's
devel repository while the project's repositories are not yet regenerated.
Keep the pinned build until gravity-x86-mesa has been built from it: COPR's
automatic pruning only removes builds that a newer successful build of the
same package has replaced.

## Repeat builds and automation

Save each package's SCM configuration in COPR so subsequent builds can be
triggered without entering the source details again. For release builds, update
the committish to the reviewed packaging SHA; moving `main` does not update a
configuration pinned to an older SHA.

For push-triggered development builds, configure a branch such as `main`, enable
the package's automatic rebuild setting, and obtain the GitHub webhook from
COPR Settings / Integrations. Add it to the packaging repository's GitHub
webhook settings. Keep the integration URL private. Only enable the intended
events; don't route untrusted pull-request builds into the release repository.

All packages share one repository, so push-triggered builds can rebuild more
than the changed package and do not provide dependency ordering. Start with
explicit Git-backed submissions; add selective triggers and dependency-aware
orchestration as a separate step. Changes to a driver repository alone do not
change the release: update its pin in `sources.json` first.

Manual repository publication remains enabled on this project: a successful
build is not automatically a published update for users. Publish metadata only
after the intended batch is validated. Build workers can still consume newly
built project dependencies.

References: [SCM builds](https://docs.copr.fedorainfracloud.org/user_documentation.html#scm),
[saved packages](https://docs.copr.fedorainfracloud.org/user_documentation.html#working-with-packages),
[webhooks](https://docs.copr.fedorainfracloud.org/user_documentation.html#webhooks).
