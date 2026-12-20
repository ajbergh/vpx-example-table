# Contributing

1. Clone the repository using GitHub Desktop **File > Clone Repository**, or Git. Select **Branch > New Branch** from `main` and record the base revision.
2. Follow [Windows setup](README.md#windows-setup-and-local-validation). Keep working VPX copies outside the checkout. Preserve the 1072 baseline for P4a; do not mix physics edits into tooling changes.
3. Make one focused change. For editor work, extract a separately saved copy into staging and compare with the exact base; do not bulk-replace the source. Never execute untrusted table scripts.
4. Run the clean build, receipt check and generated tests described in the README. Review source, sanitized report, coverage gaps and permissions. Missing Git LFS payloads fail local validation; the pinned hosted workflow does not currently hydrate or explicitly reject every pointer-only asset, so do not treat it as an LFS integrity guarantee.
5. In GitHub Desktop, review and commit intended changes, publish the branch and choose **Create Pull Request**. List intended scope tokens (for example `setting:friction`), and record base/head revisions, candidate hash, tool versions, rights and credits. A maintainer can approve scope externally for those exact revisions as described in the README; PR text is not approval. Separate static checks from manual testing and gameplay.
6. Resolve conflicts in source, rebuild from clean roots and review again. Do not run untrusted scripts on a cabinet or publish a release as routine CI.

AI assistance is optional. Do not send private files, ROMs, personal settings or third-party assets to a service without authorization. Review suggested edits and run the same checks.

Generated builds, reports, ROMs, private settings and unauthorized assets must not be committed. Do not enable LFS until storage, hydration, retention and rights are agreed. Keep [CODEOWNERS](.github/CODEOWNERS) current and follow the [credits, distribution and rollback policy](DISTRIBUTION.md).

Maintainers must protect `main`, require review of workflow, CODEOWNERS and policy changes, bind the required `table-review` check to GitHub Actions, and restrict external scope and artifact-policy changes outside PR control. P2's `advisory` result can pass CI while evidence is incomplete. Repository rules must prevent a PR from weakening its own check. Candidate publication is denied by default; do not enable it without rights and explicit approval. Current owner settings and gaps are recorded in the roadmap.
