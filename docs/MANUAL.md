# PhotonSense Lab — Foundations to research practice
Research lead: Biswajit Jana (draft attribution). AI-assisted manuscript and code; review before publication.
Version 0.1. This is a first-edition laboratory manual, not a completed or experimentally validated textbook.

## How to use this manual
Work through the modules in order, keeping a dated laboratory notebook. Every experiment must state a hypothesis, independent/dependent variables, control, units, calibration, uncertainty and acceptance criterion. Use simulated data first, then public data, then your camera. Save raw data unchanged, and process copies. Do not report simulations as measurements. No active laser construction is required.

## A — Atmosphere and radiative transfer
Radiance L is power per projected area per solid angle (W m⁻² sr⁻¹); spectral radiance adds inverse wavelength units. A simple non-scattering attenuation model is L=L₀ exp(−τ), where τ=∫κ ds. Real remote sensing includes path radiance and multiple scattering. Exercise: plot transmission for τ=0–3 and compare clear/hazy images of the same target at fixed exposure. Control illumination and camera gain; a JPEG brightness ratio is not absolute transmission. Astronomy connection: atmospheric extinction and airmass.

## B — Blackbody radiation
Planck spectral radiance per wavelength: Bλ=2hc²/λ⁵/[exp(hc/λkT)−1]. Wien's law λmax T≈2.898×10⁻³ m K. Exercise: calculate spectra for 300, 3000 and 5800 K and integrate over the sensor band. A standard silicon camera does not measure room-temperature thermal infrared. Compare a warm LED and daylight only qualitatively unless the spectral response is calibrated.

## C — Camera geometry
Pinhole projection x=fX/Z, y=fY/Z; in pixels, u=fx X/Z+cx, v=fy Y/Z+cy. Intrinsics are distinct from pose. Distortion includes radial and tangential terms. Exercise: print a checkerboard, measure square size, acquire 15–25 varied poses and run calibrate.py. Inspect held-out reprojection residuals, not just fit RMS. Repeat after changing focus. Do not infer metric depth from one ordinary monocular frame without scale assumptions.

## D — Diffraction and sampling
Circular-aperture angular Rayleigh scale θ≈1.22λ/D; Airy diameter in the focal plane ≈2.44λN for f-number N. Pixel angular scale is p/f radians for pitch p and focal length f. Nyquist sampling requires at least two samples per cycle of the highest retained spatial frequency. Exercise: compare diffraction scale at 450/550/650 nm with pixel pitch from the camera datasheet; simulate a Gaussian PSF as an approximation, not an Airy pattern.

## E — Electromagnetic spectrum
Frequency ν=c/λ; photon energy E=hc/λ. Visible, NIR, SWIR and thermal bands interrogate different mechanisms. Exercise: inspect Sentinel-2 band descriptions and compare vegetation response in red and NIR. A normal RGB camera with IR-cut filter cannot provide true NDVI. Do not remove filters or modify hardware without understanding optical and electrical implications.

## F — Fourier optics
For incoherent imaging, image = object convolved with PSF, and the optical transfer function is the Fourier transform of the PSF; MTF is its normalized magnitude. Exercise: run the synthetic blur demo and compare Fourier MTF for σ=0.8, 1.5, 3 pixels. For a Gaussian, MTF=exp(−2π²σ²f²). Real lenses require a measured PSF or slanted-edge test. Use linear data for quantitative MTF.

## G — Georeferencing and ground sampling distance
Near nadir over level ground, GSD≈Hp/f (H altitude above target, p pixel pitch). Map CRS and datum define coordinates; resampling changes spatial correlation. Exercise: inspect two co-registered GeoTIFF bands, compare transform, CRS and dimensions, and reject mismatches before computing indices. GSD is not identical to optical resolution. No drone needed.

## H — Hyperspectral sensing
A data cube has spatial x,y and wavelength λ. Spectral signatures depend on illumination, atmosphere, geometry and instrument response. Exercise: download a public USGS spectral library sample; convolve spectra with normalized band response functions and compare separability. Avoid claiming a material identity from a single band ratio. Astronomy connection: low-resolution spectroscopy and retrieval degeneracy.

## I — Image formation and radiometry
Detected photoelectrons depend on radiance, optical throughput, spectral quantum efficiency and exposure. A simplified sensor model is DN=b+gNₑ+noise. Exercise: use fixed gain, uniform diffuse target and several exposures; fit mean signal against exposure below saturation. JPEG processing, gamma, automatic white balance and denoising invalidate simple linear fits; use raw mosaics or documented linear data.

## J — Jitter, motion blur and registration
For angular rate ω and exposure t, approximate blur length in pixels is fωt/p. Exercise: photograph a moving printed target at several exposure times; compare measured edge width and predicted motion. For astronomy, tracking error and field rotation broaden PSFs. Registration must not silently alter photometry or uncertainty.

## K — Kalman filtering and state estimation
A linear state model is xₖ=Fxₖ₋₁+wₖ, zₖ=Hxₖ+vₖ. Prediction covariance P⁻=FPFᵀ+Q; gain K=P⁻Hᵀ(HP⁻Hᵀ+R)⁻¹. Exercise: simulate a noisy constant-velocity target and compare raw positions, moving average and Kalman filter RMSE against truth. Estimate process and measurement noise independently; avoid tuning on test trajectories.

## L — LiDAR fundamentals
Pulsed time-of-flight range R=cΔt/2 in vacuum; in air use group velocity c/n_g. A 10 ns round-trip delay corresponds to about 1.50 m; timing uncertainty of 100 ps corresponds to about 1.5 cm range uncertainty, not necessarily accuracy. Exercise: use the included simulation and compare range error with injected timing jitter. A Raspberry Pi camera is not a LiDAR instrument. Use public point clouds or an unmodified certified eye-safe commercial module if later acquired; never aim lasers at people, aircraft or reflective surfaces.

## M — Measurement uncertainty
For independent variables, first-order propagation is σ²_y≈Σ(∂y/∂xᵢ)²σ²ᵢ; correlated variables require covariance. Exercise: propagate uncertainty in GSD and time-of-flight, then compare Monte Carlo estimates. Separate repeatability, calibration bias and model error. Report units, coverage and number of independent samples.

## N — NDVI and multispectral indices
NDVI=(ρNIR−ρred)/(ρNIR+ρred). Use surface reflectance, correct scale/offset, cloud/shadow and nodata masks, matched grids and acquisition dates. Exercise: use Sentinel-2 L2A B04/B08 or Landsat 8/9 L2 red B4/NIR B5 with product-specific calibration. Run raster.py on aligned inputs; compare regions and mask clouds. Negative or high NDVI alone is not a land-cover classification.

## O — Optical design
Thin lens 1/f=1/s+1/s′; magnification m=−s′/s. F-number N=f/D. Real systems have aberrations, vignetting, focus drift and chromatic dependence. Exercise: image a ruler at known distances, compare measured magnification to a pinhole model, then assess residuals. Never point an unfiltered optical system at the Sun or use the Sun as a calibration target.

## P — Point clouds and photogrammetry
A point cloud stores XYZ and may include intensity, classification, return number and time. Stereo depth Z≈fB/d for rectified calibrated stereo, baseline B and disparity d. Exercise: load a small LAS/LAZ file and fit a plane to a selected approximately planar region. Use robust methods for mixed terrain; plane residuals do not equal absolute vertical accuracy. A single moving camera can support structure-from-motion with sufficient texture, overlap and scale control; it is not active ranging.

## Q — Quantum efficiency and photon noise
Shot noise has variance equal to expected electron count under a Poisson model. Simplified SNR=Nₑ/sqrt(Nₑ+Ndark+σread²). Exercise: simulate exposure sweeps and compare shot-noise and read-noise regimes. For measured photon-transfer curves, acquire pairs of raw flats at each exposure and subtract pairs to remove fixed-pattern structure. Gain in e⁻/DN is inverse slope of variance in DN² versus mean DN after bias correction.

## R — Remote sensing missions and data
Start with Copernicus Sentinel-2 L2A, USGS Landsat Collection 2 L2, NASA Earthdata and USGS 3DEP. Read product documentation before downloading. Exercise: record product ID, acquisition time, processing baseline, CRS, resolution, quality flags, scale and offset in a manifest. Select one small region; do not train and test on adjacent pixels from the same scene if spatial leakage matters.

## S — Signal processing
Filtering changes noise and resolution. Compare Gaussian smoothing, median filtering and matched filtering with the same simulated ground truth. Exercise: measure RMSE and edge preservation as a function of filter strength; avoid evaluating only visual quality. Astronomy connection: faint source detection, image stacking and cosmic-ray rejection.

## T — Time-of-flight and timing
Range resolution depends on pulse width, detector response and timing electronics; accuracy also depends on calibration and geometry. Exercise: compare bias and standard deviation for simulated clock offset, jitter and repeated samples. Independent random error can average down as 1/√N; systematic offset does not. No active emitter is required.

## U — UAV and airborne geometry
Platform position, attitude, lens distortion, terrain height and rolling shutter influence mapping. Exercise: simulate footprint and GSD for altitudes 20–120 m and compare oblique versus nadir geometry. Actual flights require local rules and safe operation; this project does not require a UAV.

## V — Validation and verification
Verification asks whether code implements the model; validation asks whether the model represents reality. Exercise: run unit tests, use known synthetic truth, then a held-out checkerboard and independent public data. Define acceptance before analysis. Example gates: calibration held-out reprojection RMS below 1 pixel for a well-conditioned setup (provisional, not universal); range simulation error consistent with injected jitter; NDVI matches hand calculation; report failures.

## W — Wavefronts and aberrations
Wavefront error W produces phase φ=2πW/λ. Under small aberrations, Maréchal approximation Strehl≈exp[−(2πσW/λ)²]. Exercise: plot Strehl versus RMS wavefront error in units of wavelength; compare with simulated blur, noting Gaussian blur is not a physical aberration model. Astronomy connection: adaptive optics and telescope PSF.

## X — Cross-sensor fusion
Fusion requires spatial/temporal registration, compatible units and uncertainty. Exercise: overlay optical imagery and a co-registered elevation raster; compare canopy proxies only where acquisitions and resolution are compatible. Use a common CRS, explicit resampling, and independent validation. Do not interpret visual alignment as verified geolocation.

## Y — Yield and engineering trade-offs
Instrument design balances aperture, throughput, sampling, exposure, power, cost and data volume. Exercise: build a trade table for your actual Pi camera after identifying sensor, lens, focal length and pixel pitch. Compute predicted angular scale and GSD with uncertainty. Compare expected versus measured resolution and explain discrepancies.

## Z — Zero-to-research capstone
Proposed question: can an uncertainty-aware, PSF-aware fusion method improve recovery of weak spatial features under varying blur, noise and registration error? Use public co-registered optical/elevation data for a remote sensing benchmark and synthetic point-source astronomical images for a separate transfer experiment. Compare naive averaging, inverse-variance weighting and a PSF-aware baseline. Split by scene, inject known signals, report detection completeness at fixed false-positive rate, spatial error and calibration. This is a hypothesis, not a novelty claim. A literature review and independent replication are required before paper submission.

## Laboratory sequence
1. Simulate optics, MTF, sensor noise and LiDAR timing (no hardware).
2. Identify camera model and Pi OS; record lens, focus and sensor mode.
3. Capture checkerboard images, calibrate, validate on held-out poses.
4. Capture raw flat/dark pairs, estimate gain, read noise, linearity and saturation; do not treat processed images as raw.
5. Analyze aligned satellite reflectance bands with cloud mask.
6. Fit a plane in a public point cloud, then investigate classification and terrain.
7. Design capstone preregistration, baselines, blind tests and paper figures.
## Reference portals and reading
Raspberry Pi camera software: https://www.raspberrypi.com/documentation/computers/camera_software.html
OpenCV calibration: https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html
Copernicus Data Space: https://dataspace.copernicus.eu/
USGS Landsat: https://www.usgs.gov/landsat-missions
USGS 3DEP: https://www.usgs.gov/3d-elevation-program
NASA Earthdata: https://www.earthdata.nasa.gov/
USGS spectral library: https://www.usgs.gov/labs/spectroscopy-lab
Suggested books: Goodman, Introduction to Fourier Optics; Hecht, Optics; Jensen, Remote Sensing of the Environment; JCGM 100, Guide to the Expression of Uncertainty in Measurement. Check edition and applicable product documentation.

## Advanced quantitative companion
Read [Mathematical foundations](MATHEMATICAL_FOUNDATIONS.md) for 11 expanded sections of mathematical derivation, worked examples, experimental assumptions, uncertainty propagation and practical progression. The A–Z modules introduce the terms; the companion develops the physics and quantitative methods in more depth.

## Practical workbook
The [A–Z practical laboratory workbook](PRACTICAL_WORKBOOK.md) provides 26 step-by-step exercises, equations, controls, quantitative deliverables and reporting requirements. Work through the exercises with simulated inputs first, then public data, then actual calibrated hardware.
