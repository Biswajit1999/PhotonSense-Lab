# Experimental record and gates
## E01 — simulated optics and ranging
Run simulate.py. Check MTF at zero frequency is one, simulated range standard deviation agrees with c sigma_t/2 within sampling uncertainty, and figure labels identify simulation. Repeat with five seeds. Report RMSE and bias.
## E02 — camera geometry
Use a flat printed checkerboard with 9×6 inner corners (not squares); measure actual square pitch. Use diffuse illumination, fixed focus, varied tilts, positions and distances. Keep at least 10 accepted training and 3 holdout frames; preferably 15–25 training and 5 holdout. Avoid duplicate poses. Report calibration RMS, holdout pose-fit RMS, rejected frames, sensor mode, lens and focus. Verify metric scale using a separate known object. If RMS is poor, check board flatness and focus, not just model complexity.
## E03 — radiometric characterization
Use an opaque lens cap for darks and a stable diffuse target for flats. Capture paired raw exposures at fixed analog gain, sensor mode and temperature across 8–12 exposure levels. Decode raw with a documented tool, preserve black level and Bayer channel, exclude saturated and defective pixels. For each pair compute mean after bias correction and half the variance of pair differences; fit only the linear region. Report gain and read noise with uncertainty. This analysis is a manual exercise; no DNG decoder or photon-transfer fitting code is included yet.
## E04 — remote sensing
Acquire surface reflectance red/NIR and quality mask. Convert mask to 1 clear/0 invalid; ensure same grid. Apply product-specific scale and offset. Run raster.py. Compare a hand-calculated sample and report cloud coverage and acquisition dates. Avoid false RGB NDVI.
## E05 — LiDAR point clouds
Download a small public 3DEP LAS/LAZ tile; crop a flat roof or pavement patch with PDAL/QGIS before processing. Verify horizontal and vertical units, datum and point classification. Run pointcloud.py; compare orthogonal residuals across patches. Absolute accuracy needs surveyed control points. No active LiDAR experiment.
## E06 — capstone
Preregister scene-level train/test split, synthetic injection grid, PSF/noise model, matched false-positive threshold, metrics and baselines. Compare methods with confidence intervals and document null results. Paper skeleton: introduction, related work, instrument/data, methods, experiments, results, limitations, data/code availability, author contributions, AI assistance. No paper claims until validated.
## Lab notebook
Date | experiment | hypothesis | hardware/product IDs | raw checksums | code commit | settings | calibration | uncertainty | results | failures | next action.
