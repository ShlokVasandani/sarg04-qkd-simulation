# SARG04 QKD simulation

Simulation and analysis code for a SARG04-only quantum key distribution study, by Shlok Vasandani and Prisha Mathur, MPSTME, SVKM's NMIMS, Mumbai. Guide: Prof. Pallavi Mangrulkar.

## Layout

- `sim/sarg_core.js`: the model. Closed-form key rates (ideal one and two photon decoy, practical three-intensity decoy, no decoy) and the full Monte-Carlo simulation with sifting, error sampling, Cascade reconciliation and Toeplitz privacy amplification.
- `sim/exp.js`, `exp2.js`: the experiments behind the results tables.
- `sim/chk.js`, `thr.js`: the published-value checks (secure distance, error thresholds).
- `sim/verify.js`, `verify2.js`, `v1b` to `v1e`: checks of the simulation against the closed-form formulas.
- `sim/ext.js`, `ext2.js`, `zsens.js`: runs up to 3 billion pulses and the sensitivity to the statistical allowance.
- `results/`: the JSON output of each script.
- `model_v3_demo/`: the earlier BB84 and SARG04 model, with a Python version (`qkd_model.py`) and a browser version (`live_sim.html`, open it directly in any browser).
- `paper/`: the paper sections (`.docx`), the table CSVs, and `build/build_doc2.py` that builds the document from `results/`.

## Running

Needs Node.js. From `sim/`:

    node thr.js
    node verify.js

Long runs (`ext.js`, `ext2.js`, `zsens.js`) take several minutes to an hour. `build_doc2.py` needs python-docx and expects the JSON files at the path set in its `S` variable.

## Scope

An educational simulation. It is not a security proof: the decoy allowance is 3 standard deviations, not a composable finite-key bound (see Table 14 in the paper for the cost of a stricter one). Table 1 in the paper compares the model with published theory only, not with experiment.
