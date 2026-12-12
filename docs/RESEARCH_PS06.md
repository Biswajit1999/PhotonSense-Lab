# PS-06 — Lake Tahoe independent acquisition transfer

Source: Lake Tahoe Basin LiDAR, collected by Watershed Sciences Inc. for TRPA and partners, 11–24 August 2010, distributed by OpenTopography, https://doi.org/10.5069/G9PN93H2 . Metadata and bulk access: https://portal.opentopography.org/lidarDataset?opentopoID=OTLAS.032011.26910.1 . Published horizontal EPSG:26910, vertical EPSG:5703, metres. TRPA data are described as public domain. Acknowledge OpenTopography and source.

Freeze before accessing elevations: anonymous bulk catalog TAHOE/; choose LAS/LAZ objects <=150 MB at floor(0.2,0.5,0.8 times N-1) of lexicographic order. Three 30.48 m square central patches, class 2, 300–25000 points, 128 training points minimum per fold. No replacements. Metadata supplies missing legacy CRS; reject conflicts. Save catalog, selected keys, original file hashes, exact subset points and residual arrays. Delete temporary full tiles after extraction; original URLs remain reproducible.

Use PS-04 five fixed models and PS-05 equal-weight ensemble; add median ensemble, average of IDW64 and local plane128, and average of those two plus TIN fallback, all fixed in advance. Same nine spatial blocks, 0/1/2/4 m buffers, no target elevation for prediction. Primary contrast at 4 m: original equal mean vs fixed local plane128 and retrospective best fixed. Report all buffers and alternatives. No method selection or tuning based on Tahoe. One external acquisition is useful but not enough for acquisition-level uncertainty. Difference from Autzen COPC sampling noted; no claims of absolute surveyed accuracy or novelty.

Execution: `python tahoe_replication.py --out runs/tahoe`. Report and PNG plots retained as workflow artifacts, including failures.

## Executed outcome

All three frozen Lake Tahoe tiles passed; 7,290 class-2 returns from 242,232,392 downloaded bytes. At 4 m, equal-weight mean RMSE 0.77134266 m vs local plane128 0.58093800 m (+32.7754%) and TIN fallback 0.57189937 m (+34.8738%). Paired mean-minus-local128 RMSE differences +0.18205157, +0.16789945, +0.22126297 m. Median ensemble 0.56974666 m is 0.00215271 m (0.3764%) below TIN in the equal-patch mean, with mixed paired results; no superiority established. Original ensemble improvement fails replication. One external acquisition, not independent surveying truth. Embedded horizontal EPSG:26910; no embedded vertical CRS in these three tiles, so published NAVD88 metre metadata supplies vertical provenance. No failed tiles or substitutions. All stored point and residual NPZ hashes verified and all patch-buffer-model RMSE values independently recalculated.

[Run](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48985008296) · [Original artifact](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48985008296/artifacts/16621176918) · [Verified aggregate](../results/ps06_summary.json).

Exact original report SHA-256: `9fee1761a698deed56847f1cec3fb3bcf7a51f540a586589815c9953e7f3a245`. Downloaded artifact SHA-256: `181d6bb58cb993924499ecc1c3754459c7797fd533df395fd036bab01339bbe2`. The archival-only workflow retrieves the original report without re-running the science.

The [exact original report](../results/ps06_original_report.json) is now permanently archived byte-for-byte. The Git blob SHA-1 `601049a95dbdf17748766f4f9e832d897ce37cc5` matches the independently downloaded report, and SHA-256 is `9fee1761a698deed56847f1cec3fb3bcf7a51f540a586589815c9953e7f3a245`. Archival-only run: https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48991970400 . No science rerun.
