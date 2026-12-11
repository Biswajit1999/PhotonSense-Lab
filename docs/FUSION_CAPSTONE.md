# Optical fusion benchmark: controlled research experiment

## Question
When two co-registered images have different known point spread functions and noise levels, can a regularized PSF-aware estimator improve reconstructed image error over direct averaging? This is a standard inverse-problem comparison, not a novelty claim.

## Model
In the Fourier domain Y_i=H_i X+N_i. For independent Gaussian white noise with known variance, estimate X by minimizing sum_i ||H_i X-Y_i||²/sigma_i² + alpha ||X||² (with unpenalized DC). The solution is sum_i H_i*Y_i/sigma_i² divided by sum_i |H_i|²/sigma_i²+alpha. A sampled Gaussian convolution under periodic boundaries defines H_i. We compare simple mean, inverse-variance weighting without blur correction, and regularized PSF-aware fusion.

## Experimental design
Use ten fixed development seeds to select alpha from [0.1,1,3,10,30,100,300] by mean scene RMSE. Freeze alpha and compare methods on thirty disjoint test seeds. Generate two views of each synthetic scene with PSF sigma 0.8 and 2.1 pixels and noise sigma 0.09 and 0.03. Bootstrap paired scene-level RMSE differences with 2,000 seeded draws; negative PSF-aware minus baseline differences favor the PSF-aware method. The development and test scenes share a simulator, so this does not demonstrate external validity. No tuning on the test seeds.

    python fusion_benchmark.py --out runs/fusion

Next gate: estimate actual sensor PSFs and variance from independently calibrated data; model nonperiodic boundaries, registration uncertainty and noise correlation. Compare to strong deconvolution baselines on public scenes with independent reference imagery. Physical camera experiments require actual Pi captures. No claims of a novel sensor or publishable superiority based on this controlled model alone.
