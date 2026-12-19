# VPX example table

A minimal, generated VPX 10.72 structure for testing the GitHub contribution pipeline. The fixture contains no gameplay, artwork, ROM, or cabinet dependencies. It was created with VPXTool 0.40.6 using `new` and `extract`. A successful build verifies the pipeline only.

[Local roadmap](ROADMAP.md) · [Contribution guide](CONTRIBUTING.md) · [Shared plan](https://github.com/ajbergh/vpx-mcp/blob/f0164a9054da50a1fd993ff2a5dd9dfb438d8f65/docs/GITHUB_PIPELINE.md) · [VPX MCP](https://github.com/ajbergh/vpx-mcp)

## First build on Windows

Use Python 3.11+ and [VPXTool 0.40.6](https://github.com/francisdb/vpxtool/releases/tag/v0.40.6). Run from the checkout root. Adjust the absolute tool path for your machine.

```powershell
$tool = 'D:\VPinballX-10.9.0\vpxtool.exe'
python scripts/pipeline.py validate
python scripts/pipeline.py build --vpxtool $tool
python scripts/pipeline.py check
```

The build writes a new candidate and `build/provenance.json`. Move the previous build directory outside the checkout before rebuilding. The check compares local fingerprints. For review, always build from a clean checkout. No table script is executed.

## Reading a pull request

A metadata-only result means there is no source to build. A source build must assemble and verify the candidate. Review changes against the exact base, inspect unexplained differences and record manual tests separately. A successful structural check alone cannot establish gameplay or permission to distribute.

Try a first contribution by changing only `table_blurb` in `src/table/info.json`. Rebuild from a clean checkout and compare it with the base. Keep the fixture independent of commercial tables.
