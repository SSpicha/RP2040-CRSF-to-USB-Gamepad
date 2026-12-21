# Third-party notices

The original code in this repository is licensed under the [MIT License](LICENSE).
Third-party components keep their own licenses; the main ones used to build the
firmware and the bundled companion app are listed below.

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

## Companion web app (`companion-web/`, `release/companion-app.html`)

The bundled single-file `release/companion-app.html` includes code from:

| Component | License | Role |
| --- | --- | --- |
| [React / ReactDOM](https://github.com/facebook/react) 18.3.1 | MIT | UI runtime (bundled) |
| [Vite](https://github.com/vitejs/vite) 5.4.21 | MIT | Build tooling (helper code may be bundled) |
| [vite-plugin-singlefile](https://github.com/richardtallent/vite-plugin-singlefile) 2.3.3 | MIT | Build plugin (inlines assets) |
| [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react) 4.7.0 | MIT | Build plugin |
| [TypeScript](https://github.com/microsoft/TypeScript) 5.9.3 | Apache-2.0 | Build tooling |
| [@types/react](https://github.com/DefinitelyTyped/DefinitelyTyped) 18.3.28, [@types/react-dom](https://github.com/DefinitelyTyped/DefinitelyTyped) 18.3.7 | MIT | Development type definitions |

Exact versions, transitive dependencies and their license metadata are pinned
in `companion-web/package-lock.json`. License texts are available in the
respective upstream packages.

## Build tools (not redistributed as source)

PlatformIO Core, the `toolchain-gccarmnoneeabi` / `toolchain-rp2040-earlephilhower`
toolchains and the Arduino-Pico framework packages are used as build tools;
the generated UF2 contains compiled output of the components listed above.

## Separate projects

The recommended single-file companion app from
[RP2040-CRSF-Gamepad-RS](https://github.com/SSpicha/RP2040-CRSF-Gamepad-RS) is a
separate repository/release and is not part of this repository's source tree
or release assets.
