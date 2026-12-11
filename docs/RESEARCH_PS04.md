# PS-04: terrain gap sensitivity

Frozen additional spatial exclusion buffers of 0, 1, 2, 4 metres around the same held-out 3×3 spatial blocks in the three previously inspected Autzen 2023 patches. Evaluate ordinary plane, quadratic, IDW64, fixed local plane128 and TIN with local-plane32 fallback on identical test returns. Record per-fold RMSE, nearest-training distance and TIN fallback fractions. Require all test returns and at least 128 training points per fold at each buffer. Equal-patch means are descriptive; the three patches belong to one acquisition. No independent surveyed truth or generalization confidence interval. Float32 browser data preserve measurement values to the export tolerance. No data-dependent choice of buffer or new novelty claim.

Execution: `python spatial_gap_sensitivity.py --out ps04_diagnostics.json`. Results must be obtained from the actual workflow.
