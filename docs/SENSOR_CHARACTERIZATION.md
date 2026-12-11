# Practical photon-transfer analysis

## Aim
Estimate conversion gain (electrons per DN) and temporal dark noise using paired linear flat and dark frames. This is an EMVA-inspired teaching experiment, not a claim of formal standards compliance.

## Physical model
For a linear sensor with system gain K (DN/electron), Poisson photoelectrons have variance equal to their mean. The dark-corrected temporal variance in DN^2 is approximately K times the dark-corrected mean in DN. Thus gain in electrons/DN is 1/K.

Take two flat frames F1,F2 at each illumination/exposure setting and two dark frames D1,D2 at the same setting. Define the signal as mean((F1+F2-D1-D2)/2). Estimate temporal variances as half of the sample variance of F1-F2 and D1-D2, then subtract the dark variance. Pair differencing reduces fixed spatial pattern under stable conditions. It does not remove illumination drift, changing focus, nonlinearity, or correlated readout effects.

## Equipment and acquisition

- Supported Raspberry Pi and camera module, actual sensor model to be recorded.
- Stable diffuse light, opaque lens cap, tripod, fixed focus; avoid lasers and sunlight.
- Use raw, linear sensor samples with the same Bayer channel and ROI for all frames. A demosaiced, gamma-encoded or denoised JPEG is not a valid input.
- Keep analog gain, digital gain, sensor mode, illumination and temperature stable; retain exposure metadata.
- Select 8–12 illumination levels or exposures below saturation, plus matched dark pairs. Repeat the experiment on a different day.
- Keep all original DNGs. The repository expects externally decoded NPY arrays; it does not implement a DNG decoder. Record decoder version, black-level handling and Bayer extraction.
- Establish a fixed saturation DN and preselect a linear range before fitting.

## Running
Create manifest.csv with columns flat1,flat2,dark1,dark2. Each path must point to a 2D NPY file containing identical linear pixel units and a fixed ROI. Relative paths are resolved from the manifest.

    python photon_transfer.py manifest.csv --saturation-dn 4095 --out runs/ptc

4095 is only an illustrative 12-bit threshold. Use your actual sensor/decoder output range. Inspect the curve; do not infer a trustworthy gain when the fit is poor or when the sensor is nonlinear. The provided routine uses an unweighted through-origin fit to dark-corrected variances; formal regression uncertainty does not include model/systematic error. Noise measured from matched dark pairs includes exposure-dependent dark-current contributions; it is not pure read noise unless appropriate near-zero exposure measurements support that interpretation.

## References
EMVA 1288 standard overview: https://jiia.org/mv_dl/emva1288/
Raspberry Pi camera software: https://www.raspberrypi.com/documentation/computers/camera_software.html
