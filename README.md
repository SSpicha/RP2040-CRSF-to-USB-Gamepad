<div align="center">

# RP2040 CRSF to USB Gamepad

**ExpressLRS / Crossfire (CRSF) receiver to USB HID gamepad on a Raspberry Pi Pico (RP2040).**

[![Latest release](https://img.shields.io/github/v/release/SSpicha/RP2040-CRSF-to-USB-Gamepad?label=release)](https://github.com/SSpicha/RP2040-CRSF-to-USB-Gamepad/releases/latest)
[![CI](https://github.com/SSpicha/RP2040-CRSF-to-USB-Gamepad/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/SSpicha/RP2040-CRSF-to-USB-Gamepad/actions/workflows/ci.yml)
![MCU](https://img.shields.io/badge/MCU-RP2040-6ea8ff)
![Input](https://img.shields.io/badge/input-CRSF%20%2F%20ELRS-42c983)
![USB](https://img.shields.io/badge/USB-HID%20gamepad%20%2B%20CDC-6ea8ff)
![Companion](https://img.shields.io/badge/companion-Web%20Serial-ff9f1c)
[![License: MIT](https://img.shields.io/badge/license-MIT-42c983.svg)](LICENSE)

[Features](#features) · [Quick start](#quick-start) · [Wiring](#wiring) · [Companion apps](#companion-apps) · [CLI reference](#cli-reference) · [Development](#development--testing) · [Changelog](CHANGELOG.md)

</div>

---

Turn channel data from an **ExpressLRS / Crossfire (CRSF)** receiver into a standard **USB HID gamepad** (6 axes, 32 buttons) using a **Raspberry Pi Pico (RP2040)** — for flight simulators, games, and anything that expects a joystick. Axis/button mapping, per-axis calibration and live telemetry are configured from a **Web Serial companion app**, no reflashing required.

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/images/companion-web.png" alt="Bundled companion-web in demo mode: live gamepad preview and channels">
<p align="center"><b>Bundled <code>companion-web</code> (beta UI)</b> — demo mode, live gamepad preview, mapping, calibration, telemetry</p>
</td>
<td width="50%" valign="top">
<img src="docs/images/rust-companion.png" alt="Recommended single-file companion from the Rust fork release">
<p align="center"><b>Recommended companion</b> — single-file build from the <a href="https://github.com/SSpicha/RP2040-CRSF-Gamepad-RS/releases/latest">Rust fork release</a></p>
</td>
</tr>
</table>

## Features

- **USB HID gamepad** — 6 axes (`X, Y, Z, RX, RY, RZ`, signed 16-bit) and 32 buttons; 1 ms HID polling interval (up to 1 kHz reports).
- **CRSF input on hardware UART** — 420 000 baud 8N1 on `GP1` (UART0 RX). Core 1 parses CRSF RC frames and `LinkStatistics` while Core 0 drives USB HID and the CLI.
- **Failsafe & link LED** — 500 ms packet timeout; optional WS2812 status LED on `GP16` (green/cyan = active, red blinking = failsafe, orange blinking = passthrough).
- **Mapping & calibration** — axes 0–5 and 16 buttons mapped to any of the 16 CRSF channels, per-button thresholds (900–1900), per-axis min/max and invert. Saved in EEPROM (`CONFIG_VERSION` 3) and restored on boot.
- **Optional PT1 smoothing & deadband** — `set smoothing on|off`, `set cutoff <Hz>`; defaults: smoothing off, cutoff 50 Hz, deadband 4.
- **Live telemetry** — JSON app protocol `1.0`: link quality, RSSI, LQ, SNR, packet rate, loop frequencies, processing latency, heap and transport stats.
- **Serial passthrough** — `serialpassthrough [baud]` bridges USB CDC to the receiver UART for ELRS/Betaflight configurators, with a 5 s idle auto-reboot recovery.
- **Web companion** — React + TypeScript single-file bundle (`release/companion-app.html`): mapping editor, calibration capture (`M`/`X`), live gamepad SVG preview, channel bars and demo mode.
- **USB-safe runtime (v4.2.0)** — main-context TinyUSB calls are serialized against the USB task IRQ and `Serial` output is buffered/non-blocking, so telemetry streaming with an active receiver (or a slow host) no longer hangs the firmware. See [`CHANGELOG.md`](CHANGELOG.md) and the [v4.2.0 release](https://github.com/SSpicha/RP2040-CRSF-to-USB-Gamepad/releases/tag/v4.2.0).

## Quick start

1. **Flash the firmware** — download `firmware.uf2` from [Releases](https://github.com/SSpicha/RP2040-CRSF-to-USB-Gamepad/releases/latest) (or use `release/firmware.uf2`):
   - hold **BOOTSEL** while plugging the Pico into USB;
   - copy `firmware.uf2` to the `RPI-RP2` drive;
   - the Pico reboots and enumerates as a **USB HID gamepad + CDC-ACM serial port**.
2. **Wire the receiver** — see [Wiring](#wiring) (`receiver TX → GP1`, `GND`, power).
3. **Open a companion app** — use the hosted [Rust companion](https://sspicha.github.io/RP2040-CRSF-Gamepad-RS/) (recommended), the bundled `release/companion-app.html`, or the Rust fork release asset `companion-app.html`. Click **Start demo** to explore the UI without hardware.
4. **Configure** — connect at `115200` baud (Web Serial), pick channels/calibration, click **Apply mapping**; settings are saved to EEPROM automatically. Verify in your simulator/game or the browser Gamepad API.

> [!NOTE]
> Artifact checksums are published in [`release/SHA256SUMS.txt`](release/SHA256SUMS.txt) and attached to the release.

## Wiring

![Wiring diagram: RP2040, CRSF receiver and optional WS2812 LED](docs/images/wiring.svg)

| Pico pin | Function | Connects to |
| --- | --- | --- |
| **GP1** (physical pin 2) | UART0 RX | Receiver **TX** (CRSF output) |
| **GP0** (physical pin 1) | UART0 TX | Receiver **RX** — optional, `serialpassthrough` only |
| **GND** (physical pin 3 or any GND) | Ground | Receiver **GND** |
| **VBUS / VSYS (5 V)** or **3V3** | Power | Receiver **VCC** (match your receiver's voltage) |
| **GP16** (physical pin 21) | WS2812 data out | Optional status LED (GRB, brightness 40) |

- CRSF uses **420 000 baud, 8N1** on UART0. Connect the receiver's **TX** pad to `GP1` (physical pin 2).
- Receivers with an inverted UART output need a hardware inverter or their uninverted pad; only one TX source may drive `GP1`.
- `GP16` LED: green = link active, cyan = link active with smoothing, red blinking = failsafe, orange blinking = passthrough.

<details>
<summary><b>Betaflight / ELRS configurator notes</b></summary>

Use the Pico as a USB↔UART bridge in passthrough mode (send `serialpassthrough 420000` over the CDC port, or use the firmware's passthrough entry) and wire the receiver's RX pad to `GP0`.

```diff
# Betaflight CLI — UART connected to the receiver
serial 20 64 115200 57600 0 115200
set serialrx_provider = CRSF
set serialrx_halfduplex = OFF
set serialrx_inverted = ON    # if using an inverted receiver output
save
```

Match the baud to your receiver: **420 000** for ELRS, **230 400** for Crossfire. Passthrough reboots the Pico after 5 s of inactivity to return to gamepad mode.
</details>

## Companion apps

| Companion | Status | Where |
| --- | --- | --- |
| **Rust fork companion** | **Recommended** — single-file build, supports this firmware's JSON protocol `1.0` and hides fork-only controls | Hosted: <https://sspicha.github.io/RP2040-CRSF-Gamepad-RS/> (`?demo=1` offline demo) · [Rust fork releases](https://github.com/SSpicha/RP2040-CRSF-Gamepad-RS/releases/latest) (`companion-app.html`) |
| **Bundled `companion-web`** | Beta UI — React + TypeScript + Vite, single-file build | Source in [`companion-web/`](companion-web) · [`release/companion-app.html`](release/companion-app.html) |

Both companions speak the same JSON CLI over Web Serial (`115200` baud, Chrome/Edge). The Rust companion is a separate project/repository; the firmware in this repo accepts its compact `app set map <json>` payload (keys in any order, e.g. `a0,min0,max0,inv0,...,b0,t0,...`).

## CLI reference

The CDC port opens at **115200 baud** and accepts newline-terminated commands; responses end with a `# ` prompt. The line buffer is 1024 bytes.

### JSON app protocol (`1.0`)

| Command | Response / effect |
| --- | --- |
| `app ping` | `{"type":"pong"}` |
| `app get proto` | `{"type":"proto","version":"1.0"}` |
| `app get status` / `app get telemetry` | Status JSON (link active, rates, RSSI/LQ/SNR, loop Hz, latency, heap, …) |
| `app get channels` | Status JSON plus `"channels":[16 values]` |
| `app get map` | `{"type":"map","axes":[{"ch","min","max","invert"}...],"buttons":[{"idx","ch","th"}...]}` |
| `app sub telemetry <50-2000>` | Subscribe to status pushes every *N* ms (clamped to 50–2000); replies `{"type":"ack","stream":"telemetry","interval_ms":N}` |
| `app unsub` | Stop telemetry; replies `{"type":"ack","stream":"off"}` |
| `app set axis <0-5> <0-15>` | Map axis 0–5 to channel 0–15; saves to EEPROM |
| `app set button <0-15> <0-15> <900-1900>` | Map button, channel and threshold; saves to EEPROM |
| `app set defaults` | Restore factory mapping; saves to EEPROM |
| `app set map <json>` | Apply full map (channels, thresholds, calibration, invert); saves to EEPROM |

Example full map payload (key order is not significant):

```json
{"a0":0,"min0":172,"max0":1811,"inv0":0,"a1":1,"min1":172,"max1":1811,"inv1":0,"a2":2,"min2":172,"max2":1811,"inv2":0,"a3":3,"min3":172,"max3":1811,"inv3":0,"a4":4,"min4":172,"max4":1811,"inv4":0,"a5":5,"min5":172,"max5":1811,"inv5":0,"b0":6,"t0":1500,"b1":7,"t1":1500,"b2":8,"t2":1500,"b3":9,"t3":1500,"b4":10,"t4":1500,"b5":11,"t5":1500,"b6":12,"t6":1500,"b7":13,"t7":1500,"b8":14,"t8":1500,"b9":15,"t9":1500,"b10":6,"t10":1500,"b11":7,"t11":1500,"b12":8,"t12":1500,"b13":9,"t13":1500,"b14":10,"t14":1500,"b15":11,"t15":1500}
```

### Legacy commands

| Command | Effect |
| --- | --- |
| `version` | `Betaflight / RP2040-CRSF-Bridge 4.2.0` |
| `status` | One-line link/rate/smoothing summary |
| `set smoothing on` / `set smoothing off` | Enable/disable PT1 axis smoothing |
| `set cutoff <Hz>` | Set smoothing cutoff (must be > 0; minimum enforced) |
| `serialpassthrough [baud]` | Enter USB CDC ↔ receiver UART bridge mode (default 420 000 baud) |
| `reboot` / `exit` | Reboot the Pico |
| `dfu` / `bootloader` | Reboot into USB mass-storage bootloader (`RPI-RP2`) |
| `get ...` | Betaflight-style helper (`serialrx_provider = CRSF` or `OK`) |

## How it works

```mermaid
flowchart LR
    RX["CRSF receiver<br/>ELRS / Crossfire"] -->|"420 kbaud UART<br/>GP1"| CORE1["Core 1<br/>CRSF parser + LinkStatistics"]
    CORE1 -->|"mutex-guarded snapshot"| CORE0["Core 0<br/>mapping · smoothing · failsafe"]
    CORE0 -->|"USB HID<br/>6 axes · 32 buttons"| GAME["PC gamepad / simulator"]
    CORE0 <-->|"USB CDC · JSON CLI 1.0"| APP["Companion app<br/>Web Serial"]
    APP -.->|"app set map · calibration"| CORE0
```

- **Core 1** continuously reads the CRSF UART, validates frames, and publishes channels and `LinkStatistics` under a mutex.
- **Core 0** takes bounded mutex snapshots (10 ms retry, then safe zeros), applies axis mapping, calibration, invert, deadband and PT1 smoothing, sends HID reports and serves the CLI/telemetry stream. If no RC frame arrives for 500 ms the link is marked inactive (LED blinks red) and HID report updates pause until the link returns.
- **USB** runs Adafruit TinyUSB with a HID gamepad interface and a CDC-ACM interface; v4.2.0 guards every main-context TinyUSB call against the USB task IRQ (see `src/main.cpp` for details).

## Development & testing

Requirements: [PlatformIO](https://platformio.org/) (CLI or VS Code extension), Node.js 20+ for the companion, Python 3.12 for host tests.

```bash
# Firmware (env yd_rp2040, Arduino-Pico core, Adafruit TinyUSB)
pio run -e yd_rp2040
# -> .pio/build/yd_rp2040/firmware.uf2

# Host tests (also run in CI)
python tests/test_snapshot_sync.py
python tests/test_bounded_mutex.py
python tests/test_parser_transport.py
python tests/test_map_json.py

# Companion web app (single-file bundle -> companion-web/dist/index.html)
cd companion-web
npm ci
npm run build
```

CI (`.github/workflows/ci.yml`) runs the host tests, the PlatformIO firmware build and the companion-web build on pushes and pull requests. Hardware verification for v4.2.0 used 330 Hz CRSF + `LinkStatistics` with 100 ms telemetry for 4 minutes and a slow-reader backpressure stress run (`CHANGELOG.md` has the measured numbers).

<details>
<summary><b>Repository layout</b></summary>

| Path | Purpose |
| --- | --- |
| `src/main.cpp` | Firmware: setup, Core 1 CRSF loop, HID report loop, CLI, telemetry, EEPROM config, USB-safe serial |
| `src/parser/CRSF_Parser.h` | CRSF frame parser and `LinkStatistics` decoding |
| `src/processing/RC_Processor.h` | Axis calibration, invert, deadband and PT1 smoothing |
| `src/transport/CRSF_UART.h` | Hardware UART0 transport |
| `companion-web/` | React + TypeScript + Vite Web Serial companion |
| `release/` | Prebuilt `firmware.uf2`, `companion-app.html`, `SHA256SUMS.txt` |
| `tests/` | Host-side Python checks (also used by CI) |
| `CHANGELOG.md`, `TODO.md` | Release history and project notes |
| `platformio.ini`, `start-companion.bat` | Build config and Windows companion launcher |

</details>

## Releases

- **v4.2.0** (latest, 2026-12-21) — USB hang fix for companion telemetry + active receiver, Rust-release companion compatibility, `version` reports `4.2.0`. See [`CHANGELOG.md`](CHANGELOG.md).
- `4.1.x-beta` changes (calibration, live preview, hardware UART, companion app) are included in v4.2.0.
- The old v4.0 `main` line is preserved in the [`archive/v4.0-main`](https://github.com/SSpicha/RP2040-CRSF-to-USB-Gamepad/tree/archive/v4.0-main) branch (and tag `v4.0`); `main` is the active line.

## License

This project is licensed under the [MIT License](LICENSE). Third-party components (Adafruit TinyUSB, Adafruit NeoPixel, Arduino-Pico core, companion-web dependencies) keep their own licenses — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

*Created for using RC transmitters in simulators and games.*
