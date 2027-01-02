#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
#
# Restore the original GRUB configuration and remove recovery boot artifacts
# staged on the EFI System Partition by the macOS Gravity installer once the
# machine has booted normally into Linux or installed a new kernel.
set -eu

esp="${GRAVITY_ESP_DIR:-/boot/efi}"
recovery_dir="$esp/EFI/gravity"

found=0
for rel_dir in EFI/fedora EFI/BOOT; do
    orig="$esp/$rel_dir/grub.cfg.orig"
    cfg="$esp/$rel_dir/grub.cfg"
    if [ -s "$orig" ]; then
        cp -f "$orig" "$cfg.tmp"
        mv -f "$cfg.tmp" "$cfg"
        rm -f "$orig"
        found=1
    fi
done

if [ -d "$recovery_dir" ]; then
    rm -f "$recovery_dir/vmlinuz-recovery" "$recovery_dir/initramfs-recovery.img" "$recovery_dir/grubenv"
    rmdir "$recovery_dir" 2>/dev/null || true
    found=1
fi

if [ "$found" -eq 1 ]; then
    sync
fi
