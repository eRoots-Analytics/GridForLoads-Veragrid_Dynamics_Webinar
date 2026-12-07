# Cases

VeraGrid cases of the webinar. Open them with **File → Open** and save your work under another name, so that the originals stay as supplied.

| File | Content | Use |
|---|---|---|
| `GFM_load_RMS_start.veragrid` | Static network and most dynamic models. Missing: the model of the two lines, of the parallel resistor and of the breaker, and the external-grid PLL of the grid-forming load | Starting point of the [practical session](../RMS_GFM_load_practical_session.md) |
| `GFM_load_RMS_complete.veragrid` | Every dynamic model, the signals between devices and the six events; ready for the RMS and Small-Signal studies | Reference to check a connection or to catch up; input of [GFM_load_system_RMS.py](../GFM_load_system_RMS.py) |

Both share the same static network: four 20 kV buses, a 4 MVA base, and the data listed in [Section 4 of the practical session](../RMS_GFM_load_practical_session.md#4-static-network-data).

If you use the completed case to catch up during the first, undisturbed simulation, deactivate or remove its events in your copy first.
