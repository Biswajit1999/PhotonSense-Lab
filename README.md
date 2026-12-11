# PhotonSense Lab
Research lead: Biswajit Jana (draft attribution). AI-assisted development. No hardware measurements or experimental claims yet.
Python 3.10+. Create and activate a virtual environment, then:
    pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python simulate.py --out runs/sim
    python calibrate.py images/train images/holdout --cols 9 --rows 6 --square-mm 25 --out runs/calibration.json
    python raster.py red.tif nir.tif --scale-red 0.0001 --scale-nir 0.0001 --offset-red 0 --offset-nir 0 --mask clear.tif --out runs/ndvi.tif
    python pointcloud.py tile.laz --out runs/plane.json
NDVI example scales are illustrative, not universally valid. Use actual product metadata; mask must be co-registered, nonzero for valid clear pixels. LAS/LAZ input must be a small, preselected planar patch in projected metric coordinates.
On a Raspberry Pi with supported camera and Raspberry Pi OS camera software:
    rpicam-hello --list-cameras
    python capture_pi.py --out captures/session01 --count 15 --exposure-us 10000 --gain 1 --raw
Capture script uses rpicam-still; legacy OS may use libcamera-still instead (not supported by this script). Verify camera model, focus and settings; raw output is not automatically decoded. Do not aim camera at Sun or lasers. No LiDAR hardware required.
See docs/MANUAL.md for A–Z curriculum. See docs/EXPERIMENTS.md for practical gates. Code is a first release draft, not executed in the authoring environment.

## Scientific documentation

![Architecture](docs/figures/workflow.svg)

- [A–Z laboratory manual](docs/MANUAL.md)
- [Experimental protocols](docs/EXPERIMENTS.md)
- [Measurement architecture](docs/ARCHITECTURE.md)
- [Photon-transfer laboratory](docs/SENSOR_CHARACTERIZATION.md)
- [Satellite data laboratory](docs/SATELLITE_DATA_LAB.md)
- [Research integrity and reproducibility](docs/REPRODUCIBILITY.md)

The paired-frame gain estimator accepts externally decoded linear arrays. It is not a DNG decoder and is not a claim of EMVA compliance. See the laboratory guide for assumptions and validation.

## Public-data pilot

[Autzen public LiDAR pilot](docs/PUBLIC_LIDAR_PILOT.md). Real point-cloud descriptive statistics, not absolute accuracy.

## Independent measurement checks

[Spatially held-out terrain validation](docs/TERRAIN_VALIDATION.md): metric-unit conversion and equal-test-set model comparisons.

## Research manuscript and benchmark

[Optical fusion capstone](docs/FUSION_CAPSTONE.md) and [preliminary manuscript draft](manuscript/DRAFT.md). Verified evidence only; not a submitted paper.
