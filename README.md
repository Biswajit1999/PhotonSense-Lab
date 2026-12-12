# PhotonSense Lab

![PhotonSense Lab — optical engineering, remote sensing and LiDAR](docs/figures/cover.png)

**Research lead: Biswajit Jana** · Optical engineering · Scientific instrumentation · Remote sensing · AI-assisted development and drafting.

PhotonSense is a research and learning laboratory connecting geometrical and Fourier optics, detector characterization, passive imaging, active ranging theory, satellite reflectance, terrain analysis and inverse problems. It combines mathematical derivations with practical Python experiments and public observations. The Raspberry Pi camera experiments require actual hardware; a passive camera is not a LiDAR instrument.

[Scientific verification status](https://github.com/Biswajit1999/PhotonSense-Lab/actions/workflows/tests.yml)

## Verified results (2026-12-11)
| Experiment | Result | Interpretation |
|---|---|---|
| Public Autzen COPC query | 5,197 points, 5,060 ground | Real public LiDAR |
| Full-patch plane fit | 0.3193 m vertical RMS | Terrain residual, not absolute accuracy |
| Spatial holdout | 0.41775 m plane vs 0.35758 m quadratic | 14.4% lower RMSE on one patch |
| Synthetic optical fusion | 0.04907 inverse-variance vs 0.04060 PSF-aware | 17.3% reduction on 30 simulated test scenes |
| Verified computational suite | 18/18 tests | Software verification |
| Physical camera calibration | Pending | Actual Pi captures needed |

[Terrain metrics](results/autzen_spatial_holdout.json) · [Fusion metrics](results/synthetic_fusion_holdout.json) · [Preliminary manuscript](manuscript/DRAFT.md)

## Mathematical foundations
Diffraction:
$$\theta_R=1.22\lambda/D,\qquad d_{\rm Airy}=2.44\lambda N.$$
Passive imaging:
$$g=h*f+n,\qquad \operatorname{MTF}(f)=|\operatorname{OTF}(f)|.$$
LiDAR time of flight (group refractive index \(n_g\)):
$$R=\frac{c\Delta t}{2n_g},\qquad \sigma_R\approx\frac{c\sigma_t}{2n_g}.$$
Surface-reflectance vegetation index:
$$NDVI=\frac{\rho_{NIR}-\rho_R}{\rho_{NIR}+\rho_R}.$$
For full derivations, assumptions, examples and laboratory design see [mathematical foundations](docs/MATHEMATICAL_FOUNDATIONS.md) and the [A–Z manual](docs/MANUAL.md).

## Measurement architecture
![Workflow](docs/figures/workflow.png)

| Module | Measurement or analysis |
|---|---|
| simulate.py | Optical PSF, MTF, shot noise and timing simulations |
| capture_pi.py | Supported Raspberry Pi image acquisition and metadata |
| calibrate.py | Camera intrinsics, distortion and held-out reprojection |
| photon_transfer.py | Linear paired-flat/dark gain and temporal noise |
| raster.py | Aligned, masked red/NIR surface-reflectance NDVI |
| pointcloud.py | Point-cloud plane geometry |
| copc_pilot.py | Bounded remote public point-cloud access |
| terrain_validation.py | Buffered spatial holdout in verified metric units |
| fusion_benchmark.py | PSF-aware reconstruction against averaging baselines |

## Installation
Python 3.10+. Clone and activate a virtual environment before installing dependencies.

    git clone https://github.com/Biswajit1999/PhotonSense-Lab.git
    cd PhotonSense-Lab
    python -m venv .venv
    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python simulate.py --out runs/sim
    python copc_pilot.py --out runs/autzen
    python terrain_validation.py --out runs/terrain
    python fusion_benchmark.py --out runs/fusion

On Windows activate with .venv\Scripts\Activate.ps1; on Linux/macOS use source .venv/bin/activate before pip. Public-data experiments require network access.

## Raspberry Pi laboratory
Identify your actual sensor and lens. On a compatible Pi OS:
    rpicam-hello --list-cameras
    python capture_pi.py --out captures/session01 --count 15 --exposure-us 10000 --gain 1 --raw

Older camera stacks may use different commands. Confirm gain, focus, mode and exposure metadata. Use diffuse illumination; do not point the camera at the Sun or lasers. Print a checkerboard with 9×6 inner corners and measure the actual square pitch. Example with a 25 mm board:
    python calibrate.py images/train images/holdout --cols 9 --rows 6 --square-mm 25 --out runs/calibration.json

For detector gain, decode raw arrays with documented software and use paired flat/dark exposures:
    python photon_transfer.py manifest.csv --saturation-dn 4095 --out runs/ptc

4095 is illustrative; use the sensor/decoder's real saturation level. JPEGs are not linear sensor data. Physical measurements have not yet been performed.

## Public satellite data
Example for Landsat 8/9 Collection 2 Level-2 surface reflectance, after verifying metadata and producing a co-registered 1=clear mask:
    python raster.py SR_B4.tif SR_B5.tif --scale-red 0.0000275 --scale-nir 0.0000275 --offset-red -0.2 --offset-nir -0.2 --mask clear.tif --out runs/ndvi.tif

Do not apply these coefficients to other products. Inspect CRS, transform, nodata, saturation and QA flags.

## Learning and research documentation
| Document | Scope |
|---|---|
| [A–Z manual](docs/MANUAL.md) | 26 modules from radiative transfer to research capstone |
| [Mathematical foundations](docs/MATHEMATICAL_FOUNDATIONS.md) | Derivations, worked examples and uncertainty |
| [Experimental protocols](docs/EXPERIMENTS.md) | Practical acceptance gates |
| [Sensor characterization](docs/SENSOR_CHARACTERIZATION.md) | Photon transfer, raw calibration |
| [Satellite laboratory](docs/SATELLITE_DATA_LAB.md) | NDVI and masks |
| [LiDAR pilot](docs/PUBLIC_LIDAR_PILOT.md) | COPC, classification, provenance |
| [Terrain validation](docs/TERRAIN_VALIDATION.md) | Buffered spatial model comparisons |
| [Fusion capstone](docs/FUSION_CAPSTONE.md) | Controlled inverse-problem benchmark |
| [Reproducibility](docs/REPRODUCIBILITY.md) | Measurement integrity |
| [Manuscript](manuscript/DRAFT.md) | Verified preliminary numerical results |

The laboratory is designed for reproducibility, not claims of novel algorithms without literature and independent validation. No absolute LiDAR accuracy or physical camera performance has been established. Sources include USGS 3DEP/Landsat, Copernicus, laspy and Raspberry Pi documentation.

### Extended practical laboratory
[26-module A–Z practical workbook](docs/PRACTICAL_WORKBOOK.md) · [Disjoint terrain replication protocol](docs/TERRAIN_REPLICATION.md). The replication uses the same public Autzen acquisition; external surveyed validation remains pending.

### Four-patch replication result
[Executed experiment](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48737380400) · [Results](results/autzen_disjoint_replication.json) · [21/21 tests passed](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48737380458). Across four disjoint patches, 18,029 ground points were evaluated. Equal-patch mean RMSE: OLS 0.43006 m, Huber 0.41477 m, quadratic 0.42940 m. Quadratic wins only 1/4 patches against OLS. The same-acquisition replication does not establish absolute accuracy or external validity.

## New exploratory research benchmark (2026-12-11)

[PS-01 research question](docs/RESEARCH_QUESTION_PS01.md): nested buffered model selection with IDW baseline. Five previously examined real Autzen patches, 23,089 ground points, mean patch RMSE 0.37312 m vs best fixed comparator 0.41504 m. This is exploratory same-acquisition evidence.

No originality or external-validation claim; independent confirmatory experiments are required.

## Research database and website

[SQLite database construction guide](database/README.md) · [Project website source](docs/index.html) · [About / Pages configuration](docs/ABOUT.md). The database is constructed from checksum-verified original workflow artifacts. The website requires GitHub Pages to be enabled in settings.

## PS-02 — stronger exploratory comparison

stronger fixed local-plane baseline overturns the original adaptive advantage. See [PS-02 protocol](docs/RESEARCH_PS02.md). Same previously examined data; independent confirmation and originality assessment remain pending.

## Frozen external validation

[PS-03 independent-acquisition protocol](docs/RESEARCH_PS03.md). External data access and verification are tested by the external-transfer workflow. Results are not assumed.

## PS04 observational diagnostic

Equal-patch RMSE winners at 0, 1, 2, 4 m: local plane-128 (0.192929 m), TIN + fallback (0.222166 m), local plane-128 (0.293634 m), IDW-64 (0.413893 m). The 4 m difference from local plane-128 is just 0.000565 m, not evidence of meaningful superiority. All 15,375 measured returns are included; one acquisition only. Mean TIN fallback fraction increases from 26.87% to 39.62%.

[Protocol](docs/RESEARCH_PS04.md) · [Executed result](results/ps04_summary.json) · [Workflow](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48851993045)

## PS05 observational experiment

The geometry selector beats the retrospective best individual fixed comparator at 1 and 2 m by 1.05% and 2.74%, but loses at 0 and 4 m. The equal-weight ensemble is strongest at 4 m (0.353537 m against 0.413893 m best fixed; 14.58% lower). The 61,500 target-buffer combinations reuse 15,375 unique returns from three patches of one acquisition. No independent acquisition validation. Prioritize frozen ensemble replication, not a universal superiority claim.

[Protocol](docs/RESEARCH_PS05.md) · [Full result](results/ps05_result.json) · [Execution](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48855924305)

## PS-06 Lake Tahoe external replication

All three frozen Lake Tahoe tiles passed; 7,290 class-2 returns from 242,232,392 downloaded bytes. At 4 m, equal-weight mean RMSE 0.77134266 m vs local plane128 0.58093800 m (+32.7754%) and TIN fallback 0.57189937 m (+34.8738%). Paired mean-minus-local128 RMSE differences +0.18205157, +0.16789945, +0.22126297 m. Median ensemble 0.56974666 m is 0.00215271 m (0.3764%) below TIN in the equal-patch mean, with mixed paired results; no superiority established. Original ensemble improvement fails replication. One external acquisition, not independent surveying truth. Embedded horizontal EPSG:26910; no embedded vertical CRS in these three tiles, so published NAVD88 metre metadata supplies vertical provenance. No failed tiles or substitutions. All stored point and residual NPZ hashes verified and all patch-buffer-model RMSE values independently recalculated.

[Verified summary](results/ps06_summary.json) · [Protocol](docs/RESEARCH_PS06.md) · [Original run](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48985008296) · [Original artifact](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48985008296/artifacts/16621176918).

[Exact original PS-06 report](results/ps06_original_report.json) (byte-for-byte verified).
