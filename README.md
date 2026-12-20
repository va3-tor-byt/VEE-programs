# VEE Programs

Keysight VEE Pro 9.32 lab programs for digital signal processing and communications labs.

Each program controls the **Keysight 33600B** waveform generator over the lab LAN (`10.32.82.x`, raw SCPI on port 5025). The generator drives the scope and the signal analyzer. Students run the RunTime version (`.vxe`).

## Layout

| Folder | What's in it |
|---|---|
| `programs/` | Generated `.vee` programs, one folder per lab |
| `generators/` | Python scripts that write the `.vee` files as text |
| `tools/check_vee.py` | Checks a `.vee` before opening it: brackets, devices, pins |
| `reference/` | Small `.vee` files saved by VEE 9.32, used as syntax templates |
| `docs/` | File-format notes and lessons learned |

## Workflow

1. Edit or write a generator in `generators/` and run it from that folder: `python gen_xxx.py`.
2. Check the output: `python tools/check_vee.py programs/<lab>/<file>.vee`.
3. Open the file in VEE Pro, test it, then use **File → Create RunTime Version** to make the `.vxe`.
4. If VEE reports an error, or you change a file by hand, commit the VEE-saved copy as well. It shows the real syntax.

## Programs

| Lab | File | Status |
|---|---|---|
| AM/FM explorer | `programs/am-fm-explorer/v1_basic.vee` | Opens in VEE |
| | `v2_panel.vee` | Opens in VEE; layout clipped |
| | `v3_buttons.vee` | Not tested |
| | `v4_spectrum.vee` | Toggle-polling version (superseded) |
| | `v5_events.vee` | **Current:** Keysight-style OK buttons + Next, auto-execute sliders, live time/spectrum plots, predictions, error shown instead of crash. Not yet opened in VEE |
