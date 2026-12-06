# BB84 vs SARG04: physical QKD model (v3)

## Files
- `qkd_model.py`: the full model (Python). Run it and every number in the report is regenerated.
- `live_sim.html`: the same physics in the browser, with sliders and a seeded RNG. Open it directly in any browser.
- `fig_*.png`, `results.json`, `run_output.txt`: outputs of the last run.

## Run
```bash
pip install numpy scipy matplotlib
python qkd_model.py        # ~30-60 s
```

## What the model includes
Weak coherent pulses (Poisson photon number), channel loss, detector efficiency, dark counts,
misalignment; BB84 and SARG04 (key bit = basis); intercept-resend and a true photon-number-splitting
attack (QND counting, photon storage, blocking, optimal unambiguous discrimination); vacuum + weak
decoy states with 3-sigma statistical bounds; Cascade error correction; Toeplitz privacy amplification;
one-time-pad encryption; asymptotic key rate vs distance (GLLP, decoy BB84, SARG04 with and without decoys).

## Validation (literature vs this model)
| Check | Paper | Model |
|---|---|---|
| BB84 one-way threshold | 11.0% | 11.00% |
| SARG04 single-photon threshold | 9.68% | 9.69% |
| SARG04 two-photon threshold | 2.71% | 2.71% |
| BB84 + decoy max distance (GYS) | 141.8 km | 142.2 km |
| SARG04 + decoy max distance (GYS) | 97.2 km | 97.3 km |
| Intercept-resend QBER, BB84 / SARG04 | 25% / 33.3% | 24.9% / 33.2% |

## Headline findings
1. SARG04 limits a PNS eavesdropper: at 25 km, mu = 0.5, no decoys, Eve knows 61% of a BB84 sifted key vs 20% of SARG04's.
2. With decoy states, BB84 wins: ~10x the key rate and 142 km vs 97 km (Fung-Tamaki-Lo 2006).
3. Decoy states expose PNS: the provable single-photon yield collapses and the protocol aborts.
4. The desk-scale pipeline produces identical keys at both ends and encrypts a message; intercept-resend always aborts.

## Honest scope
Asymptotic key-rate curves; simplified (3-sigma) finite-size treatment, not a composable finite-key proof;
conservative SARG04 no-decoy bound of our own construction; individual (not coherent) attacks; desk parameters
are representative, not measured. Our physical rig is a bright classical-laser analogy, not a single-photon system.
