# Dynamic Editor quick reference

Where each feature used in the session is, with the labels shown by VeraGrid. The step numbers refer to the [practical session](../RMS_GFM_load_practical_session.md).

- [Main window](#main-window)
- [Three ways to give a device a dynamic model](#three-ways-to-give-a-device-a-dynamic-model)
- [The RMS editor](#the-rms-editor)
- [The Library](#the-library)
- [Block properties](#block-properties)
- [User blocks: `.vgblock` archives](#user-blocks-vgblock-archives)
- [Signals between devices](#signals-between-devices)
- [Events](#events)
- [Running studies](#running-studies)
- [Plots](#plots)
- [Three levels of saving](#three-levels-of-saving)

## Main window

The main window has six tabs: **Grid**, **Data**, **Dynamic Editor**, **Scripting**, **Results** and **Settings**.

| I want to… | Where |
|---|---|
| See the schematic and open a device | **Grid** tab |
| Edit device properties in a table | **Data** tab |
| Build dynamic models, events and dynamic plots | **Dynamic Editor** tab |
| Choose solver options | **Settings** tab, one page per study |
| See results | **Results** tab |

## Three ways to give a device a dynamic model

| | Template | Model built in the editor | Script |
|---|---|---|---|
| What it is | A ready-made model stored once in the circuit | A block diagram stored in the device | A model built by Python code and stored in the device |
| How | **Add default catalogue**, then the `rms_template` column of the device in the **Data** tab | Right-click the device → **RMS Editor** | **Scripting** tab: the console knows the open case as `circuit`; `set_rms_model(device, block, circuit.var_factory)` stores the model |
| Good for | Standard equipment: lines, transformers, sources | Converters, controllers, anything specific | Repetitive work, many devices, reproducible cases |
| In the session | Step 5 | Steps 1, 3 and 4 | Not used; see [scripting/](../scripting) |

**Add default catalogue** is a button of the main toolbar. Its dialog, **Add catalogue elements**, groups the entries in categories; the dynamic ones are **RMS model templates** and **EMT model templates**. The other categories hold static equipment data.

Saving a model in the editor clears the `rms_template` of that device: the device then keeps the edited model.

## The RMS editor

Open it with a right-click on a device → **RMS Editor**, or from the device tree of the **Dynamic Editor** tab. Buses have no editor of their own.

The workspace toolbar switches between pages: **RMS Editor**, **RMS Events**, **RMS Plots**, **RMS Compare**, and the same four for EMT.

Editor toolbar, in order:

| Button | Action |
|---|---|
| **Delete all** | Clears the canvas |
| **Save** (`Ctrl+S`) | Stores the model in the device |
| **Export selected models** | Writes the selected blocks to a `.vgblock` archive |
| **Center**, **Zoom out**, **Zoom in** | View |
| **Validate** | Opens the **Model Consistency Validation** report |
| **CheckModel** | Opens the **Inspect Model** dialog |

On the canvas:

| Action | How |
|---|---|
| Add a block | Drag it from the Library, or double-click its entry |
| Connect two ports | Drag from one port to the other |
| Open Block properties | Double-click the block, or right-click → **Properties** |
| Enter a composite block | `Ctrl` + click, or right-click → **Open internals** |
| Go back up | Click a name in the breadcrumb above the canvas |
| Rename a block | Right-click → **Change Name** |
| Other block actions | Right-click → **Block info**, **Copy**, **Paste**, **Remove**, **Change Color** |
| Plot a signal | Right-click a connection → **Add to plot...** |

The network ports of the device are already on the canvas: the bus voltages on one side and the powers returned to the network on the other. An injection has `Vm`, `Va`, `P`, `Q`; a branch has `Vmf`, `Vaf`, `Vmt`, `Vat`, `Pf`, `Qf`, `Pt`, `Qt`.

The **Validate** report has four sections: *Equation counts*, *Repeated variable names*, *Static parameter mappings* and *Variable initialization*. It is informational and never blocks saving.

## The Library

| Branch | Content |
|---|---|
| **Basic** | Elementary signal blocks, grouped by function; for example **Limits and nonlinearities** |
| **Devices** | Complete device models, by family: **Sources**, **Lines**, **Loads**… |
| **Controls** | Ready-made control blocks |
| **Procedural logic** | Blocks whose behaviour is written as step-by-step logic |
| **Tools** | **Signal pair**, **Measurements**, **Generic device**, **Interconnection in**, **Interconnection out**; **Input port** and **Output port** inside composite blocks |
| **Templates** | **Available**: templates of the circuit, for example from the catalogue. **User templates**: blocks imported from `.vgblock` archives. The branch appears once the circuit has templates |

The search box above the tree filters the entries.

Blocks of the library used in this case:

| Block | Path |
|---|---|
| `Voltage source` | **Devices → Sources** |
| `Line` | **Devices → Lines** |
| `Constant impedance load` | **Devices → Loads** |
| `gradlim_const`, shown as *Gradient limiter (constant)* | **Basic → Limits and nonlinearities → Rate limiter** |

**Signal pair** creates a pair of tags that carry a signal across the canvas without drawing a long wire. It keeps large diagrams readable.

## Block properties

Double-click a block. The window **Block properties - *name*** has four tabs:

| Tab | Content |
|---|---|
| **General options** | Table of variables and parameters: *Type*, *Name*, *Value*. Parameter values are edited here |
| **DAE model** | The model as code, by section |
| **LaTeX rendering** | The equations typeset, and their LaTeX source |

Sections of the **DAE model** tab:

| Section | Meaning |
|---|---|
| `state_vars`, `state_eqs` | Differential states and their derivatives |
| `algebraic_vars`, `algebraic_eqs` | Algebraic variables and their equations |
| `init_eqs` | Initial value of each variable, written from the power flow |
| `diff_vars`, `diff_init_eqs` | Derivative variables and their initial values |
| `retained_modes` | Values with memory that the block updates as the simulation advances |
| `procedural_logic` | Step-by-step logic of the block |

Right-click in the tables to **Add variable...**, **Add parameter...** or **Add retained mode...**.

The two buttons of the window are **Validate model** and **Accept changes**. **Accept changes** applies the edits to the working copy of the editor; the device is updated by **Save** in the editor toolbar.

A **parameter** is a value that an event can change during a simulation. That is why the events page lists parameters, not variables.

## User blocks: `.vgblock` archives

| Action | Where |
|---|---|
| Import | **File → Import data → Symbolic blocks...** → **Browse...** → **Import** |
| Find the imported block | Library → **Templates → User templates** |
| Export | Select the blocks → **Export selected models** → dialog **Export Symbolic Template** (*Device type*, *Comment*) → file name |

The import dialog, **Symbolic Block Template Editor**, also reads blocks from a `.veragrid` file. Its table shows *Domain*, *Name*, *Device type* and *Comment* for each block of the source.

Use the device type of the physical device for a complete model and `NoDevice` for an internal block.

## Signals between devices

All three blocks are under **Library → Tools**.

| Need | Block | Configuration |
|---|---|---|
| Read the voltage of any bus | **Measurements** | Double-click → **Configure measurement block** → **Select bus...** → choose the variables |
| Offer a signal of this model to others | **Interconnection in** | Connect the signal to it, then **Save** the model |
| Use a signal offered by another model | **Interconnection out** | Double-click → **Select source device…** → choose the *Source variable* |

A Measurements block is configured before it is wired. An Interconnection out lists only devices that have a saved RMS model.

## Events

Open **Events → Add RMS event**, or the **RMS Events** page of the Dynamic Editor. The page is called **Dynamic Events**.

| Element | Use |
|---|---|
| Left tree, **Parameters** | Devices and the parameters of their models; drag a parameter onto a group |
| **Create an event group** | Adds a group; a simulation is run per group |
| **Add an event to the selected event group** | Adds a row |
| **Remove the selected event or event group** | Deletes |

Columns of an event:

| Column | Meaning |
|---|---|
| *Device*, *Parameter* | What changes |
| *Time* | When the change starts, s |
| *End time* | When it ends; equal to *Time* for a step |
| *Value* | New absolute value of the parameter |
| *Transition type* | `step` or `ramp` |
| *Force step* | Subdivides the time step so that the event is applied exactly at its time |

Events and groups are also listed in the **Data** tab under **Dynamic → Rms Event** and **Rms Events Group**.

## Running studies

| Study | Settings page | Run |
|---|---|---|
| Power flow | **Power Flow**: *Solver*, *Tolerance*, *Max. iterations*, *Control Q limits*, *Distributed slack*, *Ignore single node islands* | Power-flow button of the toolbar |
| RMS simulation | **RMS Dynamics**: *Simulation time*, *Time step*, *Tolerance*, *Integration*, *Initialization*, *Problem* | **Simulations → Dynamic RMS Simulation** |
| RMS small-signal | **RMS Small-Signal**: *Assessment time*, *Modes* | **Simulations → Small-Signal RMS Simulation** |

- The default tolerance is `1e-4`; the session uses `1e-6`.
- *Integration* offers several methods; the session uses `implicit euler`.
- *Initialization* offers `Explicit` and `PseudoTransient`.
- The RMS simulation always starts from the last power flow: run the power flow again after changing static data.

## Plots

| Where | How |
|---|---|
| **Results** tab → **Dynamics** | Double-click a variable of the tree, or drag it onto a plot; **Add new plot**, **Remove selected plot**, **Display selected plot** |
| **Dynamic Editor** → **RMS Plots** | Page **Dynamic Plots**: named plots, *Time Series (Y vs Time)* or *X-Y Plot (Y vs X)*; drag variables or parameters onto them |
| On a diagram | Right-click a connection → **Add to plot...** |

The results tree shows the studies as **RMS Dynamic** and **RMS Small Signal stability**.

## Three levels of saving

| Action | Writes to |
|---|---|
| **Accept changes** in Block properties | The working copy of the editor |
| **Save** in the editor toolbar | The device |
| Saving the circuit | The `.veragrid` file |

Closing an editor with pending edits asks for confirmation: *There are unapplied changes. Do you want to close without applying them?*
