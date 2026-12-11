# PhotonSense: traceable optical measurements and spatial validation of public LiDAR data

**Biswajit Jana — research lead; draft for human review.** AI-assisted development and drafting. Not submitted, not peer reviewed.

## Abstract
A reproducible instrumentation laboratory requires explicit sensor models, calibration, unit conventions and independent test data. PhotonSense implements optical simulations, camera calibration, paired-frame photon-transfer estimation, multispectral indices and public point-cloud analysis. A bounded public Autzen LiDAR query yielded 5,197 points, of which 5,060 were classified as ground. A descriptive full-patch ground-plane fit gave vertical residual RMS 1.0476027459 US survey feet (0.3193 m), with a median absolute residual of 0.7381078945 US survey feet (0.2250 m). Eleven offline verification tests passed for the public-data revision. These are within-dataset descriptive measurements, not absolute sensor accuracy. Subsequent experiments test spatial holdout prediction and controlled optical fusion.

## 1. Introduction
Passive optical imaging and active time-of-flight systems solve different inverse problems but share measurement uncertainty, spatial sampling and calibration challenges. This framework links their numerical analysis without conflating a camera with LiDAR. The proposed scientific direction is reproducible comparison of uncertainty-aware optical fusion and terrain estimation; a literature review and independent data are needed before novelty is established.

## 2. Methods
The initial LiDAR experiment uses classified Autzen COPC data, source URL https://s3.amazonaws.com/hobu-lidar/autzen-classified.copc.laz , native bounds [637200,851150,637300,851250], requested resolution 2 native units. The compound CRS is NAD83 / Oregon GIC Lambert (international feet) + NAVD88 (US survey feet). Convert horizontal distances by 0.3048 and vertical distances by 1200/3937 metres per foot. The sample covers 30.48 m × 30.48 m nominally. Classification code 2 defines the ground subset; it is not independently validated. Fit a local vertical plane z=a+bx+cy on the selected ground points. Spatial validation compares OLS, Huber plane and quadratic surface under fixed blocked splits with a training buffer. Optical fusion is a separate synthetic benchmark with fixed development/test seeds.

## 3. Verified preliminary results
| Measurement | Result |
|---|---:|
| Retrieved points | 5,197 |
| Classified ground points | 5,060 |
| Ground fraction | 97.36% |
| Full-patch vertical plane residual RMS | 0.3193 m |
| Full-patch median absolute residual | 0.2250 m |
| Initial public-data revision offline tests | 11/11 |

Point-array SHA-256: 9ddbb2b9ce81de8881258957422117f3c8631c9952f05ec12e1bc0762bb55446. Execution evidence: https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48731591714 and https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48731591755 . Results of the blocked and fusion experiments must be inserted from reviewed run artifacts.

## 4. Interpretation and limitations
A fitted-plane residual describes terrain variability and sampling/model effects, not absolute LiDAR accuracy. No surveyed reference points or independent acquisition were used in this initial experiment. COPC sampling density differs from original flight density. The Raspberry Pi model and camera sensor are not yet identified; no physical camera noise or optical resolution has been measured. Synthetic fusion uses idealized PSFs and noise. Avoid extrapolation to operational remote sensing.

## 5. Publication gate
Verify data rights and citations; include independent acquisition/ground control and physically measured camera calibration; compare robust baselines with scene-level confidence intervals; publish exact software environment, split definitions, checksums and reviewed figures. Do not represent simulated data as physical measurements or this exploratory result as a new scientific discovery.

## References and availability
laspy COPC interface: https://laspy.readthedocs.io/en/latest/api/laspy.copc.html ; public sample documentation: https://github.com/PDAL/data ; USGS 3DEP: https://www.usgs.gov/3d-elevation-program ; Raspberry Pi camera software: https://www.raspberrypi.com/documentation/computers/camera_software.html . Add peer-reviewed literature and relevant dataset-specific citation after verification. Code and protocols are versioned in this repository.

## 6. Executed spatial validation and comparative result
The real-data workflow completed successfully and passed all 14 offline tests ([run 48733786468](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48733786468)). All 5,060 ground points were predicted once in spatially withheld blocks. The one-metre gap was excluded from each fold's training set.

| Model | Bias (m) | RMSE (m) | MAE (m) | P95 absolute (m) |
|---|---:|---:|---:|---:|
| Ordinary plane | -0.03498 | 0.41775 | 0.33814 | 0.80493 |
| Huber plane | -0.05316 | 0.42965 | 0.34691 | 0.83804 |
| Quadratic | +0.01487 | 0.35758 | 0.27524 | 0.70192 |

Quadratic interpolation reduced pooled held-out RMSE by 14.40% relative to the ordinary plane. This is an observed exploratory result on one patch, not a general claim or an independent measurement of sensor accuracy. A robust plane did not improve these metrics. Future tests must use separate preselected acquisitions, survey control and spatially appropriate uncertainty intervals. Machine-readable verified metrics: results/autzen_spatial_holdout.json.

## 7. Controlled optical-fusion results
The benchmark completed successfully ([48734228246](https://github.com/Biswajit1999/PhotonSense-Lab/actions/runs/48734228246)); all 18 tests passed. Ten development scenes selected alpha=100 and 30 distinct synthetic test scenes were retained for evaluation. Mean test RMSE was 0.056565 for arithmetic averaging, 0.049072 for direct inverse-variance averaging, and 0.040598 for PSF-aware inversion. The paired improvement relative to inverse-variance averaging was -0.008474 (95% seeded scene-bootstrap interval [-0.008647,-0.008272]), or 17.27% lower RMSE. These are simulated scenes with known blur and noise; no physical sensor or operational cross-sensor accuracy is established. Machine-readable evidence: results/synthetic_fusion_holdout.json.

## Disjoint spatial replication: model ranking changes across terrain
All four predeclared additional Autzen patches succeeded (run 48737380400; 21/21 tests). Their 18,029 ground points were evaluated using the same buffered spatial holdouts. Equal-patch mean RMSE was 0.430063 m for OLS plane, 0.414775 m for Huber plane, and 0.429400 m for quadratic. The quadratic improved on OLS in only one of four patches; its earlier 14.4% improvement is not generalizable even within this acquisition. The robust plane reduced mean patch RMSE by about 3.55% relative to OLS. Four spatial patches from one acquisition cannot support external generalization or absolute accuracy. All patch-level results, including negative comparisons, are preserved in results/autzen_disjoint_replication.json and .csv.

## New exploratory research benchmark (2026-12-11)

[PS-01 research question](../docs/RESEARCH_QUESTION_PS01.md): nested buffered model selection with IDW baseline. Five previously examined real Autzen patches, 23,089 ground points, mean patch RMSE 0.37312 m vs best fixed comparator 0.41504 m. This is exploratory same-acquisition evidence.

No originality or external-validation claim; independent confirmatory experiments are required.

## PS-02 — stronger exploratory comparison

stronger fixed local-plane baseline overturns the original adaptive advantage. See [PS-02 protocol](../docs/RESEARCH_PS02.md). Same previously examined data; independent confirmation and originality assessment remain pending.
