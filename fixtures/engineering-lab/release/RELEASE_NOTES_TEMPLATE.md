# Release Notes Template

Use `vpx-mcp` / `.github/workflows/release.yml` (`vpx-table-release.yml`) to generate `RELEASE_NOTES.md` and `release-manifest.json` from verified build, compatibility, deployment, and manual-evidence inputs.

- **Release tag**: `v<X.Y.Z>`
- **Merged commit (`main`)**: `<40-character SHA>`
- **Candidate VPX SHA-256**: `<64-character SHA-256>`
- **Extracted tree SHA-256**: `<64-character SHA-256>`
- **Target profile**: `<e.g. 10.9, windows-7328>`
- **Rights & credits**: See `CREDITS.md` and `release/table-release.json`
- **Dependencies**: Listed in `release/table-release.json`
- **Manual test sign-off**: See `PLAYTEST.md` and `manual_evidence` in `release/table-release.json`
- **Known limitations**: Listed in `release/table-release.json`
- **Rollback**: Never reuse tags; revert on `main` and release a new patch version.
