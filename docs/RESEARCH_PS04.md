# PS-04: terrain gap sensitivity

Frozen additional spatial exclusion buffers of 0, 1, 2, 4 metres around the same held-out 3×3 spatial blocks in the three previously inspected Autzen 2023 patches. Evaluate ordinary plane, quadratic, IDW64, fixed local plane128 and TIN with local-plane32 fallback on identical test returns. Record per-fold RMSE, nearest-training distance and TIN fallback fractions. Require all test returns and at least 128 training points per fold at each buffer. Equal-patch means are descriptive; the three patches belong to one acquisition. No independent surveyed truth or generalization confidence interval. Float32 browser data preserve measurement values to the export tolerance. No data-dependent choice of buffer or new novelty claim.

Execution: `python spatial_gap_sensitivity.py --out ps04_diagnostics.json`. Results must be obtained from the actual workflow.

## Executed results

Equal-patch RMSE winners at 0, 1, 2, 4 m: local plane-128 (0.192929 m), TIN + fallback (0.222166 m), local plane-128 (0.293634 m), IDW-64 (0.413893 m). The 4 m difference from local plane-128 is just 0.000565 m, not evidence of meaningful superiority. All 15,375 measured returns are included; one acquisition only. Mean TIN fallback fraction increases from 26.87% to 39.62%.

[Verified execution](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48851993045) · [Archived summary](../results/ps04_summary.json).
