#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
#
# Best-effort snapshot of Graviton Stage 2 log (via phram MTD) and kernel dmesg
# to the EFI System Partition so boot failures (including black-screen display
# crashes) remain inspectable from macOS. Strictly bounded in size and skipped
# if ESP free space is below 32 MiB.
set -eu

esp="${GRAVITY_ESP_DIR:-/boot/efi}"
[ -d "$esp/EFI" ] || exit 0

avail_kb="$(df -Pk "$esp" 2>/dev/null | awk 'NR==2 {print $4}')"
case "$avail_kb" in
    ''|*[!0-9]*) exit 0 ;;
esac
[ "$avail_kb" -ge 32768 ] || exit 0

logdir="$esp/EFI/gravity/logs"
mkdir -p "$logdir"

marker="/run/gravity-boot-log-rotated"
if [ ! -e "$marker" ]; then
    if [ -s "$logdir/dmesg.log" ]; then
        cp -f "$logdir/dmesg.log" "$logdir/dmesg.prev.log.tmp"
        mv -f "$logdir/dmesg.prev.log.tmp" "$logdir/dmesg.prev.log"
    fi
    modprobe phram 2>/dev/null || true
    for namef in /sys/class/mtd/mtd*/name; do
        [ -r "$namef" ] || continue
        if [ "$(cat "$namef" 2>/dev/null)" = "graviton_stage2.log" ]; then
            dev="/dev/$(basename "$(dirname "$namef")")"
            if [ -r "$dev" ]; then
                tr -d '\000' < "$dev" | tail -c 131072 > "$logdir/stage2.log.tmp" 2>/dev/null || true
                if [ -s "$logdir/stage2.log.tmp" ]; then
                    mv -f "$logdir/stage2.log.tmp" "$logdir/stage2.log"
                else
                    rm -f "$logdir/stage2.log.tmp"
                fi
            fi
            break
        fi
    done
    : > "$marker"
fi

dmesg | tail -c 524288 > "$logdir/dmesg.log.tmp"
mv -f "$logdir/dmesg.log.tmp" "$logdir/dmesg.log"
sync
