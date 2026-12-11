# Measured observation workspace

The homepage uses 15,375 actual ground-classified LiDAR returns across the three qualifying Autzen 2023 patches in run 48804529921, artifact 16532317186. The export script checks the original archive and member hashes, verifies counts and CRS conversions, and converts local horizontal coordinates and absolute NAVD88 heights to float32 metres. The source COPC URL, WKT, original member checksums, origins and validation metrics are retained in the gzip bundle. The three patch counts are 5,205, 5,997 and 4,173.

The orthographic viewer renders each measured return; it does not create a synthetic surface. The section is a band of real returns selected by local northing, plotted as a scatter, with no interpolated height values. Rotation, tilt and vertical exaggeration change display geometry only. The CSV export includes local and absolute projected coordinates, class and metre heights. Patch RMSE ranking comes from the previously executed buffered holdout evaluation, not from the visual projection. It is not surveyed absolute accuracy. Only one of the external acquisitions passed the explicit CRS gate, so broader generalization is unestablished.

Physical camera MTF and photon-transfer measurements are pending; prior educational simulations remain in the repository but are not loaded on the main page.

Verification: `python docs/assets/verify_observations.py`. Local viewing: `python -m http.server 8000 --directory docs`. Reconstruction: `python docs/assets/export_observations.py archive.zip autzen2023 --out autzen2023.json.gz`.
