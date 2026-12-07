# ChromaSave (v1.2.4)

Slash multi-color purge waste via **Early-Cut** & **Dynamic Pre-Cut Retraction**. ChromaSave optimizes color transitions in **OrcaSlicer** for single-nozzle multi-color 3D printers (**Klipper**, **Creality K2 / Hi / K1 CFS**, **Creality SPARKX i7**, and **Bambu Lab**), consuming residual melt-zone filament inside hidden zones before purging without compromising print quality.

## What's New in v1.2.4

* **"No Sparse Layers" Support:** Real-time `max_z` tracking keeps **Prime tower** safely selectable as a Safety Zone even when the tower sits lower than the printed part, lifting Z above the model before Early-Cut travels and restoring exact tower Z and feedrate afterward.
* **Universal 3-Axis `SmartPurge.cfg` (Klipper):** Supports both gantry-mounted chutes (X-only) and fixed 3-axis chutes/brushes (bed/frame mounted) with collision-free 3-step returns (`Z -> XY -> Z`), decoupled brush coordinates (`X`/`Y` axis, pass count), and toggleable `load_wiggle`.
* **Creality K1 CFS Parity:** Added configurable `variable_tnn_map` to `SmartPurge_K1_CFS.cfg` matching `SmartPurge_K2.cfg`.

## Platform Support

| Platform / Feature | Status (`v1.2.4`) |
| :--- | :--- |
| **Klipper** (*Early-Cut* + *Pre-Cut Retraction* + Universal `SmartPurge.cfg`) | **Stable** *(Physically validated)* |
| **OrcaSlicer HTML Config UI & Passive `DualLogger`** | **Stable** |
| **Creality K2 Series & Hi (CFS)** (`SmartPurge_K2.cfg`) | **Beta** *(G-code verified)* |
| **Creality K1 Series (CFS-C)** (`SmartPurge_K1_CFS.cfg`) | **Beta** *(G-code verified)* |
| **Creality SPARKX i7** (*Early-Cut* + Native `M8200 R` + Multi-Chunk Purge) | **Beta** *(G-code verified)* |
| **Bambu Lab** (*Early-Cut* + Multi-Chunk Purge / *Pre-Cut Retraction*) | **Beta / Experimental** *(A1 validated)* |

## How It Works

After every cut, a filament plug remains between the cutter blade and nozzle tip (`83.2 mm` K1 CFS, `76.1 mm` K2/Hi, `64.857 mm` ChromaHead, `63.2 mm` SPARKX i7, `44.5 mm` Bambu X1/P1, `38.25 mm` Bambu A1). ChromaSave relocates the cut earlier (**Early-Cut**) to consume that plug inside hidden zones, retracts any remaining gap before cutting (**Pre-Cut Retraction**), and purges only the residual transition volume based on OrcaSlicer's flush matrix.

## Quick Configuration (OrcaSlicer)

1. Go to **Process -> Others -> Slicing Pipeline Plugin**, add **ChromaSave**, and click **Configure**.
2. Select your printer preset, adjust **Safety Margin (`sm`)** and **Safety Zones**, and click **Save Configuration**.

> **Preview Note:** On **Bambu Lab**, OrcaSlicer runs the plugin immediately after slicing and shows Early-Cut shifts directly in Preview. On **all other printers**, slice and then **Export G-code** or **Send/Print** to run the plugin (reopen the exported G-code to preview).

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `len` | `64.857 mm` | Cutter-to-nozzle length (use your printer preset). |
| `sm` | `10.0 mm` | Safety margin (`TARGET = len - sm`): `20 mm` ChromaHead, `10–15 mm` CFS / SPARKX / Bambu. |
| `min_saving` / `skip_purge` | `3.0 / 2.0 mm` | Min Early-Cut saving required / residual chute purge threshold skipped. |
| `purge_target` | `hybrid` | `hybrid` discounts prime tower extrusion; `bucket_only` purges all residual volume in chute. |
| `pre_cut_retract` | `false` | Dynamic retraction before cut up to `max_pre_cut_retract` (`18.0 mm` default, `12.0 mm` K1 CFS). |

## Klipper Setup (Stable)

1. Download `SmartPurge.cfg` from [GitHub](https://github.com/deathstroke-co/ChromaSave/tree/main/klipper_configs) into `~/printer_data/config/` and add `[include SmartPurge.cfg]` to `printer.cfg`.
2. **Filament Start G-code:**
   ```gcode
   ; Filament gcode
   {if layer_num >= 0}
      PURGE_IN_TRASH
   {endif}
   ```
3. **Machine Change Filament G-code:**
   ```gcode
   FILAMENT_CHANGE LAYER_NUM=[layer_num] NEXT_EXTRUDER=[next_extruder] MATERIAL=[filament_type]
   ```

### `SmartPurge.cfg` Hardware Variables (`-999` = axis ignored)

| Variable | Default | Gantry Chute (X-only) | Fixed 3-Axis Chute / Brush |
| :--- | :--- | :--- | :--- |
| `purge_x` / `purge_y` / `purge_z` | `-17` / `-999` / `-999` | Set `purge_x`; keep `Y`/`Z` at `-999`. | Set real `X`, `Y`, and `Z >= 0`. |
| `wipe_x` / `wipe_y` / `wipe_z` | `-999` | Keep `-999` (aligned with chute). | Set brush start coords (`-999` inherits). |
| `wipe_axis` / `wipe_dist` / `wipe_count` | `"X"` / `20` / `1` | Brush axis, stroke (mm), and passes. | `"X"` or `"Y"`, signed distance, passes. |
| `load_wiggle` | `1` | `1` (X oscillation during swap). | `0` (static over enclosed chute). |
| `z_hop` / `travel_speed` / `z_speed` | `3.0` / `12000` / `2100` | Safety lift & travel speeds (mm/min). | Tune for your Z kinematics. |
| `filament_sensor` / `aux_fan` | `"filament_sensor"` / `""` | Auto-paused during cut/purge. | Leave `""` to disable. |

## Creality CFS, SPARKX i7 & Bambu Lab (Beta)

* **Creality K2 / Hi / K1 CFS:** Include `SmartPurge_K2.cfg` (K2/Hi) or `SmartPurge_K1_CFS.cfg` (K1 CFS) in `printer.cfg`, verify `variable_tnn_map` matches your CFS slots, and select your preset (`sm`: `10–15 mm`). *Creality Hi:* keep `retract_len_before_cut: 0` in stock `box.cfg`.
* **SPARKX i7 & Bambu Lab:** Auto-detected—no macros needed. Turn **OFF** `Long retraction when cut` in OrcaSlicer (printer & filament profiles); if left ON, ChromaSave safely omits optimization (`[OMITTED: LONG_RETRACT]`).

## Optional Persistent Logs

Every G-code ends with a full `GLOBAL REPORT`. For persistent logs without *Full access*, create `~/chromasave_logs` and grant **Read and write** to `/path/to/home/chromasave_logs/*` in OrcaSlicer plugin permissions.

## Links & License

* **GitHub & Full Docs:** [github.com/deathstroke-co/ChromaSave](https://github.com/deathstroke-co/ChromaSave)
* **Support:** [ko-fi.com/luismlara](https://ko-fi.com/luismlara)
* **License:** GNU AGPLv3 — Copyright (C) 2026 Luis Miguel Lara (`deathstroke-co`)