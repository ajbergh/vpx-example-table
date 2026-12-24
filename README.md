# VPX example table

Three generated/original VPXTool fixtures exercise the contribution and release pipeline without commercial content, ROMs, or cabinet data:

1. Minimal [1072 baseline](src/table) (retains the `P4a` `0.120` friction demonstration edit; not playable).
2. Isolated [1080 structural fixture](fixtures/generated-1080) (retains the `0.075` friction control; not playable).
3. Separate original [Engineering Lab fixture](fixtures/engineering-lab) (`P7` — buildable original 1072 playfield with flippers, bumpers, slingshots, ramp, kickers, targets, spinner, gates, GI, inserts, flashers, synthesized PCM WAVs, generated playfield PNG, and standalone VBScript). **Not yet manually playtested; playability is not claimed until tested** using [its gameplay checklist](fixtures/engineering-lab/PLAYTEST.md).

[Roadmap and evidence](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Distribution policy](DISTRIBUTION.md) · [Engineering Lab](fixtures/engineering-lab/README.md) · [Demo branches plan](fixtures/engineering-lab/DEMO_BRANCHES.md) · [Shared pipeline](https://github.com/ajbergh/vpx-mcp/blob/0a12ab0352c8eb27b233997a117214da40af8977/docs/COMMUNITY_PIPELINE.md)

## Windows setup and local validation

Install Git, Python 3.11+, Rust/Cargo 1.100.1, and the Microsoft C++ build tools. From a clean clone, run:

```powershell
.\scripts\setup.ps1
python scripts\pipeline.py validate
python scripts\pipeline.py build
python scripts\pipeline.py check
python -m unittest discover -s tests -v
python tests\reference_pipeline.py
```

Setup uses the reviewed starter and P2 pins to build the trusted P1 engine and verify its embedded VPXTool. Build and check use that same engine; they do not execute table scripts. Move an existing `build` directory outside the checkout before rebuilding. A Python-v1 or MCP-v1 receipt is not accepted as a canonical v2 receipt: preserve the old build and rebuild. Run `reference_pipeline.py` in disposable temporary directories to build both layouts independently, verify receipts, sanitize reports and exercise negative controls.

The primary project targets VPX 10.9, Windows player build 7328. The 1080 fixture targets VPX 10.8, Windows player build 2051; its profile is explicitly supplied by the rehearsal, not inferred from the layout. Structural and static compatibility checks are **not** editor, player or gameplay tests.

## Reviewed Windows editor save

The local pipeline wraps the pinned engine's embedded `--editor-import` CLI.
Setup does not install a separate VPXTool. Use an explicit project for root,
Lab or 1080 work; the default is the repository root.

```powershell
python scripts/pipeline.py prepare-editor `
  --project fixtures/engineering-lab `
  --working-copy "$env:TEMP\vpx-editor-$([guid]::NewGuid())" `
  --target 10.9 --profile-id windows-7328 --player-build 7328 --platform windows `
  --json "$env:TEMP\engineering-lab-working-copy.json"
```

Open the reported `editor-copy.vpx` only in a human-operated VPX Editor, save a
separate copy, close the editor, then preview and export:

```powershell
python scripts/pipeline.py plan-editor `
  --project fixtures/engineering-lab --working-copy <working-copy-dir> `
  --edited <saved-editor-copy.vpx> --scope subsystem:lighting `
  --profile-id windows-7328 --player-build 7328 --platform windows `
  --json <plan-report.json>
python scripts/pipeline.py export-editor `
  --project fixtures/engineering-lab --working-copy <working-copy-dir> `
  --edited <saved-editor-copy.vpx> --scope subsystem:lighting `
  --description "Reviewed Engineering Lab lighting import" `
  --out <changeset.json> --json <selection-report.json>
```

Apply requires explicit opt-in and a fresh no-clobber destination:

```powershell
$env:VPX_ENABLE_WRITES='1'
python scripts/pipeline.py apply-editor `
  --project fixtures/engineering-lab --working-copy <working-copy-dir> `
  --changeset <changeset.json> --expected-import-id <import-id> `
  --output-vpx <fresh-candidate.vpx> --candidate-source <fresh-source-dir> `
  --state-dir <transaction-dir> --json <apply-report.json>
Remove-Item Env:\VPX_ENABLE_WRITES
python scripts/pipeline.py verify-editor `
  --project fixtures/engineering-lab --working-copy <working-copy-dir> `
  --changeset <changeset.json> --candidate-vpx <fresh-candidate.vpx> `
  --candidate-source <fresh-source-dir> --json <verify-report.json>
python scripts/pipeline.py review --project fixtures/engineering-lab
```

This flow does not execute table scripts or claim a real VPX Editor save,
gameplay result or candidate authorization. Keep private working copies and
reports outside the repository.

## Reproduce the 1080 source

The original 1072 was generated with VPXTool 0.40.6 `new` followed by `extract`. The separate 1080 source follows the upstream generated-fixture rehearsal: copy the ten extracted files at baseline commit `37b20ecf81736ba455fe67ad38b0dfea15c7707c` and replace only `version.txt` with the ASCII bytes `1080` (no newline). In a fresh checkout, preserve any existing 1080 source elsewhere before recreating it:

```powershell
if (Test-Path -LiteralPath 'fixtures\generated-1080\src\table') {
  throw 'Destination already exists; preserve it before recreating the fixture.'
}
$stage = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $stage | Out-Null
try {
  $archive = Join-Path $stage 'baseline.zip'
  git archive --format=zip --output $archive 37b20ecf81736ba455fe67ad38b0dfea15c7707c src\table
  if ($LASTEXITCODE -ne 0) { throw 'Baseline commit unavailable; fetch it from origin first.' }
  Expand-Archive -LiteralPath $archive -DestinationPath $stage
  Copy-Item -Recurse (Join-Path $stage 'src\table') fixtures\generated-1080\src\table
  [System.IO.File]::WriteAllText(
    (Join-Path $PWD 'fixtures\generated-1080\src\table\version.txt'),
    '1080', [System.Text.UTF8Encoding]::new($false))
} finally {
  Remove-Item -LiteralPath $stage -Recurse -Force
}
python tests\reference_pipeline.py
```

The destination must not already exist. The tracked 1080 manifest identifies its target and output. The rehearsal independently checks the 1080 marker and friction control, and builds both revisions of both fixtures; it permits an intentional 1072 source edit.

## Reviewing and obtaining a candidate

The pinned reusable workflow independently checks out the event base and head and uploads a sanitized `vpx-table-review-<head SHA>` report for seven days. It records the merge ref separately. New-branch push events have no base and are skipped; the pull-request event performs the actual base/head review. Advisory CI may succeed with `incomplete_evidence`; inspect the outcome and unknowns rather than interpreting success as full coverage.

List intended scope tokens in the PR body, such as `setting:friction`. This is a contributor claim, **not approval or artifact authorization**. After review, an authorized maintainer may set the external repository variable `VPX_TABLE_APPROVED_SCOPE` to JSON with the exact base and head commit SHAs and approved tokens:

```json
{"base_sha":"<40-character-base-sha>","head_sha":"<40-character-head-sha>","scope":["setting:friction"]}
```

Replace both placeholders with the actual lowercase SHAs. Restrict changes to this variable through repository administration; never derive approval from PR-controlled files or text. Rerun the workflow after changing it. The approved scope applies only when both event revisions match; missing or stale approval applies no scope and leaves changes classified as drift. Malformed approvals fail. Update or remove the variable after revisions change. Scope approval is separate from candidate-artifact authorization.

Candidate upload defaults to **deny**. An administrator may authorize it outside the PR only after reviewing rights and protections. Even with authorization, P2 uploads `vpx-table-candidate-<head SHA>` only for a non-fork `review_ready` result, retained for three days. The present generated fixture reports incomplete evidence, so no candidate is available from that outcome; do not bypass the gate or substitute a local build for the reviewed artifact.

When an allowed package exists, a second tester can open the exact Actions run, download `vpx-table-candidate-<head SHA>`, extract it to an isolated directory and verify `SHA256SUMS.txt`, for example:

```powershell
Get-Content SHA256SUMS.txt | ForEach-Object {
  $hash, $name = $_ -split '  ', 2
  if ((Get-FileHash -LiteralPath $name -Algorithm SHA256).Hash -ne $hash) {
    throw "Checksum mismatch: $name"
  }
}
```

Compare the candidate hash and head revision with the review report; record the exact digest, player build, observations and any manual testing separately. Never execute a table script or run a player as part of routine CI. The blank fixtures have no meaningful gameplay to test.
