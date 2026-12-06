# Scientific reproduction (Python)

## Full original R6R8 release

The byte-identical, previously approved archive `R6R8_PUBLIC_REPRODUCIBILITY_LICENSE_CORRECTED_V04R2_20260922.zip` contains the original folder structure, code, derived reference/replay files, source hashes, QA, figures and all scoped licence/attribution notices. SHA-256: `4017d7a3107832ef20deb54041dbc9663e73f3c774818e9c8978ff9264799e18`.

Extract it, install `requirements-core.txt` inside the archive, then run the documented `core_replay_v28/run_all.py` entry point for derived-input replay. Follow `r6r8_current/README_REPLAY.md` for the source-based Dingle and SlimPark replay. Full source files are not redistributed. Obtain the exact source and confirm the hashes in `../data_manifest/SOURCE_LOCKS.csv`. The two source-specific scripts require the corresponding `reference/derived` directory from the extracted approved archive (use `--reference-dir`); the standalone readable copies in this repository do not duplicate those tables. The archived core replay scripts visible under `core_replay_v28/` likewise require the extracted original tree. Run them there, not in the source-only mirror. The complete original archive is the scientific authority.

## Reproduce the HTML companion example

From the repository root:

```bash
python -m pip install numpy
python reproducibility/browser_replay.py docs/example.csv --minutes 60 --grid 5x5 --threshold 5
```

Expected example: 14.17763157894738% transferred loss, 3.6635523219465393% local floor, 10.51407925700084 percentage points selection excess, 98.71936758893281% exact same-budget percentile. The input is synthetic, not a research site. Run `python qa/test_browser_parity.py` with Node and NumPy for cross-language numerical checks. For UI checks install Playwright and Chromium, then run `python qa/test_browser_ui.py`. The browser has no server or Python dependency.

The exact author-original Python core and the replay script mirrors were extracted from the approved archive unchanged. The new wrapper and HTML are a bounded companion implementing the archived four-label rules, not a new empirical release. See the root `LICENSES.md` for scoped licences.
