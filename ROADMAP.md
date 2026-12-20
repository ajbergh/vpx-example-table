# Reference acceptance scenarios

Use the [shared GT backlog](https://github.com/ajbergh/vpx-mcp/blob/7cb56a745f0fe8da338ddbe8dd270fdab03e4446/docs/GITHUB_PIPELINE.md) for definitions. [MCP PR #11](https://github.com/ajbergh/vpx-mcp/pull/11) records the initial decisions. Track local acceptance here with commit IDs, workflow URLs and fixture versions. A checked item means a file or local behavior exists. Hosted checks and playtests need separate evidence.

## Reference fixture

- [x] GT-14 — Commit only the ten extracted files of a VPXTool 0.40.6 generated blank table. No game or vendor assets.
- [x] GT-02–03 — Local receipt compares source, manifest and candidate hashes. Verify drift with a valid metadata edit and malformed JSON.
- [ ] GT-04 — Reproduce the added eight-byte CustomInfoTags stream and inspect repeated round trips before classifying it.
- [ ] GT-05–07 — Automate no-clobber, stale build, invalid source, missing file and wrong-tool cases on clean runners. Record MCP inventory and revision.

### P4 reference pipeline evidence

- P2 merged as [vpx-mcp PR 21](https://github.com/ajbergh/vpx-mcp/pull/21) at `0a12ab0352c8eb27b233997a117214da40af8977`; P3 merged as [starter PR 1](https://github.com/ajbergh/vpx-table-template/pull/1) at `9fc8c475c4912cda3f1bdd4482bd0e8fae946980`. The caller and starter setup pin these immutable revisions. The trusted P1 engine source is `e0ff076e54c899fc4c819fd2a02f6cd3fdf1a3f3`; VPXTool is 0.40.6. Engine binaries are built and verified per run, not asserted reproducible across machines.
- The original 1072 source and friction `0.075` are preserved for P4a. The separate 1080 source is a byte-for-byte copy except for the version marker, with a 10.8/Windows build 2051 profile; the 1072 project uses 10.9/Windows build 7328. [Reproduction and tester instructions](README.md) require only generated input.
- Local Windows static rehearsal built and checked clean base and candidate copies of each fixture, verified canonical v2 receipts and output hashes, and sanitized both comparisons. It rejected stale source, invalid game data and an incorrect base. Inert sidecar changes altered deployment identity without altering the VPX and exercised new, existing, resolved and unassessed findings; lost COM coverage produced an unassessed, not resolved, finding. No table scripts were executed.
- Review follow-up: the 1080 control is independent of edits to the 1072 project; an isolated one-line P4a friction edit runs the full rehearsal. The rehearsal now verifies that an old deployment identity becomes stale after a sidecar change. A maintainer-controlled external variable can approve explicit scope for exact base/head SHAs; PR text cannot grant scope or publication permission.
- Both generated comparisons returned `incomplete_evidence`. The pinned P1 comparison hardcodes application and preferences roots to `None`, so effective-script coverage for the Windows profile stays incomplete; P2's candidate gate consequently cannot produce an allowed package even with authorization. A reviewed upstream engine/workflow change and new immutable pin are required; do not bypass the gate. P2's advisory CI can pass without asserting completeness. The current repository has no candidate-policy variable and no main branch protection. An owner must configure required checks, protect workflow/policy changes and decide artifact rights outside PR-controlled files. No settings were changed.
- The pinned P2 policy tests passed locally, including an allow/deny/fork decision and a checksum-bound **synthetic placeholder** package. This tests packaging logic only; it is not an uploaded, reviewed VPX candidate.
- The pinned P2 workflow does not explicitly reject unhydrated LFS pointers in all assets; local starter validation checks pointers. No LFS content is used by these fixtures.
- [Hosted PR run 50682399213](https://github.com/ajbergh/vpx-example-table/actions/runs/50682399213) passed generated-reference and the actual P2 caller for base `37b20ecf81736ba455fe67ad38b0dfea15c7707c`, head `c312a8aed2a104985d73b89ab8a95691be68ded7`, and distinct merge ref `fc8a6eaef606b08c09ae9cac3261d5aca58bd905`. Its sanitized artifact reported no setting changes, zero new compatibility findings, three unknowns and `incomplete_evidence`; candidate upload was skipped. The head-specific report expires after seven days.
- [Initial push run 50682384048](https://github.com/ajbergh/vpx-example-table/actions/runs/50682384048) passed generated-reference; its table-review was skipped because a newly created branch has no push base. Candidate upload and independent tester download remain unverified until a genuinely `review_ready` result is authorized. No manual player, editor, gameplay or cabinet tests were performed.

## Integration rehearsals

1. **GT-15–20** — Run a metadata-only PR changing table_blurb. Compare two clean builds, report the exact intended change and provide a checksum-bound candidate after permission review.
2. **GT-22–27** — Add original, isolated lighting and physics fixtures in separate reviews. Introduce an unintended physics edit in a lighting save. Require the selective import to exclude it.
3. **GT-28–32** — From one base create three independent contributions covering physics, GI and a synthetic script change. Exercise conflicting scalar values and wrong-base refusal. Verify the combined candidate independently.
4. **GT-21, GT-33–34** — Rehearse a tagged release with credits, compatibility, manual results and rollback. Keep the minimal fixture as a separate baseline. Gameplay requires a separately reviewed playable fixture.

## Planned compatibility work

[CI-01–24 engineering contract](https://github.com/ajbergh/vpx-mcp/blob/7cb56a745f0fe8da338ddbe8dd270fdab03e4446/docs/COMPATIBILITY.md) · [Integration matrix](https://github.com/ajbergh/vpx-mcp/blob/7cb56a745f0fe8da338ddbe8dd270fdab03e4446/docs/GITHUB_PIPELINE.md). P4 uses the pinned Rust engine's v2 receipt; the earlier Python-v1 receipt is rejected.

- [ ] **CI-01–04** — Generate distinct inert embedded, same-stem and folder VBS samples in temporary locations. Verify selection order, shadowing, identical bytes from different sources, missing roots, ambiguity and fallback after removal. A sidecar-only edit must leave the binary hash unchanged and invalidate the linked deployment evidence.
- [ ] **CI-05–08** — Retain 1072 as the baseline for explicit unsupported coverage. Add a separate generated or authorized 108x fixture for 10.8.0 build 2051 and 10.9 Beta 2 build 7328. Verify issue boundaries independently on a later build.
- [ ] **CI-09–14** — Pair positive and negative cases for DIP settings, wall intersections, sound overlap, dynamic script references and optional physics. Assert that disabled passes and unsupported layouts cannot claim a clean result.
- [ ] **CI-14, CI-23** — Rehearse new, existing, genuinely resolved and unassessed findings. Shift a line without changing the subject. Confirm renamed or ambiguous objects require review. Record pinned commits from all three repositories.
- [ ] **CI-15–22, CI-24** — Use synthetic local index, VPS, ZIP and script-catalog fixtures. Test privacy, stale cache, wrong-base refusal and copy-only recovery. Do not execute scripts or commit personal snapshots.

## Maintenance

Keep build scripts and workflow edits synchronized by reviewed commits across both repositories. Do not copy example content into a new table by default. Treat unexplained round-trip differences as open findings.
