# PS-06 — Lake Tahoe independent acquisition transfer

Source: Lake Tahoe Basin LiDAR, collected by Watershed Sciences Inc. for TRPA and partners, 11–24 August 2010, distributed by OpenTopography, https://doi.org/10.5069/G9PN93H2 . Metadata and bulk access: https://portal.opentopography.org/lidarDataset?opentopoID=OTLAS.032011.26910.1 . Published horizontal EPSG:26910, vertical EPSG:5703, metres. TRPA data are described as public domain. Acknowledge OpenTopography and source.

Freeze before accessing elevations: anonymous bulk catalog TAHOE/; choose LAS/LAZ objects <=150 MB at floor(0.2,0.5,0.8 times N-1) of lexicographic order. Three 30.48 m square central patches, class 2, 300–25000 points, 128 training points minimum per fold. No replacements. Metadata supplies missing legacy CRS; reject conflicts. Save catalog, selected keys, original file hashes, exact subset points and residual arrays. Delete temporary full tiles after extraction; original URLs remain reproducible.

Use PS-04 five fixed models and PS-05 equal-weight ensemble; add median ensemble, average of IDW64 and local plane128, and average of those two plus TIN fallback, all fixed in advance. Same nine spatial blocks, 0/1/2/4 m buffers, no target elevation for prediction. Primary contrast at 4 m: original equal mean vs fixed local plane128 and retrospective best fixed. Report all buffers and alternatives. No method selection or tuning based on Tahoe. One external acquisition is useful but not enough for acquisition-level uncertainty. Difference from Autzen COPC sampling noted; no claims of absolute surveyed accuracy or novelty.

Execution: `python tahoe_replication.py --out runs/tahoe`. Report and PNG plots retained as workflow artifacts, including failures.
