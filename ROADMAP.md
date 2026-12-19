# Reference acceptance scenarios

Use the [shared GT backlog](https://github.com/ajbergh/vpx-mcp/blob/7cb56a745f0fe8da338ddbe8dd270fdab03e4446/docs/GITHUB_PIPELINE.md) for definitions. [MCP PR #11](https://github.com/ajbergh/vpx-mcp/pull/11) records the initial decisions. Track local acceptance here with commit IDs, workflow URLs and fixture versions. A checked item means a file or local behavior exists. Hosted checks and playtests need separate evidence.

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

## Planned compatibility work

[CI-01–24 engineering contract](https://github.com/ajbergh/vpx-mcp/blob/7cb56a745f0fe8da338ddbe8dd270fdab03e4446/docs/COMPATIBILITY.md) · [Integration matrix](https://github.com/ajbergh/vpx-mcp/blob/7cb56a745f0fe8da338ddbe8dd270fdab03e4446/docs/GITHUB_PIPELINE.md). These are pending targets. The current Python receipt verifies local build inputs and output only.

- [ ] **CI-01–04** — Generate distinct inert embedded, same-stem and folder VBS samples in temporary locations. Verify selection order, shadowing, identical bytes from different sources, missing roots, ambiguity and fallback after removal. A sidecar-only edit must leave the binary hash unchanged and invalidate the linked deployment evidence.
- [ ] **CI-05–08** — Retain 1072 as the baseline for explicit unsupported coverage. Add a separate generated or authorized 108x fixture for 10.8.0 build 2051 and 10.9 Beta 2 build 7328. Verify issue boundaries independently on a later build.
- [ ] **CI-09–14** — Pair positive and negative cases for DIP settings, wall intersections, sound overlap, dynamic script references and optional physics. Assert that disabled passes and unsupported layouts cannot claim a clean result.
- [ ] **CI-14, CI-23** — Rehearse new, existing, genuinely resolved and unassessed findings. Shift a line without changing the subject. Confirm renamed or ambiguous objects require review. Record pinned commits from all three repositories.
- [ ] **CI-15–22, CI-24** — Use synthetic local index, VPS, ZIP and script-catalog fixtures. Test privacy, stale cache, wrong-base refusal and copy-only recovery. Do not execute scripts or commit personal snapshots.

## Maintenance

Keep build scripts and workflow edits synchronized by reviewed commits across both repositories. Do not copy example content into a new table by default. Treat unexplained round-trip differences as open findings.
