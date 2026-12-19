# Reference acceptance scenarios

Use the [shared GT backlog](https://github.com/ajbergh/vpx-mcp/blob/f0164a9054da50a1fd993ff2a5dd9dfb438d8f65/docs/GITHUB_PIPELINE.md) for definitions. [MCP PR #11](https://github.com/ajbergh/vpx-mcp/pull/11) records the initial decisions. Track local acceptance here with commit IDs, workflow URLs and fixture versions. A checked item means a file or local behavior exists. Hosted checks and playtests need separate evidence.

## Reference fixture

- [x] GT-14 — Commit only the ten extracted files of a VPXTool 0.40.6 generated blank table. No game or vendor assets.
- [x] GT-02–03 — Local receipt compares source, manifest and candidate hashes. Verify drift with a valid metadata edit and malformed JSON.
- [ ] GT-04 — Reproduce the added eight-byte CustomInfoTags stream and inspect repeated round trips before classifying it.
- [ ] GT-05–07 — Automate no-clobber, stale build, invalid source, missing file and wrong-tool cases on clean runners. Record MCP inventory and revision.

## Integration rehearsals

1. **GT-15–20** — Run a metadata-only PR changing table_blurb. Compare two clean builds, report the exact intended change and provide a checksum-bound candidate after permission review.
2. **GT-22–27** — Add original, isolated lighting and physics fixtures in separate reviews. Introduce an unintended physics edit in a lighting save. Require the selective import to exclude it.
3. **GT-28–32** — From one base create three independent contributions covering physics, GI and a synthetic script change. Exercise conflicting scalar values and wrong-base refusal. Verify the combined candidate independently.
4. **GT-21, GT-33–34** — Rehearse a tagged release with credits, compatibility, manual results and rollback. Keep the minimal fixture as a separate baseline. Gameplay requires a separately reviewed playable fixture.

## Maintenance

Keep build scripts and workflow edits synchronized by reviewed commits across both repositories. Do not copy example content into a new table by default. Treat unexplained round-trip differences as open findings.
