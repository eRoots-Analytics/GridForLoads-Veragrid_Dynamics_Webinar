![VeraGrid_banner.png](pics/VeraGrid_banner.png)

# GridForLoads – VeraGrid Dynamics Webinar

Here you will find the information and files of the hands-on webinar on the VeraGrid **Dynamic Editor**, given within the European GridForLoads project.

We use a system of that project, an island formed by a **grid-forming load**, to show how dynamic models are built, connected, simulated and inspected in VeraGrid, our open-source software:

- assigning ready-made RMS templates and building models block by block;
- importing and exporting user blocks as `.vgblock` archives;
- reading a block through its properties: parameters, equations and initialization;
- passing signals between devices;
- creating events, running RMS simulations and plotting the results.

<!-- TODO: add the official GridForLoads funding acknowledgement and logos here. -->

## Start here

| Document | Content |
|---|---|
| [Practical session](RMS_GFM_load_practical_session.md) | The step-by-step guide followed during the webinar |
| [Dynamic Editor quick reference](docs/dynamic_editor_quick_reference.md) | Where each feature is, in one page |
| [Block reference and wiring tables](docs/block_reference.md) | Ports, parameters and connections of every block of the case |
| [Slides](SLIDES_GridForLoads_VeraGrid_dynamics.pdf) | The introductory presentation |

Complete VeraGrid documentation: [veragrid.readthedocs.io](https://veragrid.readthedocs.io/en/latest/)

## Repository contents

| Path | Content |
|---|---|
| [system/](system) | The two VeraGrid cases: the starting point of the session and the completed case |
| [vgblocks/](vgblocks) | The GridForLoads dynamic blocks as `.vgblock` archives |
| [scripting/](scripting) | The script used inside the VeraGrid **Scripting** tab during the session |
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

[GFM_load_system_RMS.py](GFM_load_system_RMS.py) opens `system/GFM_load_RMS_complete.veragrid`, solves the power flow, runs the RMS simulation, saves an overview plot in `GFM_load_system_plots/` and prints the modes of the RMS small-signal study.

```shell
python3 GFM_load_system_RMS.py
```

The settings are at the top of its `main` function: simulated time, time step and whether to run the small-signal study.

## About the model

The grid-forming-load system was created within Task T4.3 of the GridForLoads project, as the RMS reduction of a complete electromagnetic-transient model of the same project. It is intended for demonstrations and controller-level analysis; switching, transformer inrush and black start are outside its scope.
