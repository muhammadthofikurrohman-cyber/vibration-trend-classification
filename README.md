# Vibration Trend Classification and Onset Estimation

Entry for make.fun's "Vibration Trend Classification and Onset Estimation" bounty ($20 in USDC). `main.py` (Python 3.13, stdlib only) reads `{"timestamps": [...], "values": [...]}` per `.in` file in `MAKEFUN_INPUT_DIR` and writes `{"label": ..., "onset_time": ...}` per `.out` file in `MAKEFUN_OUTPUT_DIR`, same stem. Labels: `sustained_rise`, `step_stable`, `spike_recovery`, `no_change`, `insufficient_data`.
