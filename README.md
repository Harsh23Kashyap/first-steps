# First Steps

An interactive fieldbook accompanying *Better Algorithms for Constructing Minimum Cost Markov Chains and AIFV Codes* by Mordecai J. Golin, Reza Hosseini Dolatabadi and Arian Zamani, expanded arXiv:2405.06831v1 / ISIT 2024.

The application compares exact steady-state and finite-horizon choices in 54 authored generic Markov-chain families. It replays the paper's general Algorithm 1, exposes all 27 fixed candidate chains in a selected family, and exports exact case records and filtered CSVs. It does not implement a full AIFV code-tree constructor or measure compression performance.

Website: https://harsh23kashyap.github.io/first-steps/

Open context 801 for the largest total-regret case in the frozen cohort, then switch its horizon from 4 to 32 to see a tie. The complete census includes all 1,296 contexts, with outcomes and denominators in FINDINGS.md. Algorithm replay shows every saved intersection step from any of 27 initial action tuples in the current family.

## Reproduce and inspect

Python 3.12 or later is sufficient; only the standard library is required.

```sh
python3 code/check_study.py
python3 code/run_study.py
python3 code/check_constant_controls.py
python3 build.py
python3 -m http.server 8000 --directory website
```

The checker reads results/study.json.gz when uncompressed results/study.json is absent. The runner writes an uncompressed scientific output after verifying the prospective seal. To compare a replay, hash that file and compare with the uncompressed raw hash in analysis/validation.json. The gzip file's hash describes different bytes. Lossless decompression reproduces the entire saved raw output; it does not remove any cases, paths or trajectories.

The website initially verifies a 653,223-byte index, then fetches and SHA-256-checks only the selected family derivative (about 385 KB to 1.05 MB). It replays saved exact results. Browser arithmetic is limited to decimal display, chart scaling and filtering. The raw input, protocol, complete scientific output, index and family derivatives each have distinct evidence hashes. A selected export includes the complete selected family and context, and has its own whole-file hash.

The original local study used Python 3.14.7 on macOS. A local replay is not a fresh-environment reproduction. Hosted validation uses Python 3.12. Read PROTOCOL.md for the pre-scoring cohort and endpoints, SOURCES.md for reading and implementation scope, QUALITY.md for observed QA and remaining manual gaps, and NOTICE.md for attribution.
