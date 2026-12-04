# gravity-audio

Self-contained headphone ALSA UCM profiles, AOP 3-channel microphone ALSA UCM
profiles, and WirePlumber microphone beamforming filter chains (`mic-air.json`,
`mic-mbp.json`) for Apple M4-family Macs (`J713`, `J715`, `J604`, `J614`,
`J616`).

- **Internal speakers** are owned exclusively by `beatdropd` (with per-model
  DSP and thermal/excursion protection); this package has no dependency on
  `asahi-audio` or `speakersafetyd`.
- **Headphones:** MCA-attached CS42L84 jacks (`J713`, `J715`, `J604`) use the
  shipped `macaudio` UCM profiles; AOP-attached headphone boards (`J614`,
  `J616`, `J700`) use the kernel `aop_headphone` path directly.
- **Built-in microphones:** `J713`/`J715` (`mic-air.json`) and
  `J604`/`J614`/`J616` (`mic-mbp.json`) use the bundled `lv2-triforce`
  3-channel beamforming filter chain via `/usr/share/wireplumber/wireplumber.conf.d/99-gravity-audio.conf`.

Provides and obsoletes `gravity-audio-j713` for seamless upgrades.
