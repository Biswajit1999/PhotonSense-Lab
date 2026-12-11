# Spatially held-out LiDAR model comparison
The initial public Autzen pilot retrieved 5,197 points, 5,060 classified as ground, with a full-patch vertical plane residual RMS of 1.0476027459 US survey feet (approximately 0.3193 m). The full-patch fit is descriptive and not independent validation.

The new experiment compares ordinary least squares plane, Huber iteratively reweighted plane, and quadratic surface using the same 3×3 spatial block holdouts. Each test block is excluded together with a one-metre training buffer. Models fit only training points, use identical test points, and report bias, RMSE, MAE and 95th-percentile absolute residuals in metres. East/north are international feet, vertical NAVD88 heights US survey feet as confirmed by the retrieved compound CRS. Both conversions are explicit, and the dataset checksum and bounds are retained.

The held-out points still come from a single public acquisition, so this measures within-acquisition terrain interpolation prediction, not absolute elevation accuracy. The same patch was previously inspected; this is an exploratory comparison rather than a blinded confirmatory study. Point-level residuals are spatially correlated. No superiority claim is generalizable until replicated across independent acquisitions/terrain types. Do not treat ground classification as perfect.

    python terrain_validation.py --out runs/terrain

Next research gate: preselect independent sites and a comparison protocol without seeing outcomes, then obtain surveyed reference elevation and report spatial block-level uncertainty.
