# PS-05: geometry-conditioned reconstruction

Frozen leave-one-patch-out comparison across the three already examined Autzen 2023 patches. For each target and each PS-04 exclusion buffer, obtain five features only from available training points: nearest distance, 64th-neighbor distance, mean unit-vector imbalance, local plane residual RMS, and outside-hull indicator. Log-transform distances and roughness. Fit weighted ridge regression (penalty 0.1, unpenalized intercept) of each fixed model's squared out-of-fold residual using the other two patches; each training patch has equal total weight. Standardize features on training patches only, clip at ±5, select minimum predicted loss. Compare all five PS-04 fixed models, training-global best model and equal-weight mean. No withheld elevation enters selector fitting or inference. All repeated buffer cases use the same observed returns. Patch separation is not acquisition-level independence; prior inspection prevents confirmatory claim.

Prior work already evaluates density, terrain and interpolation and uses error prediction trees: https://www.sciencedirect.com/science/article/pii/S0098300408002537 ; https://www.sciencedirect.com/science/article/pii/S0169555X22003415 . This experiment tests one specific selector, not a claim that geometry-aware selection is new.

Run: `python geometry_selector.py --out ps05_result.json`. No result assumed before execution.

## Executed results

The geometry selector beats the retrospective best individual fixed comparator at 1 and 2 m by 1.05% and 2.74%, but loses at 0 and 4 m. The equal-weight ensemble is strongest at 4 m (0.353537 m against 0.413893 m best fixed; 14.58% lower). The 61,500 target-buffer combinations reuse 15,375 unique returns from three patches of one acquisition. No independent acquisition validation. Prioritize frozen ensemble replication, not a universal superiority claim.

[Execution](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48855924305) · [Full result](../results/ps05_result.json)
