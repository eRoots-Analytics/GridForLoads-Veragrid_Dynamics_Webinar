# Blocks as `.vgblock` archives

A `.vgblock` file is a user block exported from the VeraGrid Dynamic Editor: ports, parameters, equations, initialization and, for a composite block, its inner diagram.

**To import one:** **File → Import data → Symbolic blocks...** → **Browse...** → **Import**. The block then appears in the editor Library under **Templates → User templates**.

| Archive | Block | Used for |
|---|---|---|
| `RMS_PLL_block.vgblock` | `RMS PLL` | The PLL that lets `GFM Load` measure the external grid (Step 5 of the [practical session](../RMS_GFM_load_practical_session.md)). The same block is the PLL of the RES and of the load terminal |
| `RMS_synchronization_breaker.vgblock` | `RMS breaker switch` | The electrical model of `Switch` (Step 4) |

Ports and parameters of both blocks, and of every other block of the case, are in the [block reference](../docs/block_reference.md). The other blocks are not supplied as archives: they are already inside the two cases of [system/](../system), and Section 17.1 of the practical session shows how to export them.
