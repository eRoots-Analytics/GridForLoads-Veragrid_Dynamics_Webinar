# GridForLoads blocks as `.vgblock` archives

A `.vgblock` file is a user block exported from the VeraGrid Dynamic Editor: ports, parameters, equations, initialization and, for a composite block, its inner diagram.

**To import one:** **File → Import data → Symbolic blocks...** → **Browse...** → **Import**. The block then appears in the editor Library under **Templates → User templates**.

Ports, parameters and wiring of every block are in the [block reference](../docs/block_reference.md).

## `device_models/` — one complete model per device

| Archive | Model | For the device |
|---|---|---|
| `01_res_complete_converter_rms__aggregated_res.vgblock` | `RES_complete_converter_RMS` | `agreggated RES` (generator) |
| `02_gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM_complete_load_RMS` | `GFM Load` (load) |
| `03_grid_breaker_rms__s0_external_grid_synchronization_breaker.vgblock` | `Grid_breaker_RMS` | `Switch` (switch) |

Each one already contains all its inner blocks.

## `component_models/` — the individual blocks

Shared by both converters:

| Archive | Block |
|---|---|
| `00_rms_pll__shared_gridforloads_component.vgblock` | `RMS PLL` |

Aggregated RES:

| Archive | Block |
|---|---|
| `01_res_rms_electrical_plant__res_complete_converter_rms__aggregated_res.vgblock` | `RES RMS electrical plant` |
| `03_res_rms_internal_oscillator__res_complete_converter_rms__aggregated_res.vgblock` | `RES RMS internal oscillator` |
| `04_res_rms_virtual_admittance__res_complete_converter_rms__aggregated_res.vgblock` | `RES RMS virtual admittance` |
| `05_res_rms_mode_transition__res_complete_converter_rms__aggregated_res.vgblock` | `RES RMS mode transition` |
| `06_res_rms_current_limiter__res_complete_converter_rms__aggregated_res.vgblock` | `RES RMS current limiter` |
| `07_res_rms_current_controller__res_complete_converter_rms__aggregated_res.vgblock` | `RES RMS current controller` |

Grid-forming load:

| Archive | Block |
|---|---|
| `01_gfm_rms_electrical_plant__gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM RMS electrical plant` |
| `02_gfm_rms_dc_load_control__gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM RMS DC-load control` |
| `05_gfm_rms_synchronizer__gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM RMS synchronizer` |
| `06_gfm_rms_lagfm_controller__gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM RMS LAGFM controller` |
| `07_gfm_rms_virtual_admittance__gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM RMS virtual admittance` |
| `08_gfm_rms_current_limiter__gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM RMS current limiter` |
| `09_gfm_rms_current_controller__gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM RMS current controller` |

Synchronisation breaker:

| Archive | Block |
|---|---|
| `01_rms_breaker_switch__grid_breaker_rms__s0_external_grid_synchronization_breaker.vgblock` | `RMS breaker switch` |

The numbers in the file names are the position of the block inside its device; they are not consecutive within this folder.

A complete device model and its component blocks describe the same equations. Use one or the other for a given device, never both.
