# Hands-on: a grid-forming load in the VeraGrid Dynamic Editor

## Guide contents

1. [Session context](#1-session-context)
   1. [Who we are](#11-who-we-are)
   2. [What is VeraGrid?](#12-what-is-veragrid)
   3. [The GridForLoads case](#13-the-gridforloads-case)
   4. [Repository files and session roadmap](#14-repository-files-and-session-roadmap)
2. [Learning objectives](#2-learning-objectives)
3. [System overview](#3-system-overview)
   1. [Network topology](#31-network-topology)
   2. [Who controls what](#32-who-controls-what)
   3. [Modelling conventions and bases](#33-modelling-conventions-and-bases)
4. [Static network data](#4-static-network-data)
5. [The starting case](#5-the-starting-case)
6. [Step 1 — Build the model of a line from the Library](#6-step-1--build-the-model-of-a-line-from-the-library)
7. [Step 2 — Import `.vgblock` archives](#7-step-2--import-vgblock-archives)
8. [Step 3 — Add the external-grid PLL to the load](#8-step-3--add-the-external-grid-pll-to-the-load)
9. [Step 4 — Give the breaker its dynamic model](#9-step-4--give-the-breaker-its-dynamic-model)
10. [Step 5 — Assign a catalogue template to the parallel load](#10-step-5--assign-a-catalogue-template-to-the-parallel-load)
11. [Step 6 — Power flow](#11-step-6--power-flow)
12. [Step 7 — First RMS simulation and plots](#12-step-7--first-rms-simulation-and-plots)
13. [Step 8 — Create the RMS events](#13-step-8--create-the-rms-events)
14. [Step 9 — Run the sequence and read the results](#14-step-9--run-the-sequence-and-read-the-results)
15. [Step 10 — Try it yourself](#15-step-10--try-it-yourself)
16. [Step 11 — Small-Signal RMS analysis](#16-step-11--small-signal-rms-analysis)
17. [Step 12 — Excite a mode with an event](#17-step-12--excite-a-mode-with-an-event)
18. [Optional — Export a block and rebuild a device](#18-optional--export-a-block-and-rebuild-a-device)
19. [Troubleshooting](#19-troubleshooting)
20. [Final checklist](#20-final-checklist)

---

## 1. Session context

### 1.1. Who we are

eRoots Analytics is a Barcelona-based spin-off of the Universitat Politècnica de Catalunya (UPC), founded in 2022. The company develops and commercializes advanced tools and services for electrical-power-system modelling, simulation and decision support. VeraGrid is the central open-source platform developed by eRoots.

### 1.2. What is VeraGrid?

VeraGrid is an open-source platform for modelling, analysing and visualizing electrical and energy systems. The same project holds the network data, the dynamic models, the events, the study settings and the results, and every study can be run from the graphical user interface or from the Python library.

| Area | Representative capabilities |
|---|---|
| Energy and market modelling | Investment analysis, adequacy, sector coupling, dispatch and optimal power flow |
| Static and time-series grid studies | Power flow, contingency analysis, short circuits and time-series simulations |
| Dynamic simulation | Small-Signal stability, RMS time-domain simulation and EMT simulation |

This session is about the third row, and in particular about the **Dynamic Editor**: the part of the interface where the dynamic model of each device is drawn as a block diagram.

### 1.3. The GridForLoads case

The system used in this session was created within Task T4.3 of the European GridForLoads project. It is a compact RMS case that shows how a controllable electrical load can provide grid-forming functionality: the load, not a generator, ends up setting the voltage and the frequency of an island.

The sequence that we will simulate is:

1. An island is already energised by a renewable energy source (RES) that operates in grid-forming mode.
2. The grid-forming (GFM) load increases its demand through its own controlled ramp.
3. The RES changes from grid-forming to grid-following operation. From then on the load forms the island.
4. A resistor is connected and disconnected next to the load, as a disturbance.
5. The load synchronises the island with an external grid, and the breaker between them closes by itself when the synchronism conditions are met.

The case is the RMS reduction of a complete electromagnetic-transient (EMT) model of the same project. It keeps the control and electrical states that set power, voltage, frequency, current limiting and synchronisation, and it removes waveform-level detail (switching, transformer inrush, black start), so it runs fast enough for a live session.

### 1.4. Repository files and session roadmap

Download or clone this repository and keep its folder structure. See the [README](README.md) for how to install and start VeraGrid.

| Repository file | Purpose |
|---|---|
| [system/RMS_GFMload_case.veragrid](system/RMS_GFMload_case.veragrid) | Starting case of the session: open it and save a personal working copy |
| [system/complete_RMS_GFMload_case.veragrid](system/complete_RMS_GFMload_case.veragrid) | Completed case, ready for the RMS and Small-Signal studies: use it to check a connection or to catch up |
| [vgblocks/RMS_PLL_block.vgblock](vgblocks/RMS_PLL_block.vgblock) | The block `RMS PLL` as a `.vgblock` archive |
| [vgblocks/RMS_synchronization_breaker.vgblock](vgblocks/RMS_synchronization_breaker.vgblock) | The block `RMS breaker switch` as a `.vgblock` archive |
| [GFM_load_system_RMS.py](GFM_load_system_RMS.py) | The same studies run through the VeraGrid Python API, including the small-signal study of Steps 11 and 12 |
| [docs/dynamic_editor_quick_reference.md](docs/dynamic_editor_quick_reference.md) | Where each Dynamic Editor feature is, in one page |
| [docs/block_reference.md](docs/block_reference.md) | Ports, parameters and wiring tables of every block of the case |

Keep the supplied cases unchanged and save your work under a different file name.

**Session order:** open the starting case → build the model of a line from the Library → import two `.vgblock` archives → add the external-grid PLL to the load → model the breaker → assign a catalogue template to the parallel load → **Power Flow** → **RMS simulation without events** → the six events → **RMS simulation again** → experiments → **Small-Signal RMS** → excite a mode with one more event.

## 2. Learning objectives

At the end of the session, participants should be able to:

- open the **RMS Editor** of a device, drag blocks from the **Library** and connect them;
- import RMS templates with **Add default catalogue** and assign them through `rms_template`;
- import user blocks from `.vgblock` archives and reuse them in several devices;
- read and edit a block through **Block properties**: parameters, equations and initialization;
- move through a block hierarchy and validate a model;
- pass signals between devices with **Measurements** and **Interconnection** blocks;
- create RMS events on dynamic parameters, as steps and as ramps;
- run RMS simulations, plot variables and compare runs;
- relate each part of the response to the control block that produces it;
- read the modes and participation factors of a small-signal study and confirm one of them in the time domain.

## 3. System overview

### 3.1. Network topology

![Single-line diagram of the grid-forming-load RMS system](pics/system_single_line.png)

*Figure 1. The reduced RMS system. The external grid and its Thevenin impedance are on the left, followed by the synchronisation breaker S0. The RES, the grid-forming load and the resistive disturbance are in the island on the right.*

```text
External grid source
  |-- External ideal voltage source
  |
  +-- External grid Thevenin impedance (Line)
          |
       S0 breaker grid side
          |
          +-- S0 external-grid synchronization breaker (Switch, open)
                  |
               Island PCC
                  |-- Aggregated RES
                  |
                  +-- GFM load feeder -- GFM load terminal
                                           |-- Grid-forming load
                                           +-- Parallel resistive disturbance
```

S0 is open in the static data. The initial power flow therefore sees two islands: the external source with its Thevenin line, and the energised island supplied by the RES.

### 3.2. Who controls what

| Device | Dynamic model | Role |
|---|---|---|
| `External source` | Library `Voltage source` | Stiff external grid: fixed voltage magnitude and angle |
| `External grid impedance`, `island line` | Library `Line` | Passive series impedances |
| `Switch` | `RMS breaker switch` and a rate limiter | Switch closed by a signal from the load, not by a timed event |
| `agreggated RES` | Seven GridForLoads blocks | Converter that starts in grid-forming mode and hands over to grid-following mode |
| `GFM Load` | Nine GridForLoads blocks | Load converter with DC link, grid-forming control (LAGFM) and the synchroniser |
| `Parallel load` | Constant-impedance load model | Resistor switched in and out by events |

The two converter models are block diagrams made of smaller blocks:

| Inside the RES | What it does |
|---|---|
| `RES RMS electrical plant` | Series reactor in `dq` coordinates; computes the terminal `P` and `Q` |
| `RMS PLL` | Measures the angle and frequency of the voltage: the frame used in grid-following mode |
| `RES RMS internal oscillator` | Fixed 50 Hz angle: the frame used in grid-forming mode |
| `RES RMS virtual admittance` | Grid-forming law: converts a voltage error into a current reference |
| `RES RMS mode transition` | Blends the two frames and the two current references with slew-limited weights |
| `RES RMS current limiter` | Limits the current reference |
| `RES RMS current controller` | Current PI that produces the converter voltage |

| Inside the grid-forming load | What it does |
|---|---|
| `GFM RMS electrical plant` | AC reactors, DC-link capacitor and terminal `P`, `Q` |
| `GFM RMS DC-load control` | The controlled DC demand and its ramp |
| `GFM RMS LAGFM controller` | Load-Altering Grid-Forming Mechanism: turns the DC-link energy balance into the frequency and angle of the load |
| `GFM RMS virtual admittance`, `GFM RMS current limiter`, `GFM RMS current controller` | Voltage-forming inner chain |
| `RMS PLL` (two instances) | One measures the load terminal, the other the external grid |
| `GFM RMS synchronizer` | Compares the two PLLs, nudges the load frequency and issues the breaker-close command |

In this session we will add one of those blocks by hand, the PLL of the RES, and we will connect the signals that travel between devices. Everything else inside the two converters is already assembled in the starting case.

### 3.3. Modelling conventions and bases

| Quantity | Value | Use |
|---|---:|---|
| System base power, `Sbase` | 4 MVA | Common base for per-unit powers and impedances |
| Nominal frequency, `fBase` | 50 Hz | Base of the PLLs and oscillators |
| Nominal voltage | 20 kV | All four buses |

- Dynamic powers are in per unit on the 4 MVA base: `0.1 pu` is `0.4 MW`.
- Both converter models report the power they **inject** at their bus. The load therefore shows a negative `gfl_p` when it consumes.
- Frequencies are stored as angular frequencies in rad/s: `314.159 rad/s` is `50 Hz`.
- Converter-frame voltages and currents are peak values: a `1 pu` RMS voltage is `1.4142` in the `dq` signals.

## 4. Static network data

The static network is already in the starting case. These tables are reference checks, not instructions to create another network.

| Bus | Nominal voltage | Static role |
|---|---:|---|
| `External grid` | 20 kV | Slack bus |
| `breaker` | 20 kV | Node between the Thevenin impedance and S0 |
| `Island PCC` | 20 kV | Coupling point of the island |
| `GFM load bus` | 20 kV | Terminal of the load and of the resistor |

| Device | Type and connection | Static data |
|---|---|---|
| `External source` | Generator at `External grid` | `P = 0 MW`, `Vset = 1 pu`, `Snom = 1000 MVA` |
| `agreggated RES` | Generator at `Island PCC` | `P = 0.401627 MW`, `Vset = 0.9989 pu`, `Snom = 4 MVA` |
| `GFM Load` | Load at `GFM load bus` | `P = 0.401627 MW`, `Q = -0.033535 Mvar` |
| `Parallel load` | Load at `GFM load bus` | `P = 0 MW`, `Q = 0 Mvar` |
| `External grid impedance` | Line, `External grid` → `breaker` | `R = 0.01 pu`, `X = 0.10 pu`, `B = 0` |
| `Switch` | Switch, `breaker` → `Island PCC` | Inactive (open) |
| `island line` | Line, `Island PCC` → `GFM load bus` | `R = 0`, `X = 0.02 pu`, `B = 0` |

Two details of this table matter for the dynamic study:

- **Line `R` and `X` are in per unit**, on the 4 MVA base. A feeder entered as `X = 2.0` instead of `0.02` is a reactance one hundred times larger: the island then cannot carry the load demand, its voltage collapses during the demand ramp and the RMS simulation stops with a Newton error.
- **The RES `Vset` and the load `P`, `Q` are not round numbers on purpose.** Every dynamic state of the two converters is initialized from the power flow. The simulation starts in steady state only if the power flow is the equilibrium of the controls, and that equilibrium is the point given above. With `Vset = 1`, `P = 0.4`, `Q = 0` the simulation still runs, but it starts with a transient that has nothing to do with the events.

## 5. The starting case

1. Open `system/RMS_GFMload_case.veragrid` in VeraGrid and use **Save as** to create your working copy.
2. Double-click a device in the schematic: its editor opens on the **Properties** tab. Check a few values of Section 4: the two line reactances, the RES `Vset`.

   ![The editor of a device opened from the schematic](pics/check_static_properties.png)

The starting case contains the complete static network and most of the dynamic models. Four things are missing, and each one is added in a different way:

| Device | State in the starting case | What we will do |
|---|---|---|
| `agreggated RES` | Complete: its seven blocks are placed and connected | Nothing; we read it as an example |
| `External source` | Complete: a `Voltage source` block connected to its network ports | Nothing |
| `External grid impedance` | Complete: a `Line` block connected to its network ports | Nothing; it is the pattern for Step 1 |
| `island line` | Only its network ports | Drag a `Line` block from the Library (Step 1) |
| `GFM Load` | Eight of its nine blocks are placed and connected; the PLL that measures the external grid is missing | Add the PLL from a `.vgblock` archive and a Measurements block (Step 3) |
| `Switch` | Only its network ports | Add the switch from a `.vgblock` archive, a rate limiter and an Interconnection out block (Step 4) |
| `Parallel load` | No working model | Assign a catalogue template (Step 5) |
| RMS events | — | The six events of the sequence (Step 8) |

Buses need no action: their RMS connection points (`Vm` and `Va`) are supplied automatically.

## 6. Step 1 — Build the model of a line from the Library

Every device has its own page in the **Dynamic Editor**. The page shows the network ports of the device, and the model is what we put between them.

1. Right-click `External grid impedance` in the schematic and choose **RMS Editor**. This line is already modelled: one `Line` block between `INPUT_CONN`, which gives the voltages of the two buses (`Vmf`, `Vaf`, `Vmt`, `Vat`), and `OUTPUT_CONN`, which takes the powers at both ends (`Pf`, `Qf`, `Pt`, `Qt`).

   ![The RMS Editor page of a device: network ports, one block and the Library](pics/open_rms_editor.png)

   The picture shows the same pattern on the page of `External source`: `INPUT_CONN`, one block, `OUTPUT_CONN`, and the block **Library** on the right.

2. Right-click `island line` and choose **RMS Editor**. Its page has the two port blocks and nothing between them.
3. In the **Library**, open **Devices → Lines** and drag **Line** onto the canvas. Double-clicking the entry also inserts it.
4. Connect the four voltages of `INPUT_CONN` to the inputs of the block and its four power outputs to `OUTPUT_CONN`. Drag from one port to the other and match the ports by name, not by their position in the drawing.
5. Press **Save** (`Ctrl+S`) in the editor toolbar. The message *Model saved* confirms that the model is now stored in the device. Save the circuit too.

The `Line` block reads `R`, `X` and `B` from the static line, so the same block gives each line its own impedance.

**Editing and saving are separate actions.** Changes go to the working copy of the editor; **Save** writes the model to the device; saving the circuit writes it to the file.

## 7. Step 2 — Import `.vgblock` archives

A `.vgblock` file is a user block exported from the Dynamic Editor: its ports, parameters, equations, initialization and, when it has one, its inner block diagram. It is how models travel between projects and between people.

The folder `vgblocks` of this repository has the two archives of the session:

| Archive | Block | Used in |
|---|---|---|
| `RMS_PLL_block.vgblock` | `RMS PLL` | Step 3 |
| `RMS_synchronization_breaker.vgblock` | `RMS breaker switch` | Step 4 |

1. Open **File → Import data → Symbolic blocks...**. The **Symbolic Block Template Editor** opens.
2. Press **Browse...** and select `vgblocks/RMS_PLL_block.vgblock`. The table lists the block `RMS PLL` with its domain, device type and comment. Press **Import**.

   ![The Symbolic Block Template Editor with the PLL archive loaded](pics/import_vgblock.png)

3. Repeat with `vgblocks/RMS_synchronization_breaker.vgblock`, which contains `RMS breaker switch`.

The imported blocks now appear in the editor **Library** under **Templates → User templates**, next to the catalogue templates under **Templates → Available**.

![Imported blocks under Templates, User templates](pics/library_user_templates.png)

In the picture every block of the GridForLoads model has been imported, which is why the list is longer than yours. The same panel shows the **Tools** branch that we use in Steps 3 and 4.

## 8. Step 3 — Add the external-grid PLL to the load

This is the block we build into an existing model by hand.

### 8.1. Open the load and find what is missing

1. Right-click `GFM Load` and choose **RMS Editor**.

   ![The grid-forming load of the starting case, without its external-grid PLL](pics/gfm_load_without_grid_pll.png)

2. Identify the blocks of Section 3.2. One PLL is already there: it measures the terminal of the load.
3. Find `GFM RMS synchronizer`. Two of its inputs are unconnected: `grid_pll_th` and `grid_pll_w`, the angle and the angular frequency of the **external grid**.

   The synchroniser compares the external grid with the terminal of the load and closes the breaker when both agree. It can see its own terminal, but nothing tells it yet what the external grid is doing. We need a second PLL, and that PLL must measure a bus that is not the bus of the load.

### 8.2. Read a remote bus with a Measurements block

A device normally sees only its own bus. The **Tools** branch of the Library has the block that reads another one.

1. Drag **Tools → Measurements** onto the canvas. Double-click it: the dialog **Configure measurement block** opens.

   ![Configuring a Measurements block on the External grid bus](pics/measurements_block_dialog.png)

2. Press **Select bus...**, choose `External grid` and tick the group `MEASUREMENTS_VOLTAGE_ANGLE`. It gives the block the outputs `Vm` and `Va` of that bus. Accept with **OK**.

A Measurements block must be configured before it is wired: the editor asks to remove its connections before its bus can be changed.

### 8.3. Place and connect the PLL

1. Drag **RMS PLL** from **Library → Templates → User templates** onto the canvas, between the Measurements block and the synchroniser.
2. Make the four connections:

   | From | To | Meaning |
   |---|---|---|
   | `Measurements.Vm` | `RMS PLL.pll_vm` | Voltage magnitude of the external grid |
   | `Measurements.Va` | `RMS PLL.pll_va` | Voltage angle of the external grid |
   | `RMS PLL.pll_th` | `GFM RMS synchronizer.grid_pll_th` | External-grid angle |
   | `RMS PLL.pll_w` | `GFM RMS synchronizer.grid_pll_w` | External-grid angular frequency |

   ![The grid-forming load with the external-grid PLL connected](pics/gfm_load_with_grid_pll.png)

   After a connection is made, the input port takes the name of the signal that feeds it: this is how the editor tells which signal a port carries.

Do not connect this PLL to the network ports of the load. Fed with the voltage of its own terminal, the synchroniser would compare the island with itself and could close the breaker onto a grid that is not in phase.

### 8.4. Read the block with Block properties

Double-click the PLL, or right-click it and choose **Properties**. The window **Block properties** has three tabs.

![Block properties of the PLL: General options tab](pics/pll_block_properties_general.png)

- **General options** lists the parameters and the variables with their type and value. A tick in the column **Output** makes a variable an output port of the block. The PLL has three parameters:

  | Parameter | Value | Meaning |
  |---|---:|---|
  | `pll_wb` | `314.159` | Base angular frequency, rad/s |
  | `pll_kp` | `141.379` | Proportional gain |
  | `pll_ki` | `14137.86` | Integral gain |

- **DAE model** shows the model as code, in sections: `state_vars`, `algebraic_vars`, `state_eqs`, `algebraic_eqs`, `init_eqs` and others. The PLL has two states, the angle `pll_th` and the integrator `pll_xi`.

  ![Block properties of the PLL: DAE model tab](pics/pll_block_properties_dae.png)

- **LaTeX rendering** shows the same equations typeset.

In the pictures the inputs already read `Vm` and `Va`, the signals connected to them, and the outputs were renamed `pll_th_grid` and `pll_w_grid` to tell this PLL from the one of the load terminal. Variables can be renamed in this window.

Look at `init_eqs`. Every state has an entry there: it is the value the state takes at `t = 0`, written from the power-flow result. The angle starts at the measured voltage angle and the integrator at zero, which is a PLL that is already locked. A model whose states start at their steady values does not produce a start-up transient.

Change nothing for now and close the window. When a value is edited, the **Accept changes** button applies it to the working copy of the editor.

### 8.5. Validate and save

1. Press **Validate** in the editor toolbar. The report **Model Consistency Validation** has four sections: *Equation counts*, *Repeated variable names*, *Static parameter mappings* and *Variable initialization*. It is informational and does not block saving. In the grid-forming load and in the breaker, the *Variable initialization* section lists a few algebraic variables without an explicit initial value; they are solved when the simulation is initialized.
2. Press **Save** (`Ctrl+S`) and save the circuit.

## 9. Step 4 — Give the breaker its dynamic model

The model of the breaker has three blocks: the electrical equations of the switch, from the archive; a rate limiter, from the Library; and the block that brings the close command from the load.

![The finished model of the breaker](pics/breaker_model_connected.png)

### 9.1. The switch

1. Right-click `Switch` and choose **RMS Editor**. The canvas shows the network ports of a branch: `INPUT_CONN` with `Vmf`, `Vaf`, `Vmt`, `Vat` and `OUTPUT_CONN` with `Pf`, `Qf`, `Pt`, `Qt`.
2. Drag **RMS breaker switch** from **Library → Templates → User templates** onto the canvas and connect the ports by name:

   | Network port | `RMS breaker switch` port |
   |---|---|
   | `Vmf` | `brk_vmf` |
   | `Vaf` | `brk_vaf` |
   | `Vmt` | `brk_vmt` |
   | `Vat` | `brk_vat` |
   | `Pf` | `brk_pf` |
   | `Qf` | `brk_qf` |
   | `Pt` | `brk_pt` |
   | `Qt` | `brk_qt` |

   One input stays open: the *engagement* of the switch, from 0 (open) to 1 (closed).

### 9.2. The rate limiter

1. In the Library, open **Basic → Limits and nonlinearities → Rate limiter** and drag the constant gradient limiter onto the canvas. Connect its output to the engagement input of the switch.
2. Double-click the limiter and set `gradmax = 20` and `gradmin = -20` in **Block properties**. Press **Accept changes**.

The rate limiter turns the close command, which jumps from 0 to 1, into an engagement that rises over `1 / 20 = 50 ms`. While it rises, the switch behaves as a series resistance that decays to zero, like a pre-insertion resistor. When the engagement is 1 the switch is ideal; when it is 0 only a `1e-8 pu` conductance remains (`brk_g_open`; the other parameter of the switch is `brk_g_close = 10`).

### 9.3. The close command, from another device

Most signals of a dynamic model stay inside one device. The close command does not: it is computed by the synchroniser of the load and used by the breaker. A signal that goes from one dynamic model to another needs a block at each end, both from the **Tools** branch.

1. The sending end is already in the starting case. In the model of `GFM Load`, the output `breaker_closed_sy` of `GFM RMS synchronizer` goes to an **Interconnection in** block, which publishes it for other dynamic models.

   ![breaker_closed_sy published with an Interconnection in block](pics/interconnection_in.png)

2. Back on the page of `Switch`, drag **Tools → Interconnection out** onto the canvas and double-click it.
3. Press the button at the top of the dialog, choose `GFM Load` and tick the published variable. It is listed as `INTERCONNECTION_IN_1/breaker_closed_sy_out`: the name of the publishing block and the signal.

   ![Selecting the source device and variable of an Interconnection out block](pics/interconnection_out_dialog.png)

4. Connect the output of the block to the input of the rate limiter. The model now looks like the picture at the top of this step.
5. Press **Save** and save the circuit.

A published signal becomes visible to other devices only after the model that publishes it has been saved. If `GFM Load` is not offered in the dialog, save the model of the load first.

The breaker is now closed by the synchroniser of the load. No timed event will ever close it: it closes only after the phase and frequency differences between the external grid and the load terminal have stayed within tolerance for `0.5 s`.

## 10. Step 5 — Assign a catalogue template to the parallel load

A **template** is a ready-made dynamic model stored in the circuit and shared by every device that points to it. It is the fastest way to give a model to standard equipment, and no drawing is needed.

1. Click the **Add default catalogue** button of the main toolbar. The dialog **Add catalogue elements** opens.

   ![The Add catalogue elements dialog with the RMS model templates expanded](pics/add_default_catalogue.png)

2. Expand **RMS model templates → Loads** and tick **Constant impedance load**. Accept with **Import models**. The picture shows the same dialog with the branch **Lines** expanded.

   > Do not take the neighbouring constant-power load: we need a demand proportional to `Vm²`, which is what a resistor does. The other categories of the dialog, such as **Sequence line types**, contain static equipment data, not dynamic models.

3. Double-click `Parallel load` in the schematic. In the **Load editor**, tab **Properties**, find the row `rms_template`, click its value and choose **RMS template → Constant impedance load**. Accept with **OK**.

   ![The rms_template row of a device editor](pics/assign_line_template.png)

   The picture shows the same row in the editor of a line.

4. Save the circuit.

**Importing a template only adds it to the circuit. Assigning `rms_template` connects it to a device.** Both steps are needed. The same property is a column of the device tables in the **Data** tab, which is quicker when many devices need a template.

The power of this model follows `P0 (Vm / V0)²`. `P0` is the active power of the load at its initial voltage; it is initialized from the power flow, where this load has `P = 0`, so the resistor starts disconnected. We will change `P0` with events.

**Library block, archive and catalogue template all end in the same place:** a model stored in the device. Which one to use depends on where the model comes from, not on what the simulation needs.

**Checkpoint:** every device now has a model. `island line`, `GFM Load` and `Switch` were saved in their editors; `Parallel load` points to a template.

## 11. Step 6 — Power flow

The power flow gives the operating point from which every dynamic state is initialized.

1. Open the **Settings** tab, page **Power Flow**, and set:

   | Option | Value |
   |---|---|
   | Solver | Newton Raphson |
   | Tolerance | `1e-12` |
   | Max. iterations | `50` |
   | Control Q limits | Disabled |
   | Distributed slack | Disabled |
   | Ignore single node islands | Disabled |

2. Run the power flow and check the result:

   | Bus | Voltage |
   |---|---:|
   | `External grid` | `1.000000 pu`, `0°` |
   | `breaker` | `1.000000 pu`, `0°` |
   | `Island PCC` | `0.998900 pu` |
   | `GFM load bus` | `0.999066 pu`, `-0.115°` from the PCC |

   The RES injects `0.1004 pu` (`0.4016 MW`) and the breaker carries nothing.

The tolerance is tighter than usual because the residual of the power flow is the initial imbalance of the island. If static data is edited later, run the power flow again before any dynamic study.

## 12. Step 7 — First RMS simulation and plots

### 12.1. Create an events group

The RMS simulation runs once per events group, so the circuit needs at least one group, even an empty one.

1. Open **Events → Add RMS event**. The page **RMS Events** of the Dynamic Editor opens.
2. If the case has no events group, press **Create an event group**, give it a name, for example `sim1`, and accept. Leave it empty for now.

The supplied cases already contain the group `sim1` with the six events of Step 8. For this first run, untick the group, or untick nothing and go straight to Step 9: the first half second of that run is the same baseline.

### 12.2. Configure and run

1. Open the **Settings** tab, page **RMS Dynamics**, and set:

   | Option | Value |
   |---|---|
   | Integration | `implicit euler` |
   | Initialization | `Explicit` |
   | Problem | `standard` |
   | Tolerance | `1e-6` |
   | Simulation time | `10 s` |
   | Time step | `0.0025 s` |

   ![RMS Dynamics settings](pics/rms_settings.png)

   The default tolerance, `1e-4`, is too loose for this case.

2. Run **Simulations → Dynamic RMS Simulation** and wait for it to finish.
3. Check the log. Lines of the form *API-object initial value overrides the model-template fallback* are information, not errors: they say that the `Line` template took `R` and `X` from the static line.

### 12.3. Plot the result

There are three ways to plot a dynamic variable.

- **Results tab → RMS Dynamic.** The tree **Dynamics results** lists every device and its variables. Double-click a variable to plot it, or drag it onto a plot of the **Dynamic plots** list. A plot can hold several variables and opens in its own window; the table on the right shows the values.

  ![The RMS Dynamic results with a plot of the three bus voltages](pics/results_dynamics_plot.png)

  The picture was taken after Step 9, with the complete sequence of events; the first run gives flat lines.

- **Dynamic Editor → RMS Plots.** The page **Dynamic Plots** creates named plots, either *Time Series (Y vs Time)* or *X-Y Plot (Y vs X)*, that stay in the project.
- **From a diagram.** In the RMS editor, right-click a connection and choose **Add to plot...**. This is the quickest way to plot the signal you are looking at.

Plot these four signals:

| Device | Variable | Meaning | Expected without events |
|---|---|---|---:|
| Bus `Island PCC` | `Vm` | Island voltage | `0.9989 pu`, constant |
| `agreggated RES` | `res_tr_w` | Frequency of the RES control frame, rad/s | `314.159` (50 Hz), constant |
| `GFM Load` | `gfl_lag_w` | Frequency set by the load, rad/s | `314.159` (50 Hz), constant |
| `GFM Load` | `gfl_vdc` | DC-link voltage | `1.0 pu`, constant |

All four must be flat lines. **Do not add events until this baseline is flat.** A drift without events means that the model does not start at an equilibrium: check the static data of Section 4, the connections and the saved models before going on.

## 13. Step 8 — Create the RMS events

An RMS event changes a **parameter of a dynamic model** at a given time. It never changes a static property of the device.

1. Open **Events → Add RMS event**. The left tree, **Parameters**, lists the devices by type and the parameters of their models.
2. Select your events group. Drag a parameter from the tree onto the group, or press the **+** button of the page and fill the row.
3. Create the six events of this table. The parameter names are exact and case-sensitive.

   | Device | Parameter | Time | End time | Value | Transition type |
   |---|---|---:|---:|---:|---|
   | `GFM Load` | `power_command_dc` | `0.5` | `0.5` | `1.0` | `step` |
   | `agreggated RES` | `res_tr_cg` | `2.0` | `2.0` | `0.0` | `step` |
   | `agreggated RES` | `res_tr_cl` | `2.0` | `2.0` | `1.0` | `step` |
   | `Parallel load` | `P0` | `3.0` | `3.1` | `-0.025` | `ramp` |
   | `Parallel load` | `P0` | `3.4` | `3.5` | `0.0` | `ramp` |
   | `GFM Load` | `sync_start_command_sy` | `4.0` | `4.0` | `1.0` | `step` |

   ![The RMS Events page with the six events of the sequence](pics/open_rms_events_page.png)

   **Force step** can stay unticked: every event time is a multiple of the time step, so each event already falls on a step. The tick in front of the group name is what makes the simulation use the group.

4. Check the records under **Data → Dynamic → Rms Event** and save the circuit.

What each event does:

| Event | Effect |
|---|---|
| `power_command_dc = 1.0` | Asks the load for full demand. The DC-load control applies its own ramp, so the power rises over about 1.2 s instead of jumping |
| `res_tr_cg = 0.0` and `res_tr_cl = 1.0` | Turn the grid-forming command of the RES off and its grid-following command on. Two internal slew limiters make the transfer last 0.5 s |
| `P0 = -0.025`, ramp to 3.1 s | Connects the resistor: `0.025 pu` (`0.1 MW`) at 1 pu voltage. The value is negative because powers are injections |
| `P0 = 0.0`, ramp to 3.5 s | Disconnects the resistor |
| `sync_start_command_sy = 1.0` | Allows the load to start synchronising with the external grid |

Three remarks:

- The value of an event is the **new absolute value** of the parameter, not an increment.
- `res_tr_cg` and `res_tr_cl` are the *commands*. The model also has `res_tr_kg` and `res_tr_kl`, which are the slew-limited *weights* that follow them. The events go on the commands.
- The resistor uses a **ramp**. The island has no shunt element, so every node voltage is tied to the reactor currents of the converters: connecting a load in a single time step forces a current jump through those reactors and shows up as a one-sample voltage spike. A 100 ms ramp applies the same disturbance gently. Step 10 compares both.

## 14. Step 9 — Run the sequence and read the results

1. Keep the settings of Step 7 and run **Dynamic RMS Simulation** again. The simulation starts from the power flow; it does not continue the previous run.
2. Plot the four signals of Step 7, plus `res_p` of the RES and `breaker_closed_sy` of the load.

![Reference response of the complete sequence](pics/reference_response.png)

*Figure 2. Reference response of the complete sequence, computed by the script of this repository with a 1 ms step over 8 s.*

| Interval | What happens | Reference values |
|---|---|---|
| `0–0.5 s` | Energised island; the RES forms it | PCC at `0.99898 pu`, 50 Hz |
| `0.5–1.7 s` | The load demand ramps up; the RES supplies it | RES power from `0.100` to `0.511 pu`; load frequency about `49.95 Hz`; PCC voltage down to `0.9735 pu` |
| `2.0–2.5 s` | The RES hands over to grid-following mode; the load forms the island | Small bounded excursion: PCC up to `0.979 pu`, frequencies within `±0.02 Hz` |
| `3.0–3.5 s` | The resistor is connected and removed | RES frequency down to `49.856 Hz`, load frequency to `49.880 Hz`, DC link to `0.977 pu` |
| `4.0–6.0 s` | The synchroniser shifts the load frequency by up to `+0.06 Hz` to align the phases | Phase error decreases; the breaker is still open |
| `≈ 6.04 s` | The close command latches; the breaker engages over 50 ms | RES frequency briefly `49.90–50.03 Hz`, load frequency up to `50.09 Hz` |
| After the closure | Grid-connected operation | PCC at `0.9969 pu`, both frequencies at `50.000 Hz`, DC link at `1.000 pu` |

Things worth noticing:

- **Before 2 s the RES frequency is exactly 50 Hz.** Its oscillator is a fixed clock; the load follows it. **After 2.5 s the two frequencies move together**, and it is the load that sets them: the RES only follows through its PLL.
- **The frequency drops while the resistor is connected** (about `49.895 Hz`) and recovers when it is removed. This is the droop-like behaviour of the LAGFM: more demand, lower frequency, with the DC link absorbing the difference.
- **The breaker time is not in the events table.** We asked for synchronisation at 4 s; the breaker closed about 2 s later, when the synchroniser was satisfied.

The reference values were computed with a `0.001 s` step. Values depend slightly on the time step, mostly at the breaker closure: between `0.001 s` and `0.00025 s` the differences stay below `0.04 Hz` and `0.004 pu`. With the `0.0025 s` of Step 7 expect differences of that kind, a little larger.

## 15. Step 10 — Try it yourself

Each experiment changes one thing. Run the simulation again and compare with Step 9: keep a plot of the reference run, or use the **RMS Compare** page of the Dynamic Editor. The values quoted were obtained with a `0.001 s` step.

| Experiment | Change | What to look at | Reference result |
|---|---|---|---|
| Resistor as a step | Set both `P0` events to `step`, with *End time* equal to *Time* | Frequency of the RES between 3 and 3.6 s | RES frequency swings to `49.72–50.18 Hz` instead of `49.86–50.04 Hz`; one-sample voltage spikes down to `0.954 pu` |
| Larger disturbance | Set the first `P0` event to `-0.05` | Load frequency and DC link | Load frequency down to `49.76 Hz`, DC link to `0.954 pu`; the breaker closes later, at about `6.23 s` |
| Later synchronisation | Move `sync_start_command_sy` to `5.0 s` | Breaker closure | Closure moves by the same second, to about `7.04 s` |
| No handover | Delete the two RES events | Frequencies and breaker | The RES keeps the island at exactly 50 Hz and the breaker does not close in the first 8 s |

The last experiment is the reason for the whole demonstration. While the RES is the grid-forming device, its oscillator fixes the frequency of the island and the load cannot move the island phase towards the external grid. Only once the load forms the island can it steer the frequency and bring the two systems into synchronism.

You can also edit a model parameter instead of an event: open the RES, double-click `RMS PLL`, change `pll_kp` in **General options**, press **Accept changes**, then **Save** the model and run again. Put the original value back afterwards.

## 16. Step 11 — Small-Signal RMS analysis

The small-signal study linearizes the assembled model around an operating point and returns its modes: for each one an eigenvalue `λ = σ + jω`, and the participation of every state in it. A negative `σ` means decay, the oscillation frequency is `|ω| / 2π`, and the damping ratio is `-σ / |λ|`.

### 16.1. Which operating point

The initial point is not the interesting one: at `0 s` the RES still forms the island and the load only draws its start-up power. The point this system was built for is the island **formed by the load, with the RES following it**. The event sequence holds that point in steady state twice:

| Window | What has happened | State |
|---|---|---|
| `0 – 0.5 s` | Nothing | RES grid-forming, load at start-up power |
| `0.5 – 2.0 s` | Demand ramp of the load | Moving |
| `2.0 – 2.8 s` | RES handover from grid-forming to grid-following | Moving |
| **`2.8 – 3.0 s`** | — | **Steady: load grid-forming, RES grid-following** |
| `3.0 – 3.8 s` | Resistor connected and disconnected | Moving |
| **`3.8 – 4.0 s`** | — | **Steady, same operating point** |
| `4.0 s` onwards | Synchronizer active, then breaker closed | Frequency is being steered |

The assessment time of this session is **`2.95 s`**. At that instant the largest state derivative is below `3e-3` per second, the frequency is `50.0000 Hz`, the DC voltage is `1.0000 pu`, the RES delivers `0.511 pu` and the load absorbs it. The modes computed at `3.95 s` are equal to five significant figures, which confirms that the point is stationary.

### 16.2. Run it

1. In **Settings**, page **RMS Small-Signal**, set the **Assessment time** to `2.95`.
2. Run **Simulations → Small-Signal RMS Simulation**.
3. Open **Results → RMS Small Signal stability**. The drop-down list below it offers the results of the study:

   | Result | What it shows | Use |
   |---|---|---|
   | **Modes** | One row per mode: the eigenvalue, its frequency and its damping ratio | Find the modes with the smallest damping or a positive real part |
   | **Participation Factors** | One row per state and one column per mode | Go down the column of a mode to see which states own it |
   | **S-Domain Plot** | The eigenvalues in the complex plane | See at a glance whether anything is close to, or beyond, the imaginary axis |
   | **State Matrix**, **Right Eigenvectors** | The linearized model itself | Further analysis outside VeraGrid |

   Start with **Modes**, note the number of the mode with the smallest damping, and then read its column in **Participation Factors**.

The study first simulates up to the assessment time with the events of the first ticked events group, and then linearizes the model at that instant. The events group must therefore be ticked: without events the model never leaves its initial point, and any assessment time returns the modes of Section 16.4.

> **Older versions.** VeraGrid versions that do not apply the events in this study return the table of Section 16.4 for any assessment time. If your table does not show the `10.3 Hz` pair of Section 16.3, run [GFM_load_system_RMS.py](GFM_load_system_RMS.py), which attaches the events group itself:
>
> ```shell
> python3 GFM_load_system_RMS.py
> ```

### 16.3. The modes at 2.95 s: load grid-forming, RES grid-following

The model has 21 states, so there are 21 modes. None has a positive real part:

| Mode | Eigenvalue (1/s, rad/s) | Frequency | Damping ratio | Main states |
|---|---|---:|---:|---|
| 1 | `0` | — | — | `gfl_lag_th`: the island has no absolute angle reference |
| 2 | `0` | — | — | An integrator decoupled from the other states (participation `1.0`) |
| 3–4 | `-14.8 ± j64.6` | `10.3 Hz` | `0.22` | RES `pll_th` 0.25, `pll_xi` 0.24, `res_cc_xd` 0.13, `res_cc_xq` 0.09: the PLL of the RES and its current controller |
| 5–6 | `-21.2 ± j20.4` | `3.25 Hz` | `0.72` | `res_osc_th`, `gfl_cc_xd`, `res_cc_xd` |
| 7 | `-26.2` | — | — | `res_cc_xq` |
| 8–9 | `-31.4 ± j314.2` | `50.0 Hz` | `0.10` | `res_va_idr`, `res_va_iqr`: virtual admittance of the RES, decoupled after the handover |
| 10, 11 | `-44.8`, `-53.6` | — | — | `res_cc_xd`; `gfl_vdc` (DC link of the load) |
| 12–13 | `-97.3 ± j100.0` | `15.9 Hz` | `0.70` | PLL at the load terminal |
| 14–15 | `-100.0 ± j100.0` | `15.9 Hz` | `0.707` | PLL on the external grid |
| 16–17 | `-185.5 ± j340.4` | `54.2 Hz` | `0.48` | `gfl_va_idr`, `gfl_va_iqr`: virtual admittance of the load |
| 18–19 | `-722.0 ± j168.4` | `26.8 Hz` | `0.97` | `gfl_id`, `gfl_iq` |
| 20–21 | about `-2.7e7` | — | — | Converter currents, very fast |

How to read the participation factors:

- **Each column of participation factors belongs to one mode and adds up to one.** A state with `0.5` owns half of that mode. Two states with `0.5` each, such as the angle and the integrator of a measuring PLL, are a second-order loop that nothing else touches.
- **A mode spread over several blocks is an interaction.** The pair at `10.3 Hz` has half of its participation in the PLL of the RES (`pll_th`, `pll_xi`) and almost a quarter in the current controller of the RES (`res_cc_xd`, `res_cc_xq`). It is the least damped mode that matters (damping `0.22`), and it is the one we excite in Step 12.
- **Compare with the same block elsewhere.** The two other PLLs only measure, so they keep their design values: `15.9 Hz`, damping `0.70`. The PLL of the RES has the same gains; what moved its mode to `10.3 Hz` and `0.22` is that the converter it steers changes the very voltage it measures.
- **A mode owned by one block that is out of the loop does not shape the response.** The `50 Hz` pair belongs only to the virtual admittance of the RES, which the handover has disconnected from the control.
- **The two modes at the origin are not instabilities**: one is the free angle of an island (`gfl_lag_th`), the other an integrator that no other state takes part in.

### 16.4. The modes at 0 s: RES grid-forming

For comparison, set the assessment time to `0` and run the study again. This is the initial point:

| Mode | Eigenvalue (1/s, rad/s) | Frequency | Damping ratio | Main states |
|---|---|---:|---:|---|
| 1 | `0` | — | — | Decoupled integrator |
| 2–3 | `-12.9 ± j317.7` | `50.6 Hz` | `0.04` | Virtual admittance and reactor currents of the load |
| 4–5 | `-22.7 ± j11.0` | `1.74 Hz` | `0.90` | Current controller of the load, `gfl_lag_th` |
| 6–7 | `-30.3 ± j4.7` | `0.75 Hz` | `0.99` | Current controller of the RES |
| 8, 9 | `-43.5`, `-56.6` | — | — | `gfl_lag_th`, `gfl_vdc` |
| 10–15 | three pairs at about `-99.9 ± j100.0` | `15.9 Hz` | `0.707` | One pair per PLL; each PLL only measures |
| 16–21 | from `-652` to very fast | — | — | Fast, well damped electrical and control modes |

The `10.3 Hz` pair does not exist here: while the RES forms the island its PLL is not in the loop, so it sits with the other two at `15.9 Hz`. The mode appears only after the handover. **A small-signal result belongs to one operating point and one control mode.**

## 17. Step 12 — Excite a mode with an event

The small-signal study says which mode is the weakest and which states own it. The participation factors point at the PLL of the RES, so its proportional gain `pll_kp` is the natural parameter to try.

### 17.1. What the small-signal study predicts

The same study, repeated at `2.95 s` with other values of `pll_kp` of the RES:

| `pll_kp` | Eigenvalue (1/s, rad/s) | Frequency | Damping ratio | |
|---:|---|---:|---:|---|
| `141.4` (design) | `-14.8 ± j64.6` | `10.3 Hz` | `0.22` | Stable |
| `100` | `-8.6 ± j66.8` | `10.6 Hz` | `0.13` | Stable |
| `70` | `-3.8 ± j67.9` | `10.8 Hz` | `0.06` | Stable, long ringing |
| `50` | `-0.5 ± j68.4` | `10.9 Hz` | `0.01` | At the limit |
| `35` | `+2.0 ± j68.7` | `10.9 Hz` | `-0.03` | **Unstable** |
| `15` | `+5.4 ± j68.8` | `10.9 Hz` | `-0.08` | **Unstable** |

Only this pair moves. The pair at `3.2 Hz` stays at `-21 ± j20`, and the two measuring PLLs do not change, because the event touches only the PLL of the RES. With `pll_kp = 15` the prediction is an oscillation at about `10.9 Hz` that grows with `e^(5.4 t)`: it doubles every `0.13 s`.

The other parameters of the weak mode behave as expected: a larger `pll_ki` raises its frequency (`15.5 Hz` with `30000`) and leaves its damping near `0.22`. Gains of the load (`gfl_lag_kp`, `k_p_dc`) move it only slightly, which agrees with their small participation.

### 17.2. The event

1. In the **RMS Events** page, add a seventh event to the group:

   | Device | Parameter | Time | End time | Value | Transition type |
   |---|---|---:|---:|---:|---|
   | `agreggated RES` | `pll_kp` | `2.6` | `2.6` | `15` | `step` |

   `GFM Load` has two parameters with the same name, one per PLL. Take the one of the RES, under **Generator**.

2. In **Settings → RMS Dynamics**, set the **Time step** to `0.001 s`. Section 17.4 explains why.
3. Run **Dynamic RMS Simulation** and plot `pll_w` of `agreggated RES` (divide by `2π` for hertz), or `res_tr_w`.

At `2.6 s` the handover has finished and the RES follows the island, so the gain changes at a quiet moment. A change of gain is not a disturbance: it does not move the operating point. What it changes is how the system answers to the next disturbance, however small.

### 17.3. What the simulation shows

![Frequency measured by the PLL of the RES with and without the event on pll_kp](pics/pll_mode_excitation.png)

*Figure 3. Frequency measured by the PLL of the RES. Blue: reference sequence. Orange: `pll_kp = 15` from `2.6 s`, `0.001 s` step. Green: the same event with a `0.0025 s` step.*

| | Small-signal prediction | Time-domain simulation, `0.001 s` step |
|---|---|---|
| Frequency of the oscillation | `10.9 Hz` | `11.1 Hz` |
| Growth rate | `+5.4 1/s` | `+3.3 1/s` between `2.6` and `3.0 s` |
| Outcome | Unstable | Grows from `±0.01 Hz` to about `±0.6 Hz`, then stays there |

- **The mode is the one the study named.** The oscillation has the predicted frequency and it appears in the states with the largest participation: the frequency and the angle of the RES PLL.
- **The resistor at `3.0 s` is what makes it visible quickly.** Before it, the oscillation grows from the small residue of the handover; the connection of the resistor gives it a larger starting amplitude.
- **The linear model predicts the growth, not the end.** After about `4.5 s` the amplitude stops growing and the oscillation becomes sustained, at about `11.5 Hz`: the nonlinear parts of the model bound it. A linear analysis cannot see that.
- **The breaker never closes.** The synchroniser asks for phase and frequency differences within tolerance for `0.5 s`, and the island never gives it that. One badly tuned gain in the grid-following converter prevents the reconnection of the whole island.

### 17.4. Why the time step matters here

The green curve of Figure 3 is the same event with the `0.0025 s` step of Step 7. The oscillation is there, at `11 Hz`, but it does not grow, and the breaker closes at `6.06 s` as if the system were stable.

The implicit Euler method damps every oscillation a little. For a mode of angular frequency `ω` and a step `h`, it adds about `-ω² h / 2` to the real part:

| Time step | Numerical damping at `68.8 rad/s` | Real part seen by the simulation | |
|---:|---:|---:|---|
| `0.0025 s` | `-5.9 1/s` | `5.4 - 5.9 = -0.5 1/s` | Looks stable |
| `0.001 s` | `-2.4 1/s` | `5.4 - 2.4 = +3.0 1/s` | Grows; the simulation gives `+3.3` |
| `0.00025 s` | `-0.6 1/s` | `+4.8 1/s` | Close to the prediction |

The small-signal study has no time step, so it gives the real part of the model itself. **When a time-domain simulation and a small-signal study disagree about a lightly damped mode, check the time step before doubting either of them.** A step that is fine for the reference sequence, whose weakest mode has a real part of `-14.8`, is too coarse to judge a mode near the stability limit.

### 17.5. Variations

| Change | Prediction | What to look at |
|---|---|---|
| `pll_kp = 70` instead of `15` | `-3.8 ± j67.9`: stable, damping `0.06` | A ringing at `10.8 Hz` after each resistor event that takes several tenths of a second to die out; the breaker closes |
| `pll_kp = 35` | `+2.0 ± j68.7`: slowly unstable | Needs a `0.0005 s` step to grow; the amplitude reaches about `±0.3 Hz` by `5 s` |
| Put `pll_kp` back to `141.4` with one more event at `5.0 s` | The mode is stable again | Whether the oscillation dies out and the breaker closes later |

## 18. Optional — Export a block and rebuild a device

### 18.1. Export your own `.vgblock`

1. In an RMS editor, select one or several blocks.
2. Press **Export selected models** in the editor toolbar. The dialog **Export Symbolic Template** asks for the device type and a comment.
3. Choose a file name. The result is a `.vgblock` archive that anyone can import as in Step 2.

Use the device type `NoDevice` for an internal block such as a controller, and the type of the physical device for a complete model.

### 18.2. Rebuild a device from its blocks

The starting case gave us the two converters almost complete. [docs/block_reference.md](docs/block_reference.md) has what is needed to build them again: the ports and parameters of every block and the port-to-port wiring tables, 25 connections for the RES and 29 for the grid-forming load.

Work on a copy of the completed case. Export the blocks of one converter as in Section 18.1, press **Delete all** on its page, and build the model again from your archives. Do one device at a time, save often, and compare your result with `system/complete_RMS_GFMload_case.veragrid`.

## 19. Troubleshooting

| Symptom | Check or action |
|---|---|
| An imported template has no effect | Assign it in the `rms_template` row of the device; importing alone is not enough |
| A block does not appear in the Library | `.vgblock` blocks are under **Templates → User templates**; catalogue templates under **Templates → Available** |
| Edits disappear after closing the editor | Press **Accept changes** in Block properties, then **Save** in the editor, then save the circuit |
| `Interconnection out` does not list the grid-forming load | Save the model of the load: a published signal is visible only after its model has been saved |
| A Measurements block cannot be edited | Remove its connections first, configure the bus, then connect it again |
| *Failed to evaluate explicit init equation ... with unresolved vars* | An input used for initialization is not connected. In the converters these are `th0`, `ed0` and `eq0`, which go from the electrical plant to the oscillator or LAGFM block and to the current controller |
| *RMS Newton correction budget exhausted* during the demand ramp, with the load voltage falling | A line reactance is wrong. Line `R` and `X` are in per unit: `island line` must have `X = 0.02`, not `2.0` |
| The baseline without events is not flat | Check the RES `Vset` and the load `P`, `Q` of Section 4, the power-flow tolerance and that every model was saved |
| The RES frequency does not follow the island after 2.5 s | The two RES events are missing or target the wrong parameter |
| Nothing happens at an event time | Check the device, the exact parameter name and that the events group is ticked |
| The resistor has no effect | The value must be negative (`-0.025`), the event must target `P0`, and the template must be **Constant impedance load** |
| The breaker never closes | Check the four connections of Step 3 and the model of Step 4, the `sync_start_command_sy` event and that the RES has handed over; see the last experiment of Step 10. With the event of Step 12 it is the expected result |
| The breaker closes immediately at 4 s | The close command is driven by an event instead of the synchroniser. No event should target the breaker |
| The oscillation of Step 12 does not grow | The time step is too large: use `0.001 s` or less (Section 17.4) |
| The small-signal table does not show the `10.3 Hz` pair | The study was linearized at the initial point: tick the events group and check the assessment time; see also the note of Section 16.2 |
| The simulation is slow | The run time grows with the number of steps. A `0.0025 s` step is enough for the reference sequence |
| Log lines *API-object initial value overrides the model-template fallback* | Information only: the `Line` model took its values from the static line |

## 20. Final checklist

### Models

- [ ] Work started from `system/RMS_GFMload_case.veragrid` and is saved as a personal copy.
- [ ] `island line` has a `Line` block from the Library between its network ports.
- [ ] `RMS PLL` and `RMS breaker switch` were imported from their `.vgblock` archives.
- [ ] The external-grid PLL of the load reads `Vm` and `Va` of `External grid` through a Measurements block and feeds `grid_pll_th` and `grid_pll_w` of the synchroniser.
- [ ] The breaker switch is connected to the eight network ports, and a rate limiter with `gradmax = 20`, `gradmin = -20` feeds its engagement input.
- [ ] `breaker_closed_sy` reaches the rate limiter through an Interconnection out block.
- [ ] `Parallel load` points to the catalogue template **Constant impedance load**.
- [ ] Every edited model was saved to its device, and the circuit was saved.

### Studies

- [ ] **Power Flow** converged with tolerance `1e-12`; the island PCC is at `0.9989 pu`.
- [ ] **First RMS simulation**, without events: flat voltage, frequency and DC link.
- [ ] **Six events** in one ticked group, with the resistor events as ramps.
- [ ] **Second RMS simulation**: demand ramp, RES handover, disturbance, synchronisation and breaker closure at about 6.04 s.
- [ ] At least one experiment of Step 10 was run and compared.
- [ ] **Small-Signal RMS**: 21 modes, none unstable; at `2.95 s` the weakest pair is the PLL of the RES at `10.3 Hz`, damping `0.22`.
- [ ] **Mode excitation**: with `pll_kp = 15` on the RES from `2.6 s` and a `0.001 s` step, an oscillation of about `11 Hz` grows and the breaker does not close.
