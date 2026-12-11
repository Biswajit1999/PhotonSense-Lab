# Research question PS-01 — leakage-controlled terrain-adaptive model selection

**Research lead: Biswajit Jana.** AI-assisted development. Exploratory, not a novelty claim.

## Existing work
Terrain-adaptive model selection and spatial cross-validation are established. The following literature must inform a stronger comparison:
- Adaptive terrain-dependent trend surface/spline interpolation: https://www.sciencedirect.com/science/article/pii/S092427161300186X
- DEM interpolation error and spatial autocorrelation: https://www.sciencedirect.com/science/article/pii/S0098300411000252
- LiDAR DEM uncertainty vs roughness and density: https://www.sciencedirect.com/science/article/pii/S2667393222000175
- Nested spatial CV in spatial interpolation: https://search.r-project.org/CRAN/refmans/meteo/html/cv.rfsi.html

Candidate question: can buffered nested spatial selection reduce model-selection regret under terrain heterogeneity, sampling gaps and changing point density, including acquisition-level transfer and uncertainty? This question overlaps existing methods. Novelty is not established.

## Method
For outer holdout block b, fit each fixed comparator using only allowed training points T_b (one-metre buffer removed). Within T_b, perform the same buffered spatial splitting and choose the model minimizing mean inner-block RMSE. Refit only on T_b and evaluate the outer withheld block. All comparators predict identical outer points. Inverse-distance weighting uses 16 nearest neighbors and exponent 2. The other baselines are OLS plane, Huber plane and quadratic trend surface. Report equal-patch mean of pooled outer-point RMSE, rather than treating all spatially correlated samples as independent.

$$m_b^*=\arg\min_m\frac{1}{K_b}\sum_{j=1}^{K_b}\sqrt{\frac{1}{|V_{bj}|}\sum_{i\in V_{bj}}(\hat z_{m,i}-z_i)^2}.$$
Outer test points do not enter the inner model-selection data or outer fits. Model comparisons and protocol were designed after seeing previous patch-level results; this is exploratory.

## Executed pilot
Five Autzen patches, one acquisition. 23,089 ground points, all covered. Equal-patch mean RMSE (m): ordinary plane 0.427602, Huber 0.417750, quadratic 0.415037, IDW16 0.433646, nested selection 0.373124 (10.1% lower than best fixed comparator in this pilot). Not all patches improve. No surveyed reference or external acquisition. The new result is an exploratory performance comparison, not a proof of new methodology.

## Confirmatory pipeline
1. Freeze site/acquisition manifest from independent public LiDAR products and surveyed control where available; split whole acquisitions before model development.
2. Compare IDW, TIN, local polynomial, spline, ordinary/universal kriging and adaptive published baselines; use comparable density and target sets.
3. Predeclare roughness/density/edge strata and spatial block size/buffer sensitivity. Artificial thinning and structured gaps are separate experiments.
4. Evaluate uncertainty intervals and calibration at site/acquisition level, model regret, RMSE/MAE, slope error and compute cost. Preserve null or adverse results.
5. Compare a single frozen adaptive pipeline on independent acquisitions and held-out ground control; avoid tuning on confirmatory sites.
6. Claim a publishable contribution only after demonstrating a gap relative to recent literature and independent replication.

Reproduce with the PhotonSense SQLite database built from artifacts 16496355385 and 16497792234:
    python nested_terrain.py PhotonSense_Research.sqlite --out nested_full.json
