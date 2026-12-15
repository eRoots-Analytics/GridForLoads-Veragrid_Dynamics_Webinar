# EMT case: the island in electromagnetic transients

This folder is an optional extra of the webinar. The practical session uses the RMS domain; here the same kind of island, formed by a **grid-forming load**, is given as an electromagnetic-transient (EMT) case for those who want to try the EMT simulation of VeraGrid.

| File | Content |
|---|---|
| `EMT_GFMload_island_case.veragrid` | The EMT case, with its dynamic models and its events group |
| [pics/](pics) | Reference results of the case |

The case was created within Task T4.3 of the GridForLoads project. Its two converter models are the ones of the complete EMT black-start benchmark of the project; the network around them is reduced so that the simulation is short.

## System

A 33 kV, 4 MVA island with three buses:

| Device | Bus | Role |
|---|---|---|
| `RES island-forming converter` | `Island PCC 33 kV` | Aggregated renewable converter. Forms the island at the start and becomes grid following during the sequence |
| `2 MW grid-forming load` | `GFM load terminal 33 kV` | The grid-forming load, behind breaker `S3 GFM-load connection breaker` |
| `0.2 MW three-phase resistive disturbance` | `Resistive load terminal 33 kV` | A balanced grounded-star resistor, behind breaker `S4 resistive-load breaker` |

There is no external grid, transformer or diode rectifier, and the case does **not** perform a black start: at `t = 0` the island is already energized, `S3` is closed, the buses are at nominal voltage and the grid-forming load consumes no active power.

Differences with the RMS case of the practical session:

- voltages and currents are instantaneous `abc` waveforms, with explicit `abc`/`qd` transformations in the controls;
- the coupling reactors of each converter are two separate sections, and the controls contain the one-step delays of the discretised reference model;
- the island is at 33 kV and has no external grid, so there is no synchronisation.

## Event sequence

The events are stored in the group `EG_simplified_islanded_EMT_demo`.

| Time | Event | Purpose |
|---:|---|---|
| 0 – 0.1 s | Energized island without load | Check the initial operating point |
| 0.1 – 1.6 s | The active power of the grid-forming load ramps up | Reach the loaded operating point |
| 1.8 – 2.3 s | The RES changes softly from grid forming to grid following | The load becomes the device that forms voltage and frequency |
| 2.5 s | `S4` connects the 0.2 MW resistor | Active-power disturbance |
| 2.8 s | `S4` disconnects the resistor | Recovery after load rejection |
| 3.1 s | End | |

The interval after 2.3 s is the interesting one: the RES is grid following, the grid-forming load holds the island, and the resistor tests it.

## Simulation settings

**Power flow** (**Settings → Power Flow**)

| Setting | Value |
|---|---|
| Ignore single node islands | **Unticked** |

This one is essential. Breaker `S3` is closed, so the power flow merges the two energized buses into a single node. With the option ticked, which is the default, that node is ignored, every bus voltage is zero and the EMT initialization fails with `assembled periodic DAE residual is 4.44e+03`. With the option unticked the power flow gives 1 pu at the PCC and at the load terminal, and 0 at the resistor terminal, which is isolated while `S4` is open.

**EMT** (**Settings → EMT**)

| Setting | Value |
|---|---|
| Integration | trapezoid |
| Initialization | `Auto` |
| Solver | `structuralCompiled` |
| Tolerance | `1e-7` |
| Simulation time | `3.1` s |
| Time step | `0.00001` s (10 µs) |

Keep the 10 µs step: several controls contain one-step delays, so another step changes the controller itself. With 310,000 steps the simulation takes about one minute.

Run the **Power Flow** first and then the **Dynamic EMT Simulation**. The warning `EMT impedance sizing uses declared nominal at zero PF voltage`, about the resistor, is expected.

## Reference results

**Complete sequence**: active and reactive power, frequency and DC link of the grid-forming load. Faint traces are the instantaneous signals; solid lines are one-cycle averages. RES powers are positive when injected; load and resistor powers are positive when consumed.

![island_power_frequency_and_dc_response.png](pics/island_power_frequency_and_dc_response.png)

**Resistor pulse**: support of the grid-forming load between 2.5 s and 2.8 s.

![resistive_disturbance_response.png](pics/resistive_disturbance_response.png)

**Phase waveforms** around the closure of `S4`.

![resistive_connection_abc_waveforms.png](pics/resistive_connection_abc_waveforms.png)

A correct run shows:

1. a stationary island before the first event;
2. a stable ramp of the load power;
3. a smooth change of the RES from grid forming to grid following;
4. the island held by the grid-forming load when the resistor is connected (frequency dips to about 49.8 Hz) and disconnected;
5. balanced 50 Hz phase waveforms during the disturbance.
