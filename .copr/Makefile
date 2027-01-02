# COPR SCM:
# - Self-contained packages can use COPR's built-in "rpkg" method directly
#   (Subdirectory = PACKAGE, Spec File = PACKAGE.spec) with no Makefile needed.
# - Packages listed in sources.json (kernel, mesa, mesa-fex-guest, gravity-x86-mesa)
#   use make_srpm with Spec File = PACKAGE/PACKAGE.spec.
# - If make_srpm is still configured in COPR for a self-contained package, fall
#   back to standard spectool + rpmbuild -bs so builds keep working seamlessly.
ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
PACKAGE ?= $(basename $(notdir $(spec)))
.PHONY: srpm
srpm:
	test -n "$(PACKAGE)"
	@if grep -q '"$(PACKAGE)":' "$(ROOT)/sources.json"; then \
		dnf -y install python3 git rpm-build redhat-rpm-config systemd-rpm-macros python3-rpm-macros pyproject-rpm-macros cargo-rpm-macros rust-srpm-macros cpio gzip xz && \
		python3 "$(ROOT)/tools/package.py" srpm "$(PACKAGE)" --outdir "$(outdir)"; \
	else \
		dnf -y install rpm-build rpmdevtools redhat-rpm-config systemd-rpm-macros python3-rpm-macros pyproject-rpm-macros cargo-rpm-macros rust-srpm-macros && \
		spectool -g -C "$(ROOT)/$(PACKAGE)" "$(ROOT)/$(PACKAGE)/$(PACKAGE).spec" && \
		rpmbuild -bs --define "_sourcedir $(ROOT)/$(PACKAGE)" --define "_srcrpmdir $(outdir)" "$(ROOT)/$(PACKAGE)/$(PACKAGE).spec"; \
	fi
