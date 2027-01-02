# Sleep policy

Gravity machines use systemd's and the desktop's default sleep policy
(suspend-to-idle / `s2idle`) across all boards. Real macOS-style deep sleep is
not attempted; the kernel offers `s2idle` only.

Nothing in Gravity masks `suspend.target` or overrides logind/PowerDevil lid
and sleep defaults.

## Desktop USB wakeup

On desktop Macs whose device tree marks `dwc3-apple` controllers as
`wakeup-source`, `92-gravity-usb-wakeup.rules` enables `power/wakeup` on
wakeup-capable USB hubs (root hubs, internal front-port hubs, and external
hubs) and USB HID devices (mice, keyboards, wireless receivers) so peripherals
can wake the machine from `s2idle`. Laptops omit `wakeup-source` on `dwc3` and
are unaffected.

## Overrides

- Block sleep on a machine: `systemctl mask suspend.target`.

## History

Releases 101 to 105 blocked sleep on every machine with vendor files under
/usr/lib. Releases 106 to 111 replaced that with `gravity-sleep-generator`,
which allowed sleep only on `apple,j713` with a `cpuidle` `s2idle` hook and
masked the sleep targets everywhere else. Release 112 removes
`gravity-sleep-generator` so all boards follow systemd defaults as s2idle
support rolls out across platforms. Release 114 removes the temporary
`90-gravity-usb4-sleep-inhibit.rules` / `gravity-usb4-sleep-inhibit@.service`
workaround now that `drivers/thunderbolt/apple.c` keeps USB4 links up across
`s2idle`.
