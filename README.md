![VeraGrid_banner.png](pics/VeraGrid_banner.png)

# GridForLoads – VeraGrid Dynamics Webinar

Here you will find the information and files of the hands-on webinar on the VeraGrid **Dynamic Editor**, given within the European [GridForLoads](https://www.gridforloads.eu/) project.

We use a system of that project, an island formed by a **grid-forming load**, to show how dynamic models are built, connected, simulated and inspected in VeraGrid, our open-source software:

- assigning ready-made RMS templates and building models block by block;
- importing and exporting user blocks as `.vgblock` archives;
- reading a block through its properties: parameters, equations and initialization;
- passing signals between devices;
- creating events, running RMS simulations and plotting the results;
- running a small-signal study and confirming one of its modes in the time domain.

The webinar is organised by **eRoots Analytics** and **CITCEA-UPC**, partners of the GridForLoads project.

<p align="center">
  <img src="pics/Grid_for_loads_logo.webp" alt="GridForLoads" height="80">
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="pics/CITCEA_logo.jpg" alt="CITCEA-UPC" height="80">
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="pics/eRoots_logo.png" alt="eRoots Analytics" height="80">
</p>

## About GridForLoads

[GridForLoads](https://www.gridforloads.eu/) (*Grid Forming Loads to provide maximum flexibility and enable future power systems with very high renewable generation penetration*) develops the concept of grid-forming loads: the loads, and not only the generators, provide the grid-forming functions, so that renewable generation can run at its maximum available power. The project covers the definition of the concept, the controllers, their implementation in electric-vehicle chargers, pump drives and railway power systems, and the system-level studies.

The consortium is formed by UPC (CITCEA), which coordinates the project, eRoots, SuperGrid Institute, Wallbox, EcoVibes, AIT Austrian Institute of Technology and SBB.

**Funding.** The GridForLoads project receives funding from the European Union's Horizon Europe research and innovation programme under Grant Agreement no 101192350.

## Start here

| Document | Content |
|---|---|
| [Practical session](RMS_GFM_load_practical_session.md) | The step-by-step guide followed during the webinar |
| [Dynamic Editor quick reference](docs/dynamic_editor_quick_reference.md) | Where each feature is, in one page |
| [Block reference and wiring tables](docs/block_reference.md) | Ports, parameters and connections of every block of the case |
| [Slides](GridForLoads%20VeraGrid%20dynamic%20webinar%20slides.pdf) | The introductory presentation |

Complete VeraGrid documentation: [veragrid.readthedocs.io](https://veragrid.readthedocs.io/en/latest/)

## Repository contents

| Path | Content |
|---|---|
| [system/](system) | The two VeraGrid cases: `RMS_GFMload_case.veragrid`, the starting point of the session, and `complete_RMS_GFMload_case.veragrid` |
| [vgblocks/](vgblocks) | The two blocks imported during the session, as `.vgblock` archives |
| [emt/](emt) | Optional: the island as an electromagnetic-transient (EMT) case, with reference results |
| [scripting/](scripting) | An example for the VeraGrid **Scripting** tab: giving a device its model with Python |
| [GFM_load_system_RMS.py](GFM_load_system_RMS.py) | The same studies run through the VeraGrid Python API |
| [docs/](docs) | Reference pages |
| [pics/](pics) | Figures of the guides |

Download the repository as a ZIP file, or clone it, and keep its folder structure: the guides and the script refer to the files by their relative path.

---

## How to run VeraGrid

**Requirements**

* [Download Python](https://www.python.org/downloads/) 3.10–3.14 (3.14 recommended)
* Alternatively, get a Python distribution with all packages installed from [eroots.tech/software](https://www.eroots.tech/veragrid-download)

**Software installation**

```shell
pip3 install veragrid
```

<!-- TODO: state the minimum VeraGrid version. The session needs the import of .vgblock archives (File → Import data → Symbolic blocks...). -->

If VeraGrid is already installed, update it before the session:

```shell
pip3 install --upgrade veragrid
```

**Execution with the user interface**

From the terminal, run `veragrid` to launch the graphical user interface.

To launch the user interface from a script:

```python
from VeraGrid.ExecuteVeraGrid import runVeraGrid

runVeraGrid()
```

or in a single line:

```shell
python3 -c "from VeraGrid.ExecuteVeraGrid import runVeraGrid;runVeraGrid()"
```

---

## Run the case without the user interface

[GFM_load_system_RMS.py](GFM_load_system_RMS.py) opens `system/complete_RMS_GFMload_case.veragrid`, solves the power flow, runs the RMS simulation and saves an overview plot in `GFM_load_system_plots/`. It then prints the modes of the RMS small-signal study at `2.95 s`, with the state that participates most in each one, and repeats study and simulation with the `pll_kp` event of Step 10 of the practical session.

```shell
python3 GFM_load_system_RMS.py
```

The settings are at the top of its `main` function: simulated time, time step, assessment time and which studies to run.

## About the model

The grid-forming-load system was created within Task T4.3 of the GridForLoads project, as the RMS reduction of a complete electromagnetic-transient model of the same project. It is intended for demonstrations and controller-level analysis; switching, transformer inrush and black start are outside its scope. A reduced EMT case of the same island is given in [emt/](emt) for those who want to try the EMT simulation.
