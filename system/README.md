# Cases

VeraGrid cases of the webinar. Open them with **File → Open** and save your work under another name, so that the originals stay as supplied.

| File | Content | Use |
|---|---|---|
| `RMS_GFMload_case.veragrid` | Static network and most dynamic models. Missing: the model of `Parallel load`, of `island line` and of `Switch`, the external-grid PLL of `GFM Load` and three of the six events | Starting point of the [practical session](../RMS_GFM_load_practical_session.md) |
| `complete_RMS_GFMload_case.veragrid` | Every dynamic model, the signals between devices and two events groups (`sim1`, the sequence, and `mode_excitation`, the experiment of Step 10); ready for the RMS and Small-Signal studies | Reference to check a connection or to catch up; input of [GFM_load_system_RMS.py](../GFM_load_system_RMS.py) |

Both share the same static network: four 20 kV buses, a 4 MVA base, and the data listed in [Section 4 of the practical session](../RMS_GFM_load_practical_session.md#4-static-network-data).
