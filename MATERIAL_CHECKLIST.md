# Material still to add or confirm

Working list for the maintainers of this repository. Delete this page once everything is settled.

## 1. Files still missing

- [ ] `SLIDES_GridForLoads_VeraGrid_dynamics.pdf` in the repository root, or change the link in the README.
- [ ] README: minimum VeraGrid version (marked `TODO`). The screenshots come from VeraGrid 7.0.0.
- [ ] README: official GridForLoads funding acknowledgement (marked `TODO`). The three logos are in place.
- [ ] `LICENSE` file. LFE_dynamics uses Apache 2.0.

## 2. Points of the starting case to confirm

`system/RMS_GFMload_case.veragrid` was read through the VeraGrid API and compared with the plan of the session.

| Device | Found in the file | Session |
|---|---|---|
| `island line` | Network ports only | Step 1 adds the `Line` block |
| `GFM Load` | One PLL, no Measurements block; Interconnection in present | Step 3 adds the PLL and the Measurements block |
| `Switch` | Network ports only | Step 4 adds the switch, the limiter and the Interconnection out block |
| `Parallel load` | A model named `Constant impedance load` that still owns `P0`, `Q0` and `V0`, without its inner blocks | Step 5 assigns the catalogue template |
| Events | Group `sim1` with the six events, including the two on `P0` of `Parallel load` | Step 8 creates them |

- [ ] **`Parallel load`:** check in the user interface that assigning the catalogue template replaces the model left in the device, and that the two `P0` events of the file then act on the new model. If they do not, delete those two events from the starting case and create them in Step 8.
- [ ] **Events:** if the events are to be created live, delete the group from the starting case; Section 12.1 of the practical session now says that the supplied cases already contain it.
- [ ] **User templates:** `RMS PLL` and `RMS breaker switch` should not be among the user templates of the starting case, so that Step 2 has something to import.

## 3. Steps not seen in a screenshot

The numbers of the guides come from simulations of `system/complete_RMS_GFMload_case.veragrid` run through the API. These click paths were written from the VeraGrid source code:

- [ ] **Step 1:** the `Line` block is under **Devices → Lines** of the Library; names of its ports.
- [ ] **Step 4:** name of the constant gradient limiter in the Library, of its ports and of its parameters (`gradmax`, `gradmin`).
- [ ] **Step 5:** **RMS model templates → Loads → Constant impedance load** in the catalogue dialog, and the `rms_template` row of the Load editor.
- [ ] **Step 10:** **RMS Compare** page, if it is going to be shown.
- [ ] **Step 11:** the small-signal study applies the first ticked events group only with the change made to `small_signal_driver.py` in the `devel_dynamics_rebuild` branch. Check from the user interface that an assessment time of `2.95 s` gives the table of Section 16.3, and that the version given to attendees includes the change.
- [ ] **Step 12:** `pll_kp` of the RES PLL is offered in the events tree under **Generator → agreggated RES**; run time of the 10 s simulation with a `0.001 s` step on the machine of the session (about 45 s for 8 s in the tests).
