# Material still to add

Working list for the maintainers of this repository. The guides already refer to every file named here. Delete this page once everything is in place.

- [1. Case files](#1-case-files)
- [2. Block archives](#2-block-archives)
- [3. Figures](#3-figures)
- [4. Other files and texts](#4-other-files-and-texts)
- [5. Steps to confirm in the user interface](#5-steps-to-confirm-in-the-user-interface)

## 1. Case files

Two files in `system/`. Both use the device names and the static data of [Section 4 of the practical session](RMS_GFM_load_practical_session.md#4-static-network-data).

| Bus names | Device names |
|---|---|
| `External grid`, `breaker`, `Island PCC`, `GFM load bus` | `External source`, `agreggated RES`, `GFM Load`, `Parallel load`, `External grid impedance`, `Switch`, `island line` |

These are the names of the case the screenshots were taken from. The script `scripting/add_parallel_resistor_model.py` and its copy in Step 2 look for the load named exactly `Parallel load`: if the resistor has another name in the final case, change it in both places.

Static data of both files:

- [ ] Four buses, two generators, two loads, two lines, one open switch.
- [ ] `Sbase = 4 MVA`, `fBase = 50 Hz`, all buses at 20 kV.
- [ ] Lines in per unit: Thevenin impedance `R = 0.01`, `X = 0.10`; feeder `R = 0`, `X = 0.02`.
- [ ] RES `P = 0.4016275123096 MW`, `Vset = 0.9989792068037 pu`; load `P = 0.4016275123096 MW`, `Q = -0.0335352008792 Mvar`.

### `system/GFM_load_RMS_start.veragrid`

Present:

- [ ] `agreggated RES`: complete, seven blocks including its PLL, network ports connected.
- [ ] `External source`: a `Voltage source` block connected to its network ports.
- [ ] `GFM Load`: eight of its nine blocks placed and connected, network ports connected, including the PLL of the load terminal.

Missing, because participants add it:

- [ ] `External grid impedance` and `island line`: no model, and the catalogue template **Line** not imported (Step 1).
- [ ] `Parallel load`: no model (Step 2, script).
- [ ] `Switch`: no model (Steps 3, 4 and 6).
- [ ] `GFM Load`: **without** the external-grid PLL and **without** the Measurements block of `External grid`. The inputs of the synchroniser for the external-grid angle and frequency stay open (Step 5). The Interconnection in block may be present or not: Step 6 covers both cases.
- [ ] `RMS PLL` and `RMS breaker switch` not among the user templates, so that Step 3 has something to import. If they cannot be removed from the file, say in Step 3 that they are already there.
- [ ] No events and no events group.

### `system/GFM_load_RMS_complete.veragrid`

- [ ] Every model of the session, the three signals between devices and the six events in one active group.
- [ ] Resistor events as `ramp` with end times `3.1` and `3.5`, targeting `P0`.
- [ ] Checked with `python3 GFM_load_system_RMS.py`: the run must reach 8 s, the breaker must close at about 6.04 s and the small-signal study at `2.95 s` must return 21 modes with the pair at `10.3 Hz`. The script plots the signals by variable name (`res_p`, `gfl_p`, `res_tr_w`, `gfl_lag_w`, `gfl_vdc`, `breaker_closed_sy`): a variable renamed in the editor is left out of the plot.

## 2. Block archives

Copy the two folders of archives from the VeraGrid repository, `trunk/GridsForLoads_dynamic/gfm_load_rms_demo/vgblock_exports_rms/`, into `vgblocks/`:

- [ ] `vgblocks/device_models/` — 3 archives.
- [ ] `vgblocks/component_models/` — 15 archives.

The file names are listed in [vgblocks/README.md](vgblocks/README.md). Use the current export: archives exported before the plants had the `th0`, `ed0` and `eq0` outputs cannot be assembled block by block.

## 3. Figures

All the figures used by the guides are in `pics/`. `reference_response.png` was produced by `GFM_load_system_RMS.py` with a 1 ms step over 8 s; the screenshots come from VeraGrid 7.0.0.

## 4. Other files and texts

- [ ] `SLIDES_GridForLoads_VeraGrid_dynamics.pdf` in the repository root, or change the link in the README.
- [ ] README: minimum VeraGrid version (marked `TODO`).
- [ ] README: official GridForLoads funding acknowledgement and logos (marked `TODO`).
- [ ] `LICENSE` file. LFE_dynamics uses Apache 2.0.

## 5. Steps to confirm in the user interface

The numbers of the guides come from simulations run through the API with a 1 ms step. The click-by-click steps were written from the VeraGrid source code and then adapted to the screenshots; these points were not seen in a screenshot:

- [ ] **Step 2:** how a script is run in the **Scripting** tab, and that the model added by the script is shown by the **RMS Editor** of the resistor and offers `P0` in the events tree. The script was tested through the API, not inside the user interface.
- [ ] **Step 4:** the name of the constant gradient limiter in the Library and of its ports (`yi`, `yo`) and parameters (`gradmax`, `gradmin`); the name of the engagement input of a freshly placed `RMS breaker switch` (`yo_brk_engagement`).
- [ ] **Step 5:** names of the open inputs of the synchroniser on the starting case (`grid_pll_th`, `grid_pll_w` in the archive; the screenshots show `pll_th_grid`, `pll_w_grid` after connection).
- [ ] **Step 8:** an empty events group is enough to run the baseline, and the baseline is flat with the `0.0025 s` step.
- [ ] **Step 10:** results with the `0.0025 s` step against the reference values, which were computed with `0.001 s`.
- [ ] **Step 11:** **RMS Compare** page, if it is going to be shown.
- [ ] **Section 17:** value to enter in *Modes* so that the 21 modes are returned, and whether the study started from the user interface applies the events before the assessment time (`2.95 s`). In the source used to write the guide it does not, so only the script gives the modes of the table.
