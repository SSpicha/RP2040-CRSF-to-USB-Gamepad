# Third-party notices

The original code in this repository is licensed under the [MIT License](LICENSE).
Third-party components keep their own licenses; the main ones used to build the
firmware are listed below. The shared companion app is in its own repository
([RP2040-CRSF-Companion](https://github.com/SSpicha/RP2040-CRSF-Companion))
with its own notices.

## Firmware (`release/firmware.uf2`)

| Component | License | Used for | Source |
| --- | --- | --- | --- |
| [Adafruit TinyUSB Library](https://github.com/adafruit/Adafruit_TinyUSB_Arduino) (3.8.3 in v4.2.0) | MIT | USB device stack: HID gamepad + CDC-ACM serial | `adafruit/Adafruit TinyUSB Library @ ^3.3.3` in `platformio.ini` |
| [Adafruit NeoPixel](https://github.com/adafruit/Adafruit_NeoPixel) (1.16.0 in v4.2.0) | LGPL-3.0 | WS2812 status LED driver on GP16 | `adafruit/Adafruit NeoPixel @ ^1.12.3` in `platformio.ini` |
| [Arduino-Pico core](https://github.com/earlephilhower/arduino-pico) (`framework-arduinopico`) | LGPL-2.1 | Arduino API, RP2040 runtime and TinyUSB RP2040 port used as the PlatformIO framework | <https://github.com/earlephilhower/arduino-pico> |

The LGPL libraries (Adafruit NeoPixel, Arduino-Pico core) are linked into the
firmware binary without modification; their source code is available from the
links above. The firmware can be rebuilt from this repository with PlatformIO
(`pio run -e yd_rp2040`), which fetches the libraries automatically.

## Companion app (separate repository)

The shared Web Serial companion app lives in
[RP2040-CRSF-Companion](https://github.com/SSpicha/RP2040-CRSF-Companion) and is
released separately under the MIT license; its `THIRD_PARTY_NOTICES.md` lists
the React, Vite and TypeScript components. The v4.2.0 release asset
`companion-app.html` bundled an earlier build of the upstream companion UI;
newer releases of this firmware do not include a companion asset.

## Build tools (not redistributed as source)

PlatformIO Core, the `toolchain-gccarmnoneeabi` / `toolchain-rp2040-earlephilhower`
toolchains and the Arduino-Pico framework packages are used as build tools;
the generated UF2 contains compiled output of the components listed above.
