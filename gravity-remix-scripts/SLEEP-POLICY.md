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

## USB4 links (temporary)

The kernel's Apple USB4 driver refuses system sleep while a USB4 or
Thunderbolt link is up. Each refused attempt still freezes and thaws
userspace and drops Wi-Fi, and the desktop retries while the lid stays
closed. Until the driver suspends with a link up,
`90-gravity-usb4-sleep-inhibit.rules` starts
`gravity-usb4-sleep-inhibit@.service` for each USB4 domain, which holds a
logind `sleep:handle-lid-switch` block while the link exists. With a USB4
device attached and the lid closed, the machine stays awake with the panel off;
after unplugging, close the lid again to sleep.

## Overrides

- Block sleep on a machine: `systemctl mask suspend.target`.

## History

Releases 101 to 105 blocked sleep on every machine with vendor files under
/usr/lib. Releases 106 to 111 replaced that with `gravity-sleep-generator`,
which allowed sleep only on `apple,j713` with a `cpuidle` `s2idle` hook and
masked the sleep targets everywhere else. Release 112 removes
`gravity-sleep-generator` so all boards follow systemd defaults as s2idle
support rolls out across platforms.
