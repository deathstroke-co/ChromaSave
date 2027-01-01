## [1.2.4] - 2027-01-01

ChromaSave **v1.2.4** adds full kinematic compatibility with OrcaSlicer's **"No sparse layers"** prime tower mode via native `SAFE_Z` handoff, upgrades **Klipper `SmartPurge.cfg`** to a universal gantry + 3-axis architecture, and brings `SAFE_Z` and configurable CFS slot mapping parity to **Creality K2 / Hi / K1 CFS**.

### Added
- **OrcaSlicer "No Sparse Layers" Compatibility (`core_engine.py` + Klipper / CFS Macros):**
  - Added real-time `state_max_z` tracking during G-code preprocessing (updated strictly on positive extrusion `delta_e > 0.0` outside `Toolchange` blocks) so `Prime tower` remains safely selectable as a Safety Zone even when the tower sits physically lower than the printed model.
  - **Klipper & Creality K2 / Hi / K1 CFS (`SAFE_Z`):** Passes `SAFE_Z={cut_max_z + 1.0}` directly to `FILAMENT_CHANGE` and `SMARTPURGE_K2_CUT` when an Early-Cut lands inside a lower prime tower (`cut_max_z > cut_z + 0.05`). Macros lift to `SAFE_Z` for collision-free travel and descend to the exact tower `ret_z` *before* re-pressurizing, eliminating mid-air priming/oozing over the prime tower.
  - **Bambu Lab & Creality SPARKX i7:** Updated `safe_z` (`max(cut_z, cut_max_z) + 3.0`) and `origin_safe_z` (`max(safe_z, origin_z + 3.0, origin_max_z + 3.0)`) to prevent nozzle collisions when traveling from a lower prime tower to the cutter or chute.
- **Universal 3-Axis Klipper Support (`SmartPurge.cfg`):**
  - Supports both **gantry-mounted chutes** (X-only, default behavior) and **fixed 3-axis chutes/brushes** (bed or frame mounted, e.g., CoreXY / Voron) using `-999` as a sentinel value for optional `purge_y` and `purge_z`.
  - **Collision-Free 3-Step Return:** Replaced diagonal `RESTORE_GCODE_STATE MOVE=1` returns with explicit vertical-first sequencing (`Z` up clamped to `axis_maximum.z` → `XY` travel → `Z` down → `RESTORE_GCODE_STATE MOVE=0`), persisting `saved_x`, `saved_y`, and `saved_z` across `STAY_IN_CHUTE=1` handoffs.
  - **Decoupled Wiping Brush (`WIPING_CYCLE`):** Added `wipe_x`, `wipe_y`, `wipe_z` (`-999` inherits from `purge_*`), `wipe_axis` (`"X"` or `"Y"`), signed `wipe_dist`, and `wipe_count`, plus explicit return-to-chute moves after `FILAMENT_CUT` and between multi-chunk purge pulses.
  - **Configurable Motion & Loading:** Added `travel_speed`, `z_speed`, and `load_wiggle` (`1` = X oscillation during unload/load for gantry setups; `0` = static unload/load over chute for enclosed/CoreXY chutes).
- **Creality K2 / Hi & K1 CFS Parity (`SmartPurge_K2.cfg` & `SmartPurge_K1_CFS.cfg`):**
  - Added `SAFE_Z` parameter support and collision-free 3-step return to `SMARTPURGE_K2_CUT` in both configs.
  - Added configurable `variable_tnn_map` in `_SMARTPURGE_K1_CONFIG` and optional `params.TNN` override in `SMARTPURGE_K2_FLUSH`, matching `SmartPurge_K2.cfg`.

### Fixed
- **Post-Cut Re-Pressurization Buffer & In-Tower Cuts (`core_engine.py`):**
  - Added a `5.0 mm` post-cut extrusion buffer (`POST_CUT_BUFFER_MM`) during backtracking across all supported ecosystems (**Klipper, Bambu Lab, and Creality CFS / SPARKX i7**), ensuring every Early-Cut leaves sufficient continuous safe-zone extrusion ahead to re-pressurize the nozzle before traveling to the model or starting an `Outer wall`.
  - Extended the `Prime tower` protected-block exception (`; CP TOOLCHANGE WIPE` and `; CP EMPTY GRID START`) to **Klipper**, preventing `FILAMENT_CHANGE` from being pushed past `; CP TOOLCHANGE END` after tower priming had already finished.

### Compatibility
- **100% Backward Compatible:** `SAFE_Z` defaults to `0.0` across all Klipper and Creality CFS macros, default values in `SmartPurge.cfg` preserve gantry-mounted X-only behavior out of the box, and standard prints without *No sparse layers* produce identical G-code output.

---

## [1.2.3] - 2026-12-03

ChromaSave **v1.2.3** is a backward-compatible kinematic optimization patch that eliminates redundant double chute travels and unpurged over-pressurization over the part whenever **Early-Cut** is omitted on **Klipper** and **Creality CFS** (`K2 Series`, `Creality Hi`, `K1 CFS`) workflows.

### Fixed
- **Double Chute Travel & Unpurged Prime Over Part (`STAY_IN_CHUTE=1`):**
  - **`core_engine.py`:** Automatically appends `STAY_IN_CHUTE=1` to `FILAMENT_CHANGE` (Klipper) and `SMARTPURGE_K2_CUT` (Creality K2/Hi/K1 CFS) when Early-Cut is omitted (`not did_early_cut`) and chute purging follows immediately (`net_purge >= skip_purge`, or always on `K1_CFS`), preserving `RETRACT_BEFORE_CUT` when active.
  - **`SmartPurge.cfg` (Klipper):** Added `STAY_IN_CHUTE` handling in `FILAMENT_CHANGE` plus internal `in_chute` and `saved_aux_fan` handoff state in `PURGE_IN_TRASH`. Eliminates the redundant intermediate cooling/wipe cycle, empty return-to-part travel, and unpurged `G1 E2.5` prime over the print, while preserving and restoring `aux_fan` speed (including a failsafe return if purge is skipped).
  - **`SmartPurge_K2.cfg` (Creality K2 Series & Hi CFS):** Added `STAY_IN_CHUTE` handling in `SMARTPURGE_K2_CUT` plus internal `in_chute`, `saved_fan0`, and `saved_fan2` state in `SMARTPURGE_K2_CONFIG`. Prevents redundant chute-to-part travel and unpurged `G1 E2.0` priming over the part while preserving `fan0` and `fan2` across the handoff (with skip-purge failsafe).
  - **`SmartPurge_K1_CFS.cfg` (Creality K1 Series CFS-C):** Added `STAY_IN_CHUTE` handling (`RESTORE_GCODE_STATE ... MOVE=0`) in `SMARTPURGE_K2_CUT` and `in_chute` / `saved_z` persistence in `_SMARTPURGE_K1_STATE` (and reset in `SMARTPURGE_K1_RESET`) to skip empty return-to-part travel while restoring the exact print Z height after hopper purge.

### Compatibility
- **100% Backward Compatible:** `STAY_IN_CHUTE` defaults to `0` across all Klipper and Creality CFS macros, ensuring full compatibility between older G-code files and updated configs (and vice versa).

---

## [1.2.2] - 2026-12-01

ChromaSave **v1.2.2** is a maintenance and stabilization patch focused on **Bambu Lab (Beta)** reliability, **OrcaSlicer 2.5.x** parser compatibility, and expanded zero-dependency filament color naming, consolidating all fixes validated during the `v1.2.2rc1`–`v1.2.2rc2` cycle.

### Fixed
- **Bambu Lab A1 (`Chute Re-route`):**
  - Prevented skipped purge routines after Early-Cut by removing the redundant `M620` command before `M628 S0` and stripping the orphaned `M621` at the end of the original toolchange block.
  - Injected `M204 S9000` immediately after `M1007 S0` so chute `; WIPE` routines execute at native Bambu Lab wiper acceleration instead of remaining capped at the active layer acceleration (e.g., `M204 S500` on Layer 1).
- **Bambu Lab (`Return Travel` over-pressurization & blobs):** Replaced the net `+1.6 mm` prime extrusion over the part with a balanced travel-retraction cycle (`G1 E-0.8 F1800` → quick wiper sweep at `wiper_x` → `G1 E0.8 F1800`, net `0.0 mm`) to eliminate blobs caused by double pressurization after AMS filament loading.
- **OrcaSlicer 2.5.x wipe protection:** Added `("; WIPE_START", "; WIPE_END")` (with leading space) to `PROTECTED_BLOCKS` so Early-Cut insertions cannot land inside a wipe sequence.
- **Tower purge accounting (`BUCKET_ONLY` / no tower):** Forced `tower_e_mm = 0.0` when `enable_prime_tower = 0` to prevent phantom tower deductions from the calculated flush length.

### Changed
- **Bambu Lab (`Early-Cut` thermal control):** Overrode flush-temperature spikes in `M620.1` / `M620.10` during Early-Cut with `max(outgoing_temp, incoming_temp)` (falling back safely to slicer values if nozzle temperature metadata is missing), reducing oozing during *Return Travel* while preserving native flush temperatures (`M109`) inside `; FLUSH_START`.
- **Expanded color naming (`colors.py`):** Moved `hex_to_color_name` into a dedicated zero-dependency module (`src/chromasave/colors.py`) backed by the full static CSS3/X11 color palette (139 unique readable colors, supporting `#RRGGBB` and `#RGB` shorthand) for more accurate filament color names in `GLOBAL REPORT` and G-code purge observations without external dependencies.

---
## [1.2.1] - 2026-11-28

ChromaSave **v1.2.1** adds **Creality Hi (`CREALITY_HI`)** and **Creality K1 Series CFS (`K1_CFS` — K1 Max / K1 / K1 SE CFS-C)** support (**Beta**) with full `HYBRID` and `BUCKET_ONLY` compatibility and Dynamic Pre-Cut Retraction.

### Platform Support & Maturity
| Platform / Feature | Status |
| :--- | :--- |
| **Klipper** (Early-Cut + Dynamic Pre-Cut Retraction + `SmartPurge.cfg`) | **Stable** (Physically verified) |
| **OrcaSlicer Native HTML Config UI & Passive `DualLogger`** | **Stable** |
| **Creality K2 Series & Hi** — K2 Plus / K2 / K2 Pro / Hi (CFS) (`SmartPurge_K2.cfg` + Dynamic Pre-Cut Retraction) | **Beta** (G-code verified; community physical testing) |
| **Creality K1 Series** — K1 Max / K1 / K1 SE (CFS-C) (`SmartPurge_K1_CFS.cfg` + Dynamic Pre-Cut Retraction) | **Beta** (G-code verified; community physical testing) |
| **Creality SPARKX i7** (Early-Cut + Native `M8200 R` Pre-Cut Retraction + Multi-Chunk Purge) | **Beta** (G-code verified; community physical testing) |
| **Bambu Lab** (Early-Cut + Multi-Chunk Purge) | **Beta** (Community testing) |
| **Bambu Lab** (Dynamic Pre-Cut Retraction) | **Experimental** |

### Added
* **Creality Hi Support (`CREALITY_HI`):**
  * Automatic printer profile detection (`printer_model = Creality Hi`) with `260 mm` bed bounds, `G0/G1 X260 Y180` pre-toolchange park filtering in no-tower (`BUCKET_ONLY`) mode, and anchored `G92` parsing to preserve `M5001 G92 E0` timelapse blocks.
  * Shares `SmartPurge_K2.cfg` orchestration (`SMARTPURGE_K2_CUT` & `SMARTPURGE_K2_FLUSH`) with Dynamic Pre-Cut Retraction (`ENABLED (SmartPurge_K2, Max 18.0 mm)`). Requires keeping `retract_len_before_cut: 0` in stock `box.cfg`.
* **Creality K1 Series CFS Support (`K1_CFS`):**
  * Automatic printer profile detection for Creality K1 CFS G-code (`K1_CFS`), cleanly differentiated from `K2_CFS` and `CREALITY_HI`.
  * **Klipper Macro Integration (`SmartPurge_K1_CFS.cfg`):**
    * Injects `SMARTPURGE_K2_CUT NEXT_EXTRUDER=<n>` (with conditional `RETRACT_BEFORE_CUT=<mm>`) inside active safety zones.
    * Cleanly suppresses native K1 CFS toolchange blocks (`G2`, `G1 X0 Y245 F30000`, `G1 Z... F600`, `T<n>`) in favor of `SMARTPURGE_K2_FLUSH QUANTITY=<mm> TEMP=<degC> SKIP_THRESHOLD=2.0`, preserving `M104`, `;filament start gcode`, prime tower blocks, and trailing `; CP TOOLCHANGE START` / `END_PRINT` sequences.
  * **Dynamic Pre-Cut Retraction (`--pre_cut_retract`):** Reports `ENABLED (SmartPurge_K1_CFS, Max 12.0 mm)` and accurately computes the remaining gap up to `TARGET = len - sm`.
* **HTML Config UI (`config_ui.html`):** Added **Creality K1 CFS (`83.2 mm`)** preset and bumped UI badge to `v1.2.1`.

### Validation
* **Full Test Matrix (T1–T7):**
  * **T1–T3 (Creality Hi — `CREALITY_HI`, `--len 76.1`, `sm = 10.0`, `TARGET = 66.10 mm`):**
    * **T1 & T2 (`HYBRID`):** Verified `3/3` optimized (`OCE: 100.00%`); enabling Dynamic Pre-Cut Retraction (`Max 18.0 mm`) increased `CSE` from `60.98%` to `81.63%` and `OFE` from `38.37%` to `51.36%`, with exact target clamping (`66.10 mm` on TC #2 & #3) and intact `M5001` timelapse blocks.
    * **T3 (`BUCKET_ONLY`, no prime tower):** Verified `3/3` optimized (`OCE: 100.00%`, `Tow: 0.00 mm`), clean suppression of native `G1 X260 Y180 F30000` park blocks, exact flush quantities (`71.3595`, `46.9845`, `53.2381 mm`), and clean `END_PRINT`.
  * **T4–T6 (Creality K1 Max CFS — `K1_CFS`, `--len 83.2`, `sm = 10.0`, `TARGET = 73.20 mm`):**
    * **T4 & T5 (`HYBRID`):** Verified `3/3` optimized (`OCE: 100.00%`); enabling Dynamic Pre-Cut Retraction (`Max 12.0 mm`) increased `CSE` from `71.03%` to `78.74%` and `OFE` from `28.21%` to `31.27%`.
    * **T6 (`BUCKET_ONLY`, no prime tower):** Verified `3/3` optimized (`OCE: 100.00%`), `0.42 g` saved (`0.31 g` Early-Cut + `0.11 g` Pre-Cut Retraction), `Real Waste: 1.24 g` vs. `1.66 g` baseline (`CSE: 63.99%`).
  * **T7 (Cross-Platform Regression):** Confirmed zero regressions across **Klipper** (`3/3`, `CSE: 81.24%`), **Bambu Lab A1** (`3/3`, `CSE: 99.61%`), **Creality K2 Plus** (`3/3`, `CSE: 89.33%`), and **Creality SPARKX i7** (`3/3`, `CSE: 84.98%`).

## [1.2.0] - 2026-11-26

ChromaSave **v1.2.0** introduces **Creality K2 Series (`K2 Plus`, `K2`, `K2 Pro`)** CFS support (**Beta**) via `SmartPurge_K2.cfg` (`SMARTPURGE_K2_CUT` & `SMARTPURGE_K2_FLUSH`), alongside **3 critical parser fixes** resolving missed Layer 1 toolchange detections across profiles.

### Platform Support & Maturity
| Platform / Feature | Status |
| :--- | :--- |
| **Klipper** (Early-Cut + Dynamic Pre-Cut Retraction + `SmartPurge.cfg`) | **Stable** (Physically verified) |
| **OrcaSlicer Native HTML Config UI & Passive `DualLogger`** | **Stable** |
| **Creality K2 Series — K2 Plus / K2 / K2 Pro (CFS)** (`SmartPurge_K2.cfg` + Dynamic Pre-Cut Retraction) | **Beta** (G-code verified; community physical testing) |
| **Creality SPARKX i7** (Early-Cut + Native `M8200 R` Pre-Cut Retraction + Multi-Chunk Purge) | **Beta** (G-code verified; community physical testing) |
| **Bambu Lab** (Early-Cut + Multi-Chunk Purge) | **Beta** (Community testing) |
| **Bambu Lab** (Dynamic Pre-Cut Retraction) | **Experimental** |

### Added
* **Creality K2 Series Support (`K2_CFS` — K2 Plus, K2, K2 Pro):**
  * Automatic printer profile detection for Creality K2 Series CFS G-code (both `HYBRID` with prime tower and `BUCKET_ONLY` without prime tower).
  * **Klipper Macro Orchestration (`SmartPurge_K2.cfg`):**
    * Injects `SMARTPURGE_K2_CUT NEXT_EXTRUDER=<n>` (with conditional `RETRACT_BEFORE_CUT=<mm>` only when `PreCutRet > 0`) inside active safety zones immediately after retraction / `;WIPE_END` and before Z-hop.
    * Cleanly replaces native unload/park/toolchange blocks (`G17`, `G2`/`G3` spiral lifts, `G1 X0 Y245`, `T<n>`) with `SMARTPURGE_K2_FLUSH QUANTITY=<mm> TEMP=<degC> SKIP_THRESHOLD=2.0`, preserving `M104`, `; filament start gcode`, `EXCLUDE_OBJECT` markers, and return-to-part moves.
  * **Dynamic Pre-Cut Retraction (`--pre_cut_retract`):** Dynamically calculates the exact remaining gap (`min(TARGET - early_cut_saving, max_pre_cut_retract)`) up to `18.0 mm` max.
* **HTML Config UI (`config_ui.html`):** Added **Creality K2 Series (`76.1 mm`)** hotend length preset and bumped UI badge to `v1.2.0`.

### Fixed
* **Layer 1 Toolchange Detection (3 Findings Resolved):**
  * Fixed 3 parser edge cases that prevented Layer 1 (`TC #1`) toolchanges from being detected and optimized, ensuring reliable first-layer change tracking in both prime-tower (`HYBRID`) and no-tower (`BUCKET_ONLY`) workflows.
* **K2 Series End-of-Print Preservation:** Ensured trailing `; CP TOOLCHANGE START` blocks without an active toolchange and `END_PRINT` sequences remain untouched.

### Validation
* **Full Test Suite (T1–T9):**
  * **Creality K2 Series (`K2_CFS`, `--len 76.1`, `sm = 10.0`, `TARGET = 66.10 mm`):** Verified `HYBRID` (`no-pre-cut` vs. `pre-cut`: waste reduced from `0.71 g` / `CSE: 79.77%` to `0.65 g` / `CSE: 89.33%`) and `BUCKET_ONLY` (`1/1` optimized, `0.20 g` saved, `CSE: 100.00%`).
  * **Long-Retraction Guardrail Regression (T9):** Verified safe pass-through (`[OMITTED: LONG_RETRACT]`, `0/3` modified) on both **Bambu Lab A1** (`M620.11 S1`) and **Creality SPARKX i7** (`M8200 R E-`).
  * **OrcaSlicer Plugin Packaging:** Built and verified `.whl` package for OrcaCloud / OrcaSlicer Plugin Manager deployment.

---

## [1.1.1] - 2026-11-22

ChromaSave **v1.1.1** introduces **Creality SPARKX i7** native G-code support (**Beta**) with Early-Cut, native `M8200 R` Dynamic Pre-Cut Retraction, and multi-chunk chute purging, alongside a parser hardening fix for `M82`/`M83` extrusion mode detection.

### Platform Support & Maturity
| Platform / Feature | Status |
| :--- | :--- |
| **Klipper** (Early-Cut + Dynamic Pre-Cut Retraction + `SmartPurge.cfg`) | **Stable** (Physically verified) |
| **OrcaSlicer Native HTML Config UI & Passive `DualLogger`** | **Stable** |
| **Creality SPARKX i7** (Early-Cut + Native `M8200 R` Pre-Cut Retraction + Multi-Chunk Purge) | **Beta** (G-code verified; community physical testing) |
| **Bambu Lab** (Early-Cut + Multi-Chunk Purge) | **Beta** (Community testing) |
| **Bambu Lab** (Dynamic Pre-Cut Retraction) | **Experimental** |

### Added
* **Creality SPARKX i7 Native Support (`M8200`):**
  * Automatic printer profile detection via `M8200` commands without requiring custom Klipper macros.
  * **Early-Cut Relocation:** Relocates the toolchange cut sequence into hidden zones while filtering prime-tower spiral-lift moves (`G17`, `G2`) and preserving the `G1 X0 F18000` pre-cut park sequence, followed by safe *Return Travel* and *Chute Re-route*.
  * **Native Dynamic Pre-Cut Retraction:** Injects `M8200 R E-<mm>` + `M400` before `M8200 C` and post-load recovery (`G1 E<mm> F349`) after `M8200 L`, dynamically capped by the remaining cold-zone gap (`TARGET - early_cut_saving`) and `max_pre_cut_retract`.
  * **Safe Multi-Chunk Chute Purging:** Splits residual purges `> 45.0 mm` into equal chunks with cooling pulses (`M106 S255`, `G4 P2500`), retractions (`G1 E-2 F1800`), and `; WIPE` routines between chunks.
  * **Long-Retraction Safety Guardrail:** Detects native `M8200 R E-` in stock toolchanges and safely omits optimization (`[OMITTED: LONG_RETRACT]`) when OrcaSlicer's *Long retraction when cut* is enabled.
* **HTML Config UI (`config_ui.html`):** Added **SPARKX i7 (`63.2 mm`)** hotend length preset and bumped UI badge to `v1.1.1`.

### Changed
* **Klipper `SmartPurge.cfg` Upgrades:**
  * Added configurable post-purge solidification cooling pulse (`variable_pulse_cool_fan: 255`, `variable_pulse_cool_ms: 2000`) before `WIPING_CYCLE` in both `PURGE_IN_TRASH` and `FILAMENT_CHANGE`.
  * Made `filament_sensor` suspension safe across generic Klipper setups via `variable_filament_sensor` with automatic switch/motion sensor detection.
  * Added optional auxiliary/chamber fan (`variable_aux_fan`) pause and state restoration during purges and toolchanges.
  * Added a commented generic `FILAMENT_CUT` template with perpendicular `pre_cut_x` → `cut_x` staging (non-conflicting with CoPrint `cp_macro.cfg`).

### Fixed
* **Extrusion Mode Parser (`M82`/`M83`):** Replaced loose substring matching with strict anchored regexes (`^\s*M82\b`, `^\s*M83\b`) so commands like `M8200` or inline comments never trigger a false switch to absolute extrusion (`M82`).

### Validation
* **Creality SPARKX i7 (3-Layer Cube Audit):** Verified Stock Long-Retraction guardrail (`0/3` omitted), Early-Cut only (`3/3`, `0.35 g` saved, `OFE: 28.66%`), and Early-Cut + Native Pre-Cut Retraction (`3/3`, `0.42 g` saved, `OFE: 34.29%`, `CSE: 87.72%`).
* **Regression Suite (Klipper & Bambu Lab A1):** Confirmed zero regressions across Early-Cut, Pre-Cut Retraction, multi-chunk purging, and `M620.11 S1` long-retraction protection.

---

## [1.1.0] - 2026-11-21

ChromaSave **v1.1.0** graduates **Klipper Early-Cut + Dynamic Pre-Cut Retraction** and the new **native HTML Configuration UI** to **Stable** following physical print validation, while expanding **Bambu Lab** compatibility in **Beta / Experimental** mode.

### Platform Support & Maturity
| Platform / Feature | Status |
| :--- | :--- |
| **Klipper** (Early-Cut + Dynamic Pre-Cut Retraction + `SmartPurge.cfg`) | **Stable** (Physically verified) |
| **OrcaSlicer Native HTML Config UI & Passive `DualLogger`** | **Stable** |
| **Bambu Lab** (Early-Cut + Multi-Chunk Purge) | **Beta** (Community testing) |
| **Bambu Lab** (Dynamic Pre-Cut Retraction) | **Experimental** |

### Added
* **Native HTML Configuration UI (`config_ui.html`):** Replaced raw JSON editing in OrcaSlicer's plugin configuration panel with a self-contained dark-mode interface connected via `window.orca.getConfig()` / `window.orca.saveConfig()` (`has_config_ui`, `get_config_ui`, and `get_default_config`).
  * Includes quick hotend length presets (**ChromaHead** `64.857 mm`, **Bambu X1/P1** `44.485 mm`, **Bambu A1** `38.249 mm`), live `len - sm` effective target preview, automatic disabling of dependent fields, and **Safety Zones** quick toggles (*Safe Defaults*, *Select All*, *Deselect All*).
* **Dynamic Pre-Cut Retraction (`pre_cut_retract` / `max_pre_cut_retract`):** Dynamically recovers the remaining filament gap (`min(TARGET - early_cut_saving, max_pre_cut_retract)`) before cutting—working alongside partial Early-Cuts and in `[RETRACT_ONLY]` mode when Early-Cut is omitted. Available in both the OrcaSlicer plugin and CLI (`--pre_cut_retract`, `--max_pre_cut_retract`).
  * **Klipper (`SmartPurge.cfg`) — Stable:** `FILAMENT_CHANGE` accepts `RETRACT_BEFORE_CUT`, performing synchronized pre-cut retraction (`M400`) before `FILAMENT_CUT` and controlled post-load recovery (`F300`) prior to `WIPING_CYCLE`.
  * **Bambu Lab — Experimental:** Injects pre-cut retraction (`G1 E-X F1800` + `M400`) and single-shot post-load recovery (`G1 E+X F300` + `M400`) before *Return Travel* (Early-Cut) or once inside `Chunk 1/N` of `; FLUSH_START` (`RETRACT_ONLY`).
* **Native `long_retractions_when_cut` Safety Guardrail:** Detects OrcaSlicer's `M620.11 S1` (Bambu Lab) or profile/global long-retraction flags (Klipper). When active, safely omits both Early-Cut and Pre-Cut Retraction (`[OMITTED: LONG_RETRACT]`), preserves native slicer flush sequences, and displays a `[WARNING]` banner in the report.
* **Sandbox-Safe Passive Logging (`DualLogger`):** Mirrors console output to `~/chromasave_logs/chromasave_console.log` alongside `chromasave_history.log` using passive directory detection (`os.path.isdir`) without `os.makedirs`, avoiding OrcaSlicer's *Full access* permission prompt.
* **Itemized Savings Breakdown in `GLOBAL REPORT`:** Separately reports `Saved by Early-Cut` and `Saved by Pre-Cut Retraction` alongside `Dynamic Pre-Cut Retraction` status (`ENABLED`, `EXPERIMENTAL`, or `DISABLED`).

### Changed
* Updated `pyproject.toml` (`package-data`) to bundle `config_ui.html` and removed the deprecated `config_schema.json`.
* Refined Bambu Lab multi-chunk static purging (`> 45.0 mm`) with preserved flush setup headers (`M1002`, `M109`, `M106`, `M400`) and inter-flush wipe sequences.

### Fixed
* **`SmartPurge.cfg` (`PURGE_IN_TRASH`):** Fixed parameter matching so the macro reads `SKIP_THRESHOLD` passed by ChromaSave (retaining backward compatibility with `SKIP_PURGE`).
* **Change Count & OCE Accuracy:** Excluded initialization/pre-layer changes (`LAYER_NUM = -1`) from `Total Changes` and Overall Changes Efficiency (`OCE`).

### Physical Validation (Klipper — 248 Toolchanges)
Validated on a 4-color ABS/PC stress test (**27.87% real waste reduction** on scale: `55.17 g` actual vs. `76.49 g` slicer baseline; `100%` OCE). Full breakdown, scale evidence, and `.3mf` in [`examples/klipper_santa_claus_test/`](https://github.com/deathstroke-co/ChromaSave/tree/main/examples/klipper_santa_claus_test).

https://github.com/user-attachments/assets/6451f07b-2b36-4e11-bcdd-1d6e2a0991e6

### Upgrade & Testing Notes
* **Klipper Users:** Update `SmartPurge.cfg` on your printer and restart Klipper before enabling **Dynamic Pre-Cut Retraction**.
* **Bambu Lab Beta Testers:** Ensure OrcaSlicer's native *Long retraction when cut* is **disabled** before enabling ChromaSave optimization, preview the generated G-code, and monitor the first toolchanges closely. Please report feedback via [GitHub Issues](https://github.com/deathstroke-co/ChromaSave/issues).