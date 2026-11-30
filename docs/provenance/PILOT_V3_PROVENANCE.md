# Provenance of the frozen pilot run (`pilot-haiku-v3`)

Recorded 2026-11-30. The v3 data are frozen and read-only (since 2026-11-28).

## Code
- v3 was produced from a local working copy **before the repository had git history for that code**. Its exact
  pre-git state cannot be recovered as a commit.
- **The first commit containing that code is `45372932296d6667c25f70379d609e370bb74be8`** ("Pilot v3, Stage 2 design
  and labeling tool", 2026-11-28). Cite this commit as the pilot implementation.
- **Reproduction check (2026-11-30, offline, no API calls):** all 5,076 rows of `behavior.jsonl` were regraded with the
  graders on branch `q1-readiness-discovery-v2`, and 0 verdicts changed. `mtm import-run` repeats this check and
  refuses a source that does not reproduce.

## Data archive
- Archive: `archive/pilot-haiku-v3-frozen-20261128.tar.gz` (kept outside git; the run data are gitignored)
- SHA-256 of the archive: `237307e1cb3dc0ac9c45a62b613512572ee06cd9f7bc611dbbebbbf47ad98773`
- Per-file hashes: `archive/pilot-haiku-v3-20261128.sha256` (16 files)
- Model: Claude Haiku 5.5 at low effort, used as both agent and compactor. Temperature cannot be set, so this is a
  limitation.

## Still to do (author)
- [ ] Deposit the archive with a DOI (Zenodo or OSF), with this file, the per-file hashes and the commit above.
- [ ] Add the DOI to the paper's data statement and to `README.md`.
- [ ] Record the deposit date here.
