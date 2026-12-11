# Laboratory architecture

![Measurement pipeline](figures/workflow.png)

The camera path is a passive optical imaging instrument. The LiDAR path initially uses analytic simulations and public point clouds. A camera alone does not measure active time of flight.

| Measurement | Acquisition | Calibration | Validation |
|---|---|---|---|
| Camera geometry | Checkerboard images | Intrinsics/distortion | Separate views + dimensional target |
| Sensor radiometry | Paired linear flats and darks | Gain and temporal noise | Repeat independent session |
| Satellite reflectance | Calibrated bands and QA masks | Scale/offset and co-registration | Hand-computed sample, scene-level checks |
| LiDAR geometry | Public point cloud | Units, datum, classification | Surveyed reference or independent data |
| Cross-sensor fusion | Aligned optical and elevation data | PSF, spatial alignment, uncertainty | Held-out scenes |

Each experiment needs a raw-data checksum, settings, units, uncertainty and evidence level. See MANUAL.md, EXPERIMENTS.md and SENSOR_CHARACTERIZATION.md.
