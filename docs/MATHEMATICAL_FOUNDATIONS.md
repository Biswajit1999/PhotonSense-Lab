# Mathematical foundations and quantitative engineering laboratory
**PhotonSense Lab — Biswajit Jana.** Companion to the A–Z manual. AI-assisted draft for review. Equations describe models and assumptions, not physical measurements of the user's camera.

## 1. Radiometry, spectral response and atmospheric propagation
Radiance is power per projected area per solid angle; spectral radiance \(L_\lambda\) is per unit wavelength. Irradiance \(E=\int_{\Omega} L\cos\theta\,d\Omega\). A passive imager measures band-integrated light, not the radiance at a single wavelength. In a simplified optical system, the expected photoelectrons are
$$N_e=t\int \frac{\lambda}{hc}\,\Phi_\lambda(\lambda)\,T(\lambda)\,QE(\lambda)\,d\lambda,$$
where \(\Phi_\lambda\) is incident spectral power associated with the pixel, \(T\) is optical transmission and QE is quantum efficiency. Wavelength units must be consistent with the integration variable and spectral-density units.

Planck spectral radiance:
$$B_\lambda(T)=\frac{2hc^2}{\lambda^5}\left[\exp\left(\frac{hc}{\lambda k_BT}\right)-1\right]^{-1}.$$
Wien's law gives \(\lambda_{\max}T=2.898\times10^{-3}\,\mathrm{m\,K}\). At 300 K, the peak is about 9.66 µm; a typical visible silicon camera is not a thermal LWIR instrument. At 5800 K the peak is near 500 nm. A simple Beer–Lambert model gives \(L=L_0e^{-\tau}\) with \(\tau=\int\kappa(s)\,ds\); real terrestrial remote sensing also involves scattering and path radiance.

## 2. Geometrical imaging and calibration
In an ideal thin lens,
$$\frac1f=\frac1s+\frac1{s'},\quad m=-s'/s,\quad N=f/D.$$
For a camera point \((X,Y,Z)\) in camera coordinates, normalized image coordinates are \(x=X/Z\), \(y=Y/Z\). Pixel coordinates are \((u,v)=(f_x x+c_x,f_y y+c_y)\) for zero skew. Extrinsic pose is \(X_c=RX_w+t\). With Brown–Conrady distortion,
$$r^2=x^2+y^2,\qquad L=1+k_1r^2+k_2r^4+k_3r^6,$$
$$x_d=xL+2p_1xy+p_2(r^2+2x^2),\quad y_d=yL+p_1(r^2+2y^2)+2p_2xy.$$
Fit intrinsics and per-image pose by minimizing squared reprojection residuals. Held-out pose fitting with fixed intrinsics checks reprojection consistency; an independent scale target is still necessary for metric geometry. For rectified stereo, \(Z=f_xB/d\) with disparity \(d\) pixels and baseline \(B\) metres; sensitivity \(\sigma_Z\simeq Z^2\sigma_d/(f_xB)\) assumes fixed calibration.

**Illustrative calculation:** with \(f_x=1000\) px, \(B=0.10\) m, \(d=20\) px, \(Z=5\) m. A 0.2 px disparity error implies about 0.05 m first-order range uncertainty, before calibration errors. The single Raspberry Pi camera is not a stereo system without a second viewpoint and geometric calibration.

## 3. Diffraction, sampling and Fourier optics
A clear circular pupil has Rayleigh angular scale \(1.22\lambda/D\). Its focal-plane first-zero Airy diameter is \(2.44\lambda N\). At 550 nm and f/4 this diameter is 5.37 µm. At an illustrative 2 µm pixel pitch this is 2.68 pixels, not a measurement of the actual camera. The incoherent diffraction cutoff is \(f_c=1/(\lambda N)\) in cycles per length; Nyquist is \(1/(2p)\). Pixel integration contributes a sinc aperture MTF.

For incoherent linear shift-invariant imaging, \(g=h*f+n\). In Fourier space \(G=HF+N\); the OTF is the normalized transform of the PSF and MTF its magnitude. The analytic diffraction MTF for a circular pupil is
$$\operatorname{MTF}(\nu)=\frac2\pi[\cos^{-1}\nu-\nu\sqrt{1-\nu^2}],\quad 0\le\nu\le1,$$
with zero beyond cutoff. The Gaussian approximation is \(\exp(-2\pi^2\sigma^2 f^2)\) with \(f\) in cycles/pixel and \(\sigma\) pixels. It is not the Airy function. An edge experiment estimates an edge-spread function (ESF); differentiation gives LSF and normalized Fourier magnitude gives MTF. Use raw linear measurements, sufficient samples, and independent repeated orientations. Gamma and sharpening can create misleading MTF.

## 4. Radiometric sensor characterization
A simple linear model is \(DN=b+K N_e+\epsilon\), with system gain \(K\) in DN/electron and bias \(b\). Independent shot, dark and read noise yield
$$\mathrm{SNR}=N_e/\sqrt{N_e+N_d+\sigma_{\rm read}^2}.$$
At \(N_e=1000\), \(N_d=20\), \(\sigma_{\rm read}=4\) electrons, SNR is about 31.07. For paired flat/dark frames, temporal variance is half the variance of frame differences. Subtract dark-pair variance from flat-pair variance and fit \(v_{\rm photo}=K\mu_{\rm photo}\) in the linear regime. The reciprocal \(1/K\) is electrons/DN. Saturation, fixed-pattern noise, gain changes, temperature and black-level processing affect the fit. The current script uses externally decoded, linear NPY arrays and does not certify EMVA compliance.

A simplified dynamic range in dB is \(20\log_{10}(N_{\rm sat}/\sigma_{\rm read})\), when both quantities use electrons and the relevant read-noise definition. Exposure sweeps should measure linearity, saturation and temporal noise independently, rather than estimating them from processed JPEGs.

## 5. Remote sensing and geospatial geometry
For a nadir camera above approximately level terrain, \(GSD=Hp/f\) with altitude \(H\), pixel pitch \(p\), focal length \(f\). At 100 m, 2 µm, 4 mm, the GSD is 0.05 m/pixel. It is a sample spacing, not optical resolution or geolocation accuracy. Oblique imaging, topography and rolling shutter change the geometry.

For surface reflectance \(\rho\), NDVI is
$$NDVI=(\rho_{NIR}-\rho_R)/(\rho_{NIR}+\rho_R).$$
If NIR=0.60 and red=0.20, NDVI=0.50. Let \(s=n+r\). The derivatives are \(\partial NDVI/\partial n=2r/s^2\), \(\partial NDVI/\partial r=-2n/s^2\). Uncertainty increases when the denominator is near zero; covariance must be included if bands share error sources. Use actual product scale/offset and cloud/shadow masks. Standard RGB cameras cannot infer calibrated NIR reflectance. A spectral band is a weighted integral of reflectance times the illumination and sensor spectral response; band ratios are not intrinsic material IDs.

Raster coordinates require a CRS, datum, affine transformation and consistent pixel convention. Reprojection changes covariance. Point clouds additionally need vertical datum and units; no unverified conversion between ellipsoidal and orthometric height.

## 6. Active LiDAR ranging and uncertainty
For a pulsed time-of-flight instrument in a medium with group refractive index \(n_g\),
$$R=\frac{c\Delta t}{2n_g},\quad \sigma_R\simeq\frac{c}{2n_g}\sigma_t.$$
A 100 ps round-trip timing jitter gives 14.99 mm one-standard-deviation range uncertainty in vacuum. It is not total accuracy. Delay calibration, clock drift, beam divergence, incidence angle, multipath, reflectivity, detector response and scanner/platform pose also contribute.

For range \(R\) and direction unit vector \(u(\theta,\phi)\), point coordinates satisfy \(p=o+Ru\). First-order covariance propagation uses \(C_p=J C_q J^\top\), with \(q\) including range, angles and platform parameters. An angular error \(\sigma_\theta\) produces transverse uncertainty approximately \(R\sigma_\theta\) in radians. At 100 m and 100 µrad, that contribution is 0.01 m. No active emitter construction is required; the Pi camera is passive. Use public point clouds or a certified unmodified eye-safe sensor, never a homemade laser ranging apparatus.

## 7. Terrain estimation and spatial validation
Vertical least squares predicts \(z=X\beta\), where a plane has columns \([1,x,y]\) and a quadratic adds \([x^2,xy,y^2]\). Solve via least squares/SVD, not explicit matrix inversion for ill-conditioned data. The robust Huber objective is quadratic for small residuals and linear for large residuals; iteratively reweighted least squares uses weights \(\min(1,k s/|r_i|)\). A perpendicular plane distance differs from the vertical residual, especially on slopes.

$$RMSE=\sqrt{\frac1N\sum_i(\hat z_i-z_i)^2},\qquad MAE=\frac1N\sum_i|\hat z_i-z_i|.$$
Bias is the signed mean residual. Adjacent points share terrain and acquisition effects; pointwise random splitting is optimistic. Use spatial blocks, a training exclusion buffer, identical held-out points and separate acquisitions for generalization. The first Autzen patch yielded plane RMSE 0.41775 m and quadratic RMSE 0.35758 m, a 14.40% relative improvement on this patch only. Absolute accuracy requires independently surveyed ground control.

## 8. Inverse problems and fusion
For registered sensor observations \(Y_i=H_i X+N_i\) with known blur and independent Gaussian noise, regularized least squares minimizes
$$J(X)=\sum_i\frac{\|H_iX-Y_i\|^2}{\sigma_i^2}+\alpha\|X\|^2.$$
Under periodic boundaries and convolutional PSFs, the Fourier solution is
$$\hat X(k)=\frac{\sum_i H_i^*(k)Y_i(k)/\sigma_i^2}{\sum_i|H_i(k)|^2/\sigma_i^2+\alpha}.$$
DC is unpenalized in the implementation. Regularization balances noise amplification and bias; tune on development scenes only. Model mismatch in PSF, registration, noise correlation and nonperiodic boundaries limits real performance. The verified synthetic benchmark used 10 development and 30 held-out seeds, with mean RMSE 0.040598 for PSF-aware reconstruction vs 0.049072 for inverse-variance averaging. The 17.3% reduction is not a physical sensor result.

## 9. State estimation and instrument control
State-space dynamics \(x_k=F x_{k-1}+w_k\), measurement \(z_k=H x_k+v_k\), with independent process/measurement covariances \(Q,R\), give
$$P_k^-=FP_{k-1}F^\top+Q,\quad K_k=P_k^-H^\top(HP_k^-H^\top+R)^{-1}.$$
Use the innovation to update the state and Joseph-form covariance for numerical stability. A PID controller has proportional, integral and derivative terms; derivative filtering, saturation and anti-windup matter in physical loops. Validate delay, plant dynamics and stability before applying feedback to hardware. This module provides foundations, not a deployed optical control system.

## 10. Uncertainty and experimental design
For a differentiable measurement \(y=f(q)\), \(u_y^2\simeq J C_q J^\top\). If inputs are independent, sum squared partial derivatives times variances. Systematic offsets do not vanish as \(1/\sqrt N\). Report calibration, repeatability, model discrepancy and uncertainty units separately. Verify with independent targets and scene-level resampling. Predeclare test splits, metrics, thresholds and handling of exclusions before examining results. Preserve negative outcomes.

## 11. Practical progression
1. Run simulation and tests; inspect numerical truth.
2. Record Raspberry Pi board, camera sensor, lens and software version; no hardware assumptions.
3. Capture 15–25 diverse checkerboard poses and at least five separate holdout poses; fixed focus and resolution.
4. Acquire linear raw dark/flat pairs at 8–12 levels, with matched metadata; repeat a different day.
5. Measure MTF with a diffuse high-contrast edge and documented linear images.
6. Analyze masked public surface-reflectance raster pairs.
7. Compare independent ground patches and surveyed controls where available.
8. Compare reconstruction on independent measured data with strong baselines and transparent uncertainty.

## References
- EMVA 1288: https://www.emva.org/standards-technology/emva-1288/
- JCGM uncertainty guides: https://www.bipm.org/en/committees/jc/jcgm/publications
- OpenCV calibration: https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html
- Raspberry Pi camera documentation: https://www.raspberrypi.com/documentation/computers/camera_software.html
- USGS Landsat and 3DEP: https://www.usgs.gov/landsat-missions ; https://www.usgs.gov/3d-elevation-program
- Copernicus Data Space: https://dataspace.copernicus.eu/
