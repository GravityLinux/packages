#!/bin/sh
# SPDX-License-Identifier: MIT
# Enable Adaptive Sync (VRR) once by default on VRR-capable internal eDP panels
# through KWin's official kscreen-doctor interface. The per-user stamp ensures
# this runs only once so users remain free to switch to fixed 120 Hz, 60 Hz,
# Automatic, or Never in Display Settings.
set -eu

cfg_dir=${XDG_CONFIG_HOME:-"$HOME/.config"}
stamp="$cfg_dir/.gravity-default-vrr-v1"
[ -e "$stamp" ] && exit 0

command -v kscreen-doctor >/dev/null 2>&1 || exit 0

# Wait briefly for KWin's Wayland output backend to come up.
outputs=""
for _ in 1 2 3 4 5 6 7 8 9 10; do
	raw=$(kscreen-doctor -o 2>/dev/null || true)
	if [ -n "$raw" ]; then
		outputs=$(printf '%s\n' "$raw" | sed 's/\x1b\[[0-9;]*m//g' | awk '
			/^Output:/ { out = $3; is_edp = (out ~ /^eDP-/) }
			is_edp && /^[[:space:]]*Vrr:/ { print out; is_edp = 0 }
		')
		break
	fi
	sleep 0.5
done

[ -n "$outputs" ] || exit 0

for out in $outputs; do
	kscreen-doctor "output.${out}.vrrpolicy.always" >/dev/null 2>&1
done

mkdir -p "$cfg_dir"
touch "$stamp"
