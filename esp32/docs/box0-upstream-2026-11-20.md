# BOX0 shared upstream repairs, 2026-11-20

This rollup selects shared ESP32 repairs from upstream through `8d32b7f`.
It keeps the BOX0 realtime-only profile: no independent ASR/TTS providers,
recorded-note fallback, microphone backlog or legacy reply-audio buffers.

| Area | Upstream changes |
| --- | --- |
| Session recovery and connectivity history | `481743f`, `7978074` |
| Wi-Fi stop, fast rejoin and failed-join recovery | `ef45720`, `b127950`, `9e28d02` |
| Verified TLS session reuse, including after DNS/TCP failures | `935bdf0`, `a05373b` |
| Control messages split across BodyChunks; pairing deadline timers | `c1b309e` |
| Fresh pairing presses and token/decrypt hygiene | `e924c05`, `249248b` |
| Realtime buffers in PSRAM and early audio initialization | `90fc339`, `16fab95` |
| Omit unused S3 BLE scanner and octal-flash driver | `0310a2a` |
| JPEG decoder reset and block bounds | `db05f3b` |
| Plain-text rendering of Markdown captions | `878d89b` |
| Portable host-test cJSON and linker options | `2c93b55` |

The image-size and repeat-image wake fixes are adapted from the final image
changes in `6aba891`/`893fea8`. The rejected-token fallback removed upstream
is not introduced. Image dimensions can be obtained before UI initialization;
reusing an existing remote-image buffer wakes the BOX0 display and refreshes
its idle clock.

Integration retains the existing BOX0 pin map, eight-row DMA display buffers,
middle-button call/menu/screen gestures, left/down and right/up, retained-off
power sequence, codec/DSP tuning, SD MP3 ownership fencing and `voice.configure`.
The existing authenticated-VM credential snapshot remains available under
low internal-memory conditions. Local key files and stored pairing settings
are not migrated or erased.

New optional wake-word, software AEC, avatar/clip, theme, WebAssembly and proxy
features are outside this repair rollup. Linux changes and new board ports are
also outside its scope. The normal PSA X25519 backend is retained.

Validation uses ESP-IDF 6.0.3, isolated BOX0 and AIPI build profiles, and the
host suite, including realtime-only control, SD music, remote-volume,
control-stream fragmentation, Wi-Fi recovery, fresh-press pairing, TLS cache
lifetime and repeated-image wake tests. Hardware acceptance requires flashing
and physical testing separately; a successful build is not a hardware result.
