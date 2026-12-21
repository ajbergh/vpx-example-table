# Credits and asset permissions — Engineering Lab

All source data and embedded assets in `fixtures/engineering-lab/src/table` are original generated or authored fixture content created specifically for the `ajbergh/vpx-example-table` pipeline rehearsals.

| Asset or domain | Author / Source | License or written permission | Required attribution | Restrictions |
| --- | --- | --- | --- | --- |
| Table layout, geometry, materials, and standalone VBScript (`v0.1.0`) | `ajbergh/vpx-example-table` contributors; generated cleanly with VPXTool `0.40.6` and pinned `vpx-mcp` (`e0ff076e54c899fc4c819fd2a02f6cd3fdf1a3f3`) | Repository original fixture (`CC0-1.0` / MIT-compatible project test fixture) | Attribution to `ajbergh/vpx-example-table` contributors | None for test/pipeline reuse; no gameplay certification implied |
| `PlayfieldLabGrid` (`images/PlayfieldLabGrid.png`, 256x512 RGB PNG) | Deterministically generated via Python standard library (`zlib` + `struct`) | Original generated asset (`ajbergh/vpx-example-table`) | Generated blueprint grid (`PlayfieldLabGrid`) | None |
| Generated sound effects (`fx_flipper`, `fx_bumper`, `fx_slingshot`, `fx_target`, `fx_spinner`, `fx_drain`, `fx_launch`; 22050 Hz 16-bit mono PCM WAV) | Deterministically synthesized via Python standard library (`math` + `wave`) | Original generated assets (`ajbergh/vpx-example-table`) | Synthesized PCM waveforms (`fx_*`) | None |

## Excluded content verification

- **Commercial games:** None.
- **Copied third-party tables, artwork, meshes, or audio:** None.
- **ROMs / NVRAM / PinMAME / external cabinet configs:** None.
