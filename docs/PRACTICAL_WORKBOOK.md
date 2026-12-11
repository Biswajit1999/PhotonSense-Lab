# A–Z practical laboratory workbook
**PhotonSense Lab — Biswajit Jana.** Companion to the theory manual. All numbers in worked exercises are specified examples unless explicitly labeled observed. Keep a dated experiment notebook and retain raw data and software versions.

## Laboratory record format
For every exercise record (1) question and hypothesis, (2) instrument/model and configuration, (3) calibration and units, (4) independent and controlled variables, (5) raw inputs and checksums, (6) analysis version and plots, (7) uncertainty and repeatability, (8) failed trials and interpretation, and (9) evidence level (theoretical, simulated, public observation, or physical measurement). Set acceptance criteria before examining held-out results.

| Level | Meaning |
|---|---|
| E0 | Analytical derivation/design |
| E1 | Synthetic verification against known truth |
| E2 | Calibration or reference reproduction |
| E3 | Held-out real observations with meaningful reference and uncertainty |
| E4 | Independently reviewed new result |

## A — Atmosphere and radiative transfer
Calculate \(T=e^{-\tau}\) for optical depths 0, 0.1, 0.5, 1, 2, 3. At \(\tau=1\), transmission is 0.3679. Derive sensitivity \(dT/d\tau=-T\); propagate an illustrative optical-depth uncertainty 0.05. Plot transmission and uncertainty bands. A controlled indoor experiment may compare a uniform diffuse target at several light levels, but do not claim absolute atmospheric optical depth without radiometric calibration. Deliver a model plot and explicit distinction between extinction and scattering.

## B — Blackbody and spectral response
Use Planck's law over 0.3–15 µm for 300, 3000 and 5800 K. Integrate spectral radiance over a chosen band with consistent wavelength units; verify the peak against Wien's law. A 300 K source peaks in LWIR, outside a normal silicon camera's visible/NIR sensitivity. Deliver log-scaled spectra and a table of peak wavelength; avoid pointing optics at the Sun.

## C — Camera geometry
Print a flat board with 9×6 inner corners; measure physical square size in both directions. Acquire 15–25 diverse fixed-focus views spanning tilt, distance and field location, plus at least five held-out views. Run calibrate.py, report intrinsic matrix, distortion terms, training and held-out reprojection RMS, rejected frames and per-view residuals. Fit fixed intrinsics on the independent pose set. Compare metric dimensions of a separate ruler or calibrated object. The provisional held-out RMS gate is 1 pixel for a well-conditioned setup; if missed, inspect board flatness, blur and poor pose diversity. Do not claim absolute distance accuracy from reprojection RMS alone.

## D — Diffraction and sampling
Compute Airy diameter for wavelengths 450, 550, 650 nm at f/2, f/4 and f/8. Compare to an illustrative 2 µm pitch and then substitute the actual datasheet pitch once hardware is identified. Determine Nyquist and diffraction cutoff in cycles/mm. Deliver an aperture/sampling trade table and a graph; distinguish sampling resolution from optical resolution.

## E — Electromagnetic spectrum
Make a wavelength/frequency/photon-energy table using \(E=hc/\lambda\), converting joules to electronvolts. Compare 450 nm (about 2.76 eV) with 850 nm (about 1.46 eV). Annotate visible, NIR, SWIR and thermal IR bands. Read sensor documentation before claiming out-of-band sensitivity. Deliver a spectrum diagram and instrument-selection reasoning.

## F — Fourier optics and MTF
Generate Gaussian PSFs with sigma 0.8, 1.5 and 3 pixels. Normalize each PSF's sum to one, compute its FFT, normalize the DC response and compare to the analytic Gaussian MTF. Quantify differences near Nyquist caused by sampling and finite kernel support. For a real slanted-edge measurement, use raw linear data, a diffuse edge, fixed focus and repeated orientations. Do not use JPEG sharpening as a proxy for optical MTF. Deliver PSF images, MTF curves and a measurement protocol.

## G — Georeferencing and GSD
Calculate \(GSD=Hp/f\) for heights 20, 50, 100 and 120 m with illustrative focal length 4 mm and pitch 2 µm. Propagate independent uncertainty in H, p, f via relative variance sums. Inspect a public GeoTIFF's CRS, affine transform, nodata and pixel size. Verify any reprojection by mapping independent control points. Deliver a footprint/scale table and a raster metadata inventory; no flight required.

## H — Hyperspectral signatures
Acquire a documented public spectral library sample (USGS spectroscopy lab). Use the source wavelength and reflectance units, interpolate only within support, and integrate reflectance against normalized illustrative Gaussian bandpass functions. Compare the same spectrum under broad and narrow bands. Explain why material identification requires calibration and library/context matching. Deliver band-integrated values and spectra with source citation.

## I — Image formation and linearity
Using a stable diffuse target, choose 8–12 exposure settings at fixed sensor mode, focus and analog gain. Capture two raw frames per level plus matched darks. Decode a single Bayer channel with documented black-level handling. Fit signal versus exposure over a preselected nonsaturated range; report residuals relative to full scale, gain metadata and repeatability. A high R² alone does not establish linearity. Deliver a mean-versus-exposure plot, residuals and excluded-level table.

## J — Motion blur and registration
Simulate an image shifted uniformly by L pixels during an exposure, compare the resulting PSF to a stationary image. Along the motion direction, variance increases by \(L^2/12\) for uniform motion. Generate translations with known truth and compare cross-correlation estimates; test fractional shifts. If using a camera, move a printed target safely at a measured speed and vary exposure. Report centroid error, blur width and uncertainty, not only visual sharpness.

## K — State estimation
Simulate a constant-velocity trajectory with state \([x,v]\), time step 1 s, \(F=[[1,1],[0,1]]\), observation matrix \(H=[1,0]\), white measurement noise with standard deviation 0.5 units. Choose Q from the process model before test evaluation. Compare raw position, a moving average and a Kalman filter on independent seeds. Report position RMSE and uncertainty coverage; account for moving-average lag. Deliver innovation plots and a discussion of model mismatch.

## L — LiDAR fundamentals
Compute round-trip delay for 1, 10, 100 m in vacuum and convert jitter 10, 100, 1000 ps to range uncertainty. For 100 m, delay is about 667.1 ns. Use simulated timing or public point clouds; a Raspberry Pi camera does not measure time of flight. Deliver timing/uncertainty curves and a qualitative error budget including pose, beam divergence and surface effects. Do not build a laser emitter.

## M — Measurement uncertainty
For the GSD example let H=100±1 m, p=2.00±0.02 µm, f=4.00±0.04 mm (one-standard-deviation inputs assumed independent). Compute GSD and first-order uncertainty, then compare 10,000 seeded Monte Carlo draws using positive physical inputs. Discuss systematic focal-length bias versus independent noise. Deliver histogram, analytical and Monte Carlo comparison, and covariance assumptions.

## N — NDVI
Verify the analytical NDVI of red 0.2, NIR 0.6 (=0.5). Use same-scene surface reflectance, actual scale/offset, clear mask and aligned grids. Run raster.py on a small public product. Compare at least three pixels to a manual calculation; report valid fraction, cloud exclusions and acquisition metadata. Use spatial regions, not individual pixels as independent statistical samples. Deliver index GeoTIFF and provenance; distinguish vegetation index from species classification.

## O — Optical design
For a thin lens of f=50 mm, evaluate image distance for object distances 100, 200 and 1000 mm. Compute magnification and approximate field of view given an illustrative sensor size. A real lens may have multiple elements, distortion and principal-plane offsets. Capture a ruler at several known distances if hardware permits; compare geometry to predictions and report residuals. Never focus sunlight onto an unprotected detector.

## P — Point clouds and photogrammetry
Use copc_pilot.py for public Autzen data. Record coordinate reference system and separate horizontal and vertical units. Fit a vertical plane to ground-classified points and compare a perpendicular plane only after converting all axes consistently. Compare a nonplanar patch and explain why residual spread is not absolute accuracy. For stereo theory, vary disparity and estimate depth uncertainty. Deliver point distribution, residual statistics and coordinate/scale audit.

## Q — Quantum efficiency and photon noise
Simulate Poisson counts at 10–100,000 electrons, add Gaussian read noise with specified standard deviation. Compare empirical SNR to analytic predictions with independent seeds. For raw sensor characterization, use photon_transfer.py on paired linear flats/darks from experiment I. Check saturation and the chosen linear fit region. Report electrons/DN, formal fit error, temporal dark noise and systematic limitations; do not infer QE without calibrated incident photon flux.

## R — Remote sensing missions and products
Compare Sentinel-2 and Landsat 8/9 product metadata, spectral bands, resolution, acquisition dates, processing levels and quality masks using their official archives. Select one small public scene with clear and cloudy areas. Create a manifest of identifiers and source URLs. Explain why resampling 20 m to 10 m does not create new spatial information. Deliver a product-selection matrix and provenance.

## S — Signal processing
Generate noisy point sources and step edges with known truth. Compare Gaussian smoothing, median filtering and a PSF-matched filter on the same scenes. Predeclare kernels using development data. Evaluate RMSE, peak/edge bias, false detections and completeness on independent seeds. Report no single filter is optimal for every metric. Deliver before/after images and quantitative comparison.

## T — Timing and calibration
Simulate a fixed delay bias and independent jitter at repeated ranges. Average N=1, 4, 16, 64 measurements; test the \(1/\sqrt N\) reduction of random standard deviation and demonstrate that the fixed bias remains. Separate timing precision and absolute accuracy. Deliver bias/RMS curves and a calibration plan with an independent reference length.

## U — UAV and airborne geometry
Use a numerical camera model to calculate field footprint \(2H\tan(\mathrm{FOV}/2)\) under ideal nadir imaging. Explore tilt by intersecting camera rays with a level ground plane, avoiding parallel rays. Vary altitude and attitude uncertainty. This is a simulation; actual flight requires applicable local regulations, permissions and safety. Deliver a footprint map and error budget.

## V — Verification and validation
Run the complete unit-test suite and record exact commit and environment. Define a verification test for every derived equation and a distinct physical/public-data validation gate. For a candidate experiment, predeclare one primary metric, baseline, held-out unit, exclusions and expected effect size. Include a null outcome path. Deliver a traceability matrix from requirements to tests and evidence.

## W — Wavefronts and aberrations
Plot the Maréchal approximation \(S\simeq\exp[-(2\pi\sigma_W/\lambda)^2]\) from 0 to 0.25 waves RMS. Mark the approximate 0.8 Strehl point and state the small-aberration limitation. Relate focus drift and aberrations to PSF and MTF changes; a Gaussian blur cannot identify a specific aberration. Deliver the analytic curve and proposed controlled focus experiment.

## X — Cross-sensor fusion
Run fusion_benchmark.py and compare the 30 held-out synthetic scenes to arithmetic and inverse-variance averaging. Record the development-selected regularization parameter, per-scene RMSE differences and paired bootstrap intervals. Plan an external test with measured PSFs, co-registered real data and independent reference, without reusing holdout scenes for tuning. Deliver benchmark results and uncertainty-aware failure analysis.

## Y — Engineering trade-off and resource planning
Build a design table including actual board and camera model, lens, sensor mode, power, thermal conditions, storage, exposure and processing rate. For uncompressed frames estimate bytes per frame as width×height×stored bytes per pixel; data rate is this value times frame rate. Compare disk budget and processing capacity before acquiring large datasets. Deliver a design review with cost, testability, uncertainty and risk.

## Z — Research capstone
Choose a single question: robust terrain model prediction across disjoint scenes, or PSF-aware image fusion under calibration error. Predeclare hypothesis, strong baselines, independent test scenes, effect size and uncertainty. Implement the experiment, preserve failures and report no superiority where results do not support it. Write a manuscript with methods, verified figures, discussion, limitations and data/code availability. The current repository provides real terrain and synthetic fusion evidence; physical sensor characterization and independent external validation remain outstanding.
