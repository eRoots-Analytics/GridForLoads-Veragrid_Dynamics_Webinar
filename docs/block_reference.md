# Block reference and wiring tables

This page lists every GridForLoads block of the case: its archive, ports, parameters and states, and the connections needed to assemble the two converters and the breaker from their component blocks.

Use it to check a port during the session, or to rebuild a device from nothing afterwards ([Section 18.2 of the practical session](../RMS_GFM_load_practical_session.md#182-rebuild-a-device-from-its-component-blocks)).

- [Conventions](#conventions)
- [Archives](#archives)
- [Shared PLL](#shared-pll)
- [Aggregated RES](#aggregated-res)
- [Grid-forming load](#grid-forming-load)
- [Synchronisation breaker S0](#synchronisation-breaker-s0)
- [Signals between devices](#signals-between-devices)
- [Why some inputs are used only for initialization](#why-some-inputs-are-used-only-for-initialization)

## Conventions

- Powers are in per unit on the 4 MVA base and are injections into the network.
- Angular frequencies are in rad/s; `314.159` is 50 Hz.
- `dq` voltages and currents are peak values: `1 pu` RMS is `1.4142`.
- The `d` axis is aligned with the voltage: `id` carries active current and `iq` reactive current.
- Port names are the names shown on a freshly imported block. Once an input is connected, the editor shows it with the name of the signal that feeds it.

## Archives

`vgblocks/device_models` holds one complete model per physical device:

| Archive | Model | Device type | Inputs | Outputs |
|---|---|---|---|---|
| `01_res_complete_converter_rms__aggregated_res.vgblock` | `RES_complete_converter_RMS` | Generator | `res_vm`, `res_va` | `res_p`, `res_q`, `res_tr_w` |
| `02_gfm_complete_load_rms__grid_forming_load.vgblock` | `GFM_complete_load_RMS` | Load | `gfl_vm`, `gfl_va`, `grid_pll_vm`, `grid_pll_va` | `gfl_p`, `gfl_q`, `breaker_closed_sy` |
| `03_grid_breaker_rms__s0_external_grid_synchronization_breaker.vgblock` | `Grid_breaker_RMS` | Switch | `brk_vmf`, `brk_vaf`, `brk_vmt`, `brk_vat`, `yi_brk_engagement` | `brk_pf`, `brk_qf`, `brk_pt`, `brk_qt`, `yo_brk_engagement` |

`vgblocks/component_models` holds the fifteen internal blocks, all with device type `NoDevice`. A complete device archive already contains its own copies of them: do not add a component to a device that already has the complete model.

The external source, the two lines, the resistor and the rate limiter of the breaker are not archives. They come from the VeraGrid library:

| Block | Where |
|---|---|
| `Voltage source` | **Devices → Sources**, or the catalogue template of the same name |
| `Line` | **Devices → Lines**, or the catalogue template of the same name |
| `Constant impedance load` | **Devices → Loads** |
| `gradlim_const`, shown as *Gradient limiter (constant)* | **Basic → Limits and nonlinearities → Rate limiter** |

## Shared PLL

`00_rms_pll__shared_gridforloads_component.vgblock` — block `RMS PLL`.

| Inputs | Outputs | States |
|---|---|---|
| `pll_vm`, `pll_va` | `pll_th`, `pll_w` | `pll_th`, `pll_xi` |

| Parameter | Value | Meaning |
|---|---:|---|
| `pll_wb` | `314.1592653589793` | Base angular frequency |
| `pll_kp` | `141.3786469877258` | Proportional gain |
| `pll_ki` | `14137.864698772582` | Integral gain |

The system uses three instances: the RES midpoint PLL, the load-terminal PLL and the external-grid PLL. They have the same equations and parameters but each owns its own states, so they must be three separate blocks. Import the archive once and place it three times.

## Aggregated RES

Seven blocks. Device type of the complete model: Generator.

| Block | Archive prefix | Inputs | Outputs | States |
|---|---|---|---|---|
| `RES RMS electrical plant` | `01_res_rms_electrical_plant` | `res_vm`, `res_va`, `res_tr_th`, `res_tr_w`, `res_cc_ed`, `res_cc_eq` | `res_p`, `res_q`, `res_id`, `res_iq`, `res_md`, `res_mq`, `res_mvm`, `res_mva`, `res_th0`, `res_ed0`, `res_eq0` | `res_id`, `res_iq` |
| `RMS PLL` | `00_rms_pll` | `pll_vm`, `pll_va` | `pll_th`, `pll_w` | `pll_th`, `pll_xi` |
| `RES RMS internal oscillator` | `03_res_rms_internal_oscillator` | `res_th0` | `res_osc_th`, `res_osc_w` | `res_osc_th` |
| `RES RMS virtual admittance` | `04_res_rms_virtual_admittance` | `res_md`, `res_mq`, `res_osc_w` | `res_va_idr`, `res_va_iqr` | `res_va_idr`, `res_va_iqr` |
| `RES RMS mode transition` | `05_res_rms_mode_transition` | `res_pll_th`, `res_pll_w`, `res_osc_th`, `res_osc_w`, `res_va_idr`, `res_va_iqr` | `res_tr_th`, `res_tr_w`, `res_tr_idr`, `res_tr_iqr` | — |
| `RES RMS current limiter` | `06_res_rms_current_limiter` | `res_tr_idr`, `res_tr_iqr` | `res_lim_idl`, `res_lim_iql` | — |
| `RES RMS current controller` | `07_res_rms_current_controller` | `res_id`, `res_iq`, `res_lim_idl`, `res_lim_iql`, `res_tr_w`, `res_ed0`, `res_eq0` | `res_cc_ed`, `res_cc_eq` | `res_cc_xd`, `res_cc_xq` |

### Parameters

| Block | Parameter | Value | Meaning |
|---|---|---:|---|
| Electrical plant | `res_ini_vdr`, `res_ini_vqr` | `1.4142`, `0` | Copy of the virtual-admittance voltage reference, used for initialization |
| Electrical plant | `res_ini_r`, `res_ini_x` | `0.01`, `0.10` | Copy of the virtual impedance, used for initialization |
| Virtual admittance | `res_va_vdr`, `res_va_vqr` | `1.4142`, `0` | Voltage reference in `dq` |
| Virtual admittance | `res_va_r`, `res_va_x` | `0.01`, `0.10` | Virtual resistance and reactance, pu |
| Virtual admittance | `res_va_wb` | `314.159` | Base angular frequency |
| Mode transition | `res_tr_cg` | `1.0` | Grid-forming command (event target) |
| Mode transition | `res_tr_cl` | `0.0` | Grid-following command (event target) |
| Mode transition | `res_tr_sr` | `2.0` | Slew rate of the mode weights, pu/s |
| Current limiter | `res_lim_imax` | `1.5556` | Peak current limit |

The mode transition also keeps five internal values that evolve during the simulation: the weights `res_tr_kg` and `res_tr_kl`, which follow the two commands at the slew rate, and `res_tr_dth`, `res_tr_idh`, `res_tr_iqh`, which make the transfer bumpless. Events go on the commands, not on these.

If `res_va_vdr`, `res_va_vqr`, `res_va_r` or `res_va_x` is edited, edit the copy in the plant as well. A mismatch does not break the simulation; it makes it start with a small transient.

### Connections

| From | To | Meaning |
|---|---|---|
| `RES RMS electrical plant.res_mvm` | `RMS PLL.pll_vm` | Midpoint voltage magnitude |
| `RES RMS electrical plant.res_mva` | `RMS PLL.pll_va` | Midpoint voltage angle |
| `RMS PLL.pll_th` | `RES RMS mode transition.res_pll_th` | Grid-following frame angle |
| `RMS PLL.pll_w` | `RES RMS mode transition.res_pll_w` | Grid-following frame angular frequency |
| `RES RMS internal oscillator.res_osc_th` | `RES RMS mode transition.res_osc_th` | Grid-forming frame angle |
| `RES RMS internal oscillator.res_osc_w` | `RES RMS mode transition.res_osc_w` | Grid-forming frame angular frequency |
| `RES RMS electrical plant.res_md` | `RES RMS virtual admittance.res_md` | Midpoint voltage, d axis |
| `RES RMS electrical plant.res_mq` | `RES RMS virtual admittance.res_mq` | Midpoint voltage, q axis |
| `RES RMS internal oscillator.res_osc_w` | `RES RMS virtual admittance.res_osc_w` | Frame speed of the virtual admittance |
| `RES RMS virtual admittance.res_va_idr` | `RES RMS mode transition.res_va_idr` | Grid-forming current reference, d axis |
| `RES RMS virtual admittance.res_va_iqr` | `RES RMS mode transition.res_va_iqr` | Grid-forming current reference, q axis |
| `RES RMS mode transition.res_tr_idr` | `RES RMS current limiter.res_tr_idr` | Blended current reference, d axis |
| `RES RMS mode transition.res_tr_iqr` | `RES RMS current limiter.res_tr_iqr` | Blended current reference, q axis |
| `RES RMS electrical plant.res_id` | `RES RMS current controller.res_id` | Measured current, d axis |
| `RES RMS electrical plant.res_iq` | `RES RMS current controller.res_iq` | Measured current, q axis |
| `RES RMS current limiter.res_lim_idl` | `RES RMS current controller.res_lim_idl` | Limited reference, d axis |
| `RES RMS current limiter.res_lim_iql` | `RES RMS current controller.res_lim_iql` | Limited reference, q axis |
| `RES RMS mode transition.res_tr_w` | `RES RMS current controller.res_tr_w` | Selected frame speed |
| `RES RMS mode transition.res_tr_th` | `RES RMS electrical plant.res_tr_th` | Selected frame angle |
| `RES RMS mode transition.res_tr_w` | `RES RMS electrical plant.res_tr_w` | Selected frame speed |
| `RES RMS current controller.res_cc_ed` | `RES RMS electrical plant.res_cc_ed` | Converter voltage, d axis |
| `RES RMS current controller.res_cc_eq` | `RES RMS electrical plant.res_cc_eq` | Converter voltage, q axis |
| `RES RMS electrical plant.res_th0` | `RES RMS internal oscillator.res_th0` | Initial frame angle (initialization only) |
| `RES RMS electrical plant.res_ed0` | `RES RMS current controller.res_ed0` | Initial converter voltage, d axis (initialization only) |
| `RES RMS electrical plant.res_eq0` | `RES RMS current controller.res_eq0` | Initial converter voltage, q axis (initialization only) |

That is 25 connections, and every output of every block is used.

Network ports of the device:

| Network port | Block port |
|---|---|
| `Vm` | `RES RMS electrical plant.res_vm` |
| `Va` | `RES RMS electrical plant.res_va` |
| `P` | `RES RMS electrical plant.res_p` |
| `Q` | `RES RMS electrical plant.res_q` |

## Grid-forming load

Nine blocks. Device type of the complete model: Load.

| Block | Archive prefix | Inputs | Outputs | States |
|---|---|---|---|---|
| `GFM RMS electrical plant` | `01_gfm_rms_electrical_plant` | `gfl_vm`, `gfl_va`, `gfl_lag_th`, `gfl_lag_w`, `gfl_cc_ed`, `gfl_cc_eq`, `i_dc_load_command_dc` | `gfl_p`, `gfl_q`, `gfl_vdc`, `gfl_pc`, `gfl_md`, `gfl_mq`, `gfl_mvm`, `gfl_mva`, `gfl_igd`, `gfl_igq`, `gfl_icd`, `gfl_icq`, `gfl_th0`, `gfl_ed0`, `gfl_eq0` | `gfl_id`, `gfl_iq`, `gfl_vdc` |
| `GFM RMS DC-load control` | `02_gfm_rms_dc_load_control` | `gfl_vdc` | `i_dc_load_command_dc`, `P_system_dc` | — |
| `RMS PLL` (load terminal) | `00_rms_pll` | `pll_vm`, `pll_va` | `pll_th`, `pll_w` | `pll_th`, `pll_xi` |
| `RMS PLL` (external grid) | `00_rms_pll` | `pll_vm`, `pll_va` | `pll_th`, `pll_w` | `pll_th`, `pll_xi` |
| `GFM RMS synchronizer` | `05_gfm_rms_synchronizer` | `grid_pll_th`, `gfl_pll_th`, `grid_pll_w`, `gfl_pll_w` | `breaker_closed_sy`, `frequency_adjustment_sy` | — |
| `GFM RMS LAGFM controller` | `06_gfm_rms_lagfm_controller` | `gfl_vdc`, `gfl_pc`, `i_dc_load_command_dc`, `frequency_adjustment_sy`, `gfl_pll_w`, `gfl_th0` | `gfl_lag_th`, `gfl_lag_w` | `gfl_lag_th` |
| `GFM RMS virtual admittance` | `07_gfm_rms_virtual_admittance` | `gfl_md`, `gfl_mq` | `gfl_va_idr`, `gfl_va_iqr` | `gfl_va_idr`, `gfl_va_iqr` |
| `GFM RMS current limiter` | `08_gfm_rms_current_limiter` | `gfl_va_idr`, `gfl_va_iqr` | `gfl_lim_idl`, `gfl_lim_iql` | — |
| `GFM RMS current controller` | `09_gfm_rms_current_controller` | `gfl_igd`, `gfl_igq`, `gfl_lag_w`, `gfl_lim_idl`, `gfl_lim_iql`, `gfl_ed0`, `gfl_eq0` | `gfl_cc_ed`, `gfl_cc_eq` | `gfl_cc_xd`, `gfl_cc_xq` |

### Parameters

| Block | Parameter | Value | Meaning |
|---|---|---:|---|
| Electrical plant | `gfl_r`, `gfl_x` | `0.02`, `0.20` | Resistance and reactance of each of the two reactor sections, pu |
| Electrical plant | `gfl_g` | `0.00027225` | Conductance of the internal measurement branch |
| Electrical plant | `gfl_c` | `0.02` | DC-link capacitance |
| Electrical plant | `gfl_ini_vdr`, `gfl_ini_vqr` | `1.4142`, `0` | Copy of the virtual-admittance voltage reference, used for initialization |
| Electrical plant | `gfl_ini_r`, `gfl_ini_x` | `0.04`, `0.40` | Copy of the virtual impedance, used for initialization |
| DC-load control | `power_command_dc` | `0.2` | Demand command of the device (event target) |
| DC-load control | `power_minimum_dc`, `power_maximum_dc` | `0.1`, `1.05` | Limits of the demand |
| DC-load control | `power_ramp_rate_dc` | `0.6667` | Demand ramp rate, pu/s |
| DC-load control | `device_to_system_power_scale_dc` | `0.5` | Device base to system base |
| DC-load control | `k_h_dc`, `k_p_dc` | `0.05156`, `20.0` | Gains of the DC-energy controller |
| Synchronizer | `sync_start_command_sy` | `0.0` | Synchronisation enable (event target) |
| Synchronizer | `initially_synchronized_sy` | `0.0` | Set to 1 to start with the breaker closed |
| Synchronizer | `frequency_tolerance_sy` | `0.001` | Frequency window of the close condition |
| Synchronizer | `phase_tolerance_sy` | `0.017453` | Phase window of the close condition: 1 degree in radians |
| Synchronizer | `qualification_time_sy` | `0.5` | Time the conditions must hold before closing, s |
| Synchronizer | `frequency_gain_sy`, `phase_gain_sy` | `2.0`, `0.2` | Gains of the frequency correction |
| Synchronizer | `adjustment_limit_sy`, `adjustment_slew_rate_sy` | `0.1`, `0.1` | Limit and slew rate of the frequency correction |
| Synchronizer | `sync_start_ramp_rate_sy` | `1.0` | Ramp rate of the enable signal |
| Synchronizer | `omega_nominal_sy` | `314.159` | Nominal angular frequency |
| LAGFM controller | `gfl_lag_sel` | `1.0` | Selects the internally generated frequency |
| LAGFM controller | `gfl_lag_wb` | `314.159` | Base angular frequency |
| LAGFM controller | `gfl_lag_kh`, `gfl_lag_kp` | `0.05156`, `1.9878` | LAGFM gains |
| Virtual admittance | `gfl_va_vdr`, `gfl_va_vqr` | `1.4142`, `0` | Voltage reference in `dq` |
| Virtual admittance | `gfl_va_r`, `gfl_va_x` | `0.04`, `0.40` | Virtual resistance and reactance, pu |
| Current limiter | `gfl_lim_imax` | `0.7778` | Peak current limit: `0.5 × 1.1 × √2` |
| Current controller | `gfl_cc_r`, `gfl_cc_x` | `0.02`, `0.20` | Reactor values used by the decoupling terms |
| Current controller | `gfl_cc_ffd`, `gfl_cc_ffq` | `1.4142`, `0` | Voltage feed-forward |
| Current controller | `gfl_cc_pie`, `gfl_cc_oute` | `1.0`, `1.0` | PI enable and output enable |

The demand command `power_command_dc = 0.2` is in the base of the device; with the scale `0.5` it is `0.1 pu` of the system, the initial demand. The event value `1.0` therefore asks for `0.5 pu` of the system.

If `gfl_va_vdr`, `gfl_va_vqr`, `gfl_va_r` or `gfl_va_x` is edited, edit the copy in the plant as well.

### Connections

Measurement and voltage-forming chain:

| From | To | Meaning |
|---|---|---|
| Network port `Vm` | load-terminal `RMS PLL.pll_vm` | Terminal voltage magnitude, the same signal that feeds `gfl_vm` of the plant |
| Network port `Va` | load-terminal `RMS PLL.pll_va` | Terminal voltage angle, the same signal that feeds `gfl_va` of the plant |
| `GFM RMS electrical plant.gfl_md` | `GFM RMS virtual admittance.gfl_md` | Internal measured voltage, d axis |
| `GFM RMS electrical plant.gfl_mq` | `GFM RMS virtual admittance.gfl_mq` | Internal measured voltage, q axis |
| `GFM RMS virtual admittance.gfl_va_idr` | `GFM RMS current limiter.gfl_va_idr` | Current reference, d axis |
| `GFM RMS virtual admittance.gfl_va_iqr` | `GFM RMS current limiter.gfl_va_iqr` | Current reference, q axis |
| `GFM RMS current limiter.gfl_lim_idl` | `GFM RMS current controller.gfl_lim_idl` | Limited reference, d axis |
| `GFM RMS current limiter.gfl_lim_iql` | `GFM RMS current controller.gfl_lim_iql` | Limited reference, q axis |
| `GFM RMS electrical plant.gfl_igd` | `GFM RMS current controller.gfl_igd` | Measured grid-side current, d axis |
| `GFM RMS electrical plant.gfl_igq` | `GFM RMS current controller.gfl_igq` | Measured grid-side current, q axis |
| `GFM RMS LAGFM controller.gfl_lag_w` | `GFM RMS current controller.gfl_lag_w` | Frame angular frequency |
| `GFM RMS current controller.gfl_cc_ed` | `GFM RMS electrical plant.gfl_cc_ed` | Converter voltage, d axis |
| `GFM RMS current controller.gfl_cc_eq` | `GFM RMS electrical plant.gfl_cc_eq` | Converter voltage, q axis |
| `GFM RMS electrical plant.gfl_ed0` | `GFM RMS current controller.gfl_ed0` | Initial converter voltage, d axis (initialization only) |
| `GFM RMS electrical plant.gfl_eq0` | `GFM RMS current controller.gfl_eq0` | Initial converter voltage, q axis (initialization only) |

DC-energy and LAGFM chain. Two rows with the same source are a fan-out: connect that output to both destinations.

| From | To | Meaning |
|---|---|---|
| `GFM RMS electrical plant.gfl_vdc` | `GFM RMS DC-load control.gfl_vdc` | DC-link voltage feedback |
| `GFM RMS electrical plant.gfl_vdc` | `GFM RMS LAGFM controller.gfl_vdc` | DC-link energy feedback |
| `GFM RMS electrical plant.gfl_pc` | `GFM RMS LAGFM controller.gfl_pc` | Converter active power |
| `GFM RMS DC-load control.i_dc_load_command_dc` | `GFM RMS electrical plant.i_dc_load_command_dc` | DC-load current |
| `GFM RMS DC-load control.i_dc_load_command_dc` | `GFM RMS LAGFM controller.i_dc_load_command_dc` | DC-load current used by the LAGFM |
| `GFM RMS synchronizer.frequency_adjustment_sy` | `GFM RMS LAGFM controller.frequency_adjustment_sy` | Frequency correction during synchronisation |
| load-terminal `RMS PLL.pll_w` | `GFM RMS LAGFM controller.gfl_pll_w` | Measured terminal angular frequency |
| `GFM RMS LAGFM controller.gfl_lag_th` | `GFM RMS electrical plant.gfl_lag_th` | Angle formed by the load |
| `GFM RMS LAGFM controller.gfl_lag_w` | `GFM RMS electrical plant.gfl_lag_w` | Angular frequency formed by the load |
| `GFM RMS electrical plant.gfl_th0` | `GFM RMS LAGFM controller.gfl_th0` | Initial frame angle (initialization only) |

Synchronisation chain:

| From | To | Meaning |
|---|---|---|
| external-grid `RMS PLL.pll_th` | `GFM RMS synchronizer.grid_pll_th` | External-grid angle |
| external-grid `RMS PLL.pll_w` | `GFM RMS synchronizer.grid_pll_w` | External-grid angular frequency |
| load-terminal `RMS PLL.pll_th` | `GFM RMS synchronizer.gfl_pll_th` | Load-terminal angle |
| load-terminal `RMS PLL.pll_w` | `GFM RMS synchronizer.gfl_pll_w` | Load-terminal angular frequency |

The three tables add up to 29 connections. Five outputs are diagnostics and stay unconnected:

| Output | Meaning |
|---|---|
| `GFM RMS electrical plant.gfl_mvm` | Magnitude of the internal measured voltage |
| `GFM RMS electrical plant.gfl_mva` | Angle of the internal measured voltage |
| `GFM RMS electrical plant.gfl_icd` | Converter-side current, d axis |
| `GFM RMS electrical plant.gfl_icq` | Converter-side current, q axis |
| `GFM RMS DC-load control.P_system_dc` | DC demand on the system base |

Network ports of the device:

| Network port | Block port |
|---|---|
| `Vm` | `GFM RMS electrical plant.gfl_vm` and load-terminal `RMS PLL.pll_vm` |
| `Va` | `GFM RMS electrical plant.gfl_va` and load-terminal `RMS PLL.pll_va` |
| `P` | `GFM RMS electrical plant.gfl_p` |
| `Q` | `GFM RMS electrical plant.gfl_q` |

The inputs of the external-grid PLL do not go to the load terminal. They receive the voltage of the bus `External grid`, as described under [Signals between devices](#signals-between-devices).

## Synchronisation breaker S0

Two blocks. Device type of the complete model: Switch.

| Block | Source | Inputs | Outputs |
|---|---|---|---|
| `RMS breaker switch` | `01_rms_breaker_switch` archive | `brk_vmf`, `brk_vaf`, `brk_vmt`, `brk_vat`, `yo_brk_engagement` | `brk_pf`, `brk_qf`, `brk_pt`, `brk_qt` |
| `gradlim_const` | Library, **Basic → Limits and nonlinearities → Rate limiter** | `yi` | `yo` |

| Block | Parameter | Value | Meaning |
|---|---|---:|---|
| `RMS breaker switch` | `brk_g_open` | `1e-8` | Conductance of the open switch, pu |
| `RMS breaker switch` | `brk_g_close` | `10.0` | Conductance reference of the closing ramp, pu |
| `gradlim_const` | `gradmax` | `20` | Maximum rising rate, 1/s: a 50 ms ramp |
| `gradlim_const` | `gradmin` | `-20` | Maximum falling rate, 1/s |

Connections:

| From | To | Meaning |
|---|---|---|
| `gradlim_const.yo` | `RMS breaker switch.yo_brk_engagement` | Engagement `e`, from 0 (open) to 1 (closed) |
| Close command from the load | `gradlim_const.yi` | See the next section |

| Network port | Block port |
|---|---|
| `Vmf`, `Vaf` | `RMS breaker switch.brk_vmf`, `brk_vaf` |
| `Vmt`, `Vat` | `RMS breaker switch.brk_vmt`, `brk_vat` |
| `Pf`, `Qf` | `RMS breaker switch.brk_pf`, `brk_qf` |
| `Pt`, `Qt` | `RMS breaker switch.brk_pt`, `brk_qt` |

Map the powers by name: `Qf` receives `brk_qf` and `Pt` receives `brk_pt`.

The switch current `I` obeys `(1 - e) I = (e gc + (1 - e) g0)(Vf - Vt)`, with `gc = brk_g_close` and `g0 = brk_g_open`:

- open (`e = 0`): only the `1e-8 pu` conductance conducts;
- closed (`e = 1`): ideal switch, `Vf = Vt`;
- in between: a series resistance `(1 - e) / (e gc)` that decays to zero, like a pre-insertion resistor.

The ramp is a numerical continuation of the topology change, not a model of breaker arcing. A much faster ramp, or a much larger time step, leaves too little resistance in the first step of the closure and can make the solver fail.

## Signals between devices

| Signal | Source | Destination | Block used in the editor |
|---|---|---|---|
| External-grid voltage magnitude | Bus `External grid`, `Vm` | Load: external-grid `RMS PLL.pll_vm` | **Tools → Measurements** in the load |
| External-grid voltage angle | Bus `External grid`, `Va` | Load: external-grid `RMS PLL.pll_va` | Same Measurements block |
| Breaker-close command | Load: `GFM RMS synchronizer.breaker_closed_sy` | Breaker: `gradlim_const.yi` (`yi_brk_engagement` of `Grid_breaker_RMS`) | **Tools → Interconnection in** in the load and **Tools → Interconnection out** in the breaker |

## Why some inputs are used only for initialization

Every dynamic state of the two converters has an explicit initial value, computed from the power flow by an equation of its own block. Two initial values depend on another block:

- the frame angle of the oscillator and of the LAGFM controller, which follows from the plant impedance;
- the converter voltage that the current controller must produce to hold the reactor currents steady.

Each plant therefore publishes them as the outputs `th0`, `ed0` and `eq0`, and the receiving blocks read them through inputs of the same name. These signals appear only in the initialization equations of the receiving block: no control equation uses them, and after `t = 0` they have no effect.

They must be connected. If one is missing, the receiving block has no initial value and the RMS initialization stops with the error *Failed to evaluate explicit init equation ... with unresolved vars*.
