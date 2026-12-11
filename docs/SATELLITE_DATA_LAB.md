# Satellite remote sensing: first real-data laboratory

## Objective
Generate a cloud-screened NDVI GeoTIFF from co-registered red and near-infrared surface reflectance. Compare spatial structure using an independent region, without treating NDVI as a direct species classification or vegetation health diagnosis.

## Choose one product
- Landsat 8/9 Collection 2 Level-2 surface reflectance: SR_B4 and SR_B5. USGS specifies reflectance = DN * 0.0000275 - 0.2 for these products. Confirm product metadata and quality masks. Source: https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-reflectance and https://www.usgs.gov/faqs/how-do-i-use-a-scale-factor-landsat-level-2-science-products
- Sentinel-2 L2A: B04 and B08 at 10 m nominal sampling. Use the actual product quantification value and band-specific additive offset where applicable. Do not apply Landsat coefficients to Sentinel data. Source: https://dataspace.copernicus.eu/

Use the product QA documentation to prepare a binary clear mask (1 usable, 0 invalid); exclude cloud, cloud shadow, fill and radiometrically saturated samples. The mask is not constructed automatically by raster.py. Check CRS, transform, dimensions, acquisition ID and the processing baseline.

## Example (Landsat 8/9 Collection 2)
    python raster.py SR_B4.tif SR_B5.tif --scale-red 0.0000275 --scale-nir 0.0000275 --offset-red -0.2 --offset-nir -0.2 --mask clear.tif --out runs/ndvi.tif

The code excludes negative reflectance values as a conservative quality choice, which can remove physically noisy dark-water or shadow pixels; report the exclusion fraction and compare to alternatives where scientifically appropriate. Crop to a modest region before analysis.

## Validation
1. Check three or more valid pixels against a hand calculation.
2. Record valid-pixel fraction, acquisition time, spatial extent, sensor, mask criteria and units.
3. Compare plausible vegetation/nonvegetation regions, noting confounders (season, moisture, view geometry, atmosphere).
4. Repeat on an independent scene or date; quantify uncertainty using spatial blocks rather than treating every pixel as independent.
5. Report bias sources and avoid claiming new ecological findings without ground truth.

## Further project
Compare an optical index with LiDAR-derived height in a co-registered, temporally compatible area. Define a hypothesis and split by scene. Terrain and canopy height require correct vertical datum and point classification. Cross-sensor correlation is not a causal relationship.
