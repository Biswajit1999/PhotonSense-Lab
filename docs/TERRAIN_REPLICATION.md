# Disjoint patch replication protocol

Predeclare four nonoverlapping 100×100 native-coordinate-unit patches displaced 300 native units west/east/south/north from the initial Autzen patch. Retain identical source COPC resolution 2, ground classification, CRS conversion, 3×3 spatial folds, 1 m buffer and models. Compare mean patch-level RMSE, count successful and failed patches and report paired differences. Give patches equal weight, rather than weighting by correlated point count. These patches come from the same acquisition, so this is spatial replication, not independent acquisition or surveyed validation. No replacement patches are selected after results are seen.

    python terrain_replication.py --out runs/terrain_replication

A separate flight/acquisition and external ground-control data remain essential for claims of absolute accuracy or generalized superiority.
