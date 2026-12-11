# First real-data LiDAR laboratory: Autzen
The open Autzen classified COPC sample is distributed as an example dataset in the PDAL/laspy ecosystem. Use a small native-coordinate rectangle around the documented sample region, not a whole city download.

    python -m pip install requests
    python copc_pilot.py --out runs/autzen

This performs an HTTP range query via laspy, retrieves a bounded spatial sample, retains its CRS WKT and axis unit metadata, counts classification codes and reports elevation percentiles. If enough points are classified as ground (code 2), fit a local vertical-regression plane as a descriptive statistic. This is not surveyed vertical accuracy and does not establish instrument calibration.

Outputs: point array and class labels, provenance and metrics JSON, and an elevation-colored scatter plot. The sample is requested at a coarse COPC resolution, so its density is not the original flight acquisition density. Native horizontal and vertical units are intentionally not converted or equated without checking product documentation. Preserve source attribution when sharing figures.

Sources:
- laspy COPC API and example URL: https://laspy.readthedocs.io/en/latest/api/laspy.copc.html
- PDAL example dataset collection and license: https://github.com/PDAL/data
- Example STAC metadata for Autzen: https://github.com/stac-extensions/pointcloud/blob/main/examples/example-autzen.json

No physical LiDAR is required. Next steps: preselect independent ground patches, compare robust and least-squares surfaces, inspect spatial correlations and obtain independently surveyed checkpoints before making accuracy claims.
