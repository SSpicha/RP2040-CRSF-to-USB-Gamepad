# Changelog

## [Unreleased]

### Added
- MIT license (`LICENSE`), third-party notices (`THIRD_PARTY_NOTICES.md`) and a
  license badge/README section; `companion-web/package.json` now declares `"license": "MIT"`.

### Changed
- Shared Web Serial companion extracted to
  [SSpicha/RP2040-CRSF-Companion](https://github.com/SSpicha/RP2040-CRSF-Companion)
  (v0.3.0, MIT): removed the old beta `companion-web/`, `start-companion.bat`
  and `release/companion-app.html` from `main`, dropped the `companion-web` CI
  job, refreshed README screenshots/links and `release/SHA256SUMS.txt` (firmware
  only). The companion now has its own Pages site, CI and releases; the v4.2.0
  release asset `companion-app.html` remains available as history.

## [4.2.0] — 2026-12-21 — Companion + receiver hang fix, Rust-release companion compatibility

First stable release of the 4.1/4.2 line; supersedes the `4.1.0-beta` prerelease and the
unreleased `4.1.1-beta`–`4.1.4-beta` changes listed below.

### Fixed
- **Firmware hang when the companion streams telemetry while the receiver is active.**
  Reproduced with 330 Hz CRSF + `LinkStatistics` and `app sub telemetry 100`: the firmware
  stopped responding (USB dead, even `app ping` blocked) within ~0.2 s. Stage markers in
  watchdog scratch registers pinned the first hang inside `usb_hid.sendReport()`, and a
  harsher variant (telemetry every 50 ms + `app ping` every 250 ms while the host drained
  the CDC slowly) hung it again in the CDC path, with HID reports degrading from ~1000/s
  to ~48/s and freezing their values before the device went silent.
  Root cause: the Adafruit TinyUSB RP2040 port runs `tud_task()` in a software IRQ
  (`usb_task_irq`) concurrently with main-loop TinyUSB API calls, and its DCD endpoint
  locking (`hw_endpoint_lock_update`) is a no-op (still a TODO in TinyUSB 3.8.3 and
  upstream master). A USB IRQ preempting `usb_hid.ready()/sendReport()`, a CDC TX/RX FIFO
  operation or the core's `yield()->TinyUSB_Device_FlushCDC()` could corrupt endpoint/FIFO
  state and hang the firmware. The old blocking `Serial.printf` telemetry push made it
  worse: when the host fell behind, it sat in `Adafruit_USBD_CDC::write()` calling
  `yield()` and stalled the whole gamepad loop.
  Fix (all in `src/main.cpp`):
  - HID report sending runs with interrupts disabled.
  - `Serial` is replaced by a non-blocking wrapper: prints go into a 4 KB software ring
    buffer drained in ≤64-byte chunks from `loop()` (never blocks), and every main-context
    CDC call (`tud_cdc_n_available/read_char/peek`, `tud_cdc_n_write/write_flush`) runs
    with interrupts disabled.
  - `yield()` is overridden with a guarded version so the core's per-iteration
    `TinyUSB_Device_FlushCDC()` cannot race the USB task IRQ.
  Verified on hardware: (1) 4-minute companion-like run with 330 Hz CRSF + LinkStatistics,
  telemetry every 100 ms and `app ping` / `app get status` every 5 s — 2416 statuses,
  `loop0_hz` ≈ 2645, `loop1_hz` ≈ 13 090, `process_avg_us` ≈ 14, free heap stable
  (236 824 B), no stalls; (2) stress run with 20 s slow-reader backpressure phases
  (telemetry 50 ms + commands every 200 ms while reading nothing), a normal 40 s
  companion-like loop (811 statuses, 39 554 HID reports at ~1000/s) and another 20 s
  backpressure phase — CLI answers after backlog, statuses arrive at the requested
  cadence, HID reports keep flowing and follow channel changes.

### Changed
- **CLI line buffer 256 → 1024 bytes** and **order-independent `app set map <json>` parsing**:
  the new companion from the Rust fork release emits a ~550-byte compact payload with keys
  interleaved per axis (`a0,min0,max0,inv0,...,b0,t0,...`). The old 256-byte cap truncated it
  and the sequential key parser only applied channels (thresholds/calibration/invert fell back
  to defaults). Both are fixed; `tests/test_map_json.py` covers the companion key order and
  runs in CI.
- **`version` command** now reports `RP2040-CRSF-Bridge 4.2.0` (was `4.0.0`).
- **`release/firmware.uf2`** refreshed (280 KiB) and `release/companion-app.html` rebuilt;
  checksums are listed in `release/SHA256SUMS.txt` and attached to the GitHub release.
- **CI** runs on pushes/PRs for the active line; `tests/test_map_json.py` added to CI.

## [4.1.4-beta] — Axis Calibration & Live Gamepad Preview

### Added
- **Live Gamepad SVG Preview:** Integrated the unused `GamepadSvg` visualizer into the Web Companion interface, showing real-time stick movements, trigger values, and button presses.
- **Per-Axis Calibration:** Added custom minimum/maximum limits and inversion settings per axis.
- **Calibration UI Controls:** Implemented **M (Min)** and **X (Max)** buttons to capture values from live channels, along with manual overrides and inversion toggles in the mapping editor.

### Changed
- **Config Version Upgrade:** Incremented `CONFIG_VERSION` to `3` to accommodate calibration settings in the EEPROM struct layout.
- **UART Transport Refactoring:** Renamed the transport header `CRSF_PIO.h` to `CRSF_UART.h` to accurately reflect the hardware UART implementation.

### Fixed
- **Cleaned README:** Removed duplicated and corrupted markdown content at the end of the `README.md` file.

## [4.1.3-beta] — Mapping Fixes & Processing Unity

### Fixed
- **Axis Mapping Mismatch:** Fixed data structure mismatch between firmware (array of numbers) and Web Companion (array of objects), preventing correct mapping application.
- **Unified Processing:** Refactored `RC_Processor` to use a single `processAxis` method for all 6 axes (replacing the redundant `processThrottle`), ensuring consistent smoothing, deadband, and scaling.
- **HID Axis Order:** Standardized HID report axis order (X, Y, Z, RX, RY, RZ) for better compatibility with simulators and games.
- **EEPROM Config Persistence:** Fixed a compilation error and added debug logging to `loadConfig` to trace configuration loading and verify EEPROM persistence.

### Changed
- Standardized default axis mapping to AETR sequence (Roll, Pitch, Throttle, Yaw, AUX1, AUX2) for out-of-the-box compatibility.
- Updated Web Companion to match the new standard AETR-to-Gamepad axis sequence.

## [4.1.2-beta] — Stability & Optimization Update

### Fixed
- **Per-Axis Smoothing:** Fixed a bug where smoothing was only applied to the first axis due to incorrect delta-time calculation across sequential calls.
- **CRSF Transport Reliability:** Switched from PIO to Hardware UART (Serial1). This resolves ongoing link stability issues and provides a more robust data path for CRSF frames by leveraging RP2040's dedicated hardware controllers.
- **Mutex Stability:** Increased data mutex timeout from 2ms to 10ms to prevent transient link-loss reports during high CPU load.
- **CLI Safety:** Added length guarding to the CLI input buffer to prevent potential memory exhaustion from unbounded growth.
- **Safety Guards:** Added a minimum threshold for smoothing cutoff frequency to prevent division-by-zero errors.

### Changed
- **Web Companion Optimization:** Optimized mapping updates to use bulk JSON commands instead of multiple individual serial commands. This significantly reduces Flash memory wear (EEPROM) and improves UI responsiveness.

## [4.1.1-beta] — Portable Companion App

### Added
- Single-file build for the companion web app using `vite-plugin-singlefile`.
  - The entire app is now bundled into a single `companion-app.html` file.
  - Supports direct execution from the filesystem (`file://` protocol).
  - No local server required for basic usage (Web Serial still requires a compatible browser).

### Changed
- Updated Vite configuration to use relative base paths for better portability.
- Refreshed `release/companion-app.html` with the latest portable build.

## [4.1.0-beta] — Companion App Beta

### Added
- New companion web app (React + TypeScript + Vite) for configuration without reflashing.
  - Real-time gamepad visualization.
  - Axis/button mapping editor.
  - Calibration for trigger axes (min/max capture).
  - Configurable telemetry subscription (`app sub telemetry <ms>`).
- JSON command protocol between companion app and firmware (`app get/set/ping/sub/unsub`).
- EEPROM-backed configuration persistence with magic number + versioning.
- New modular firmware architecture:
  - PIO-based CRSF transport.
  - Dedicated CRSF frame parser.
  - RC processing pipeline with smoothing and deadband.
  - Enhanced dual-core usage (Core 1 = CRSF RX/parser, Core 0 = USB HID + CLI).
- Serial passthrough mode for ELRS/Betaflight configurator workflows.
- Expanded telemetry reporting: RSSI, LQ, SNR, uptime, heap, loop Hz, processing latency.
- Auto-recovery watchdog for passthrough mode.

### Changed
- Monitor baud behavior aligned to companion-web (`115200`).
- CLI restructured around typed JSON responses consumed by the companion app.
- Documentation translated to English and extended for companion-app usage.

### Fixed
- Improved telemetry stability and reduced noisy updates.
- More reliable RC path handling with per-axis smoothing and deadband.
- Restored calibration and telemetry optimization behavior.
