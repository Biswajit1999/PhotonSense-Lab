# PS-03 — frozen independent-acquisition transfer pilot (2026-12-11)

Previous PS-02 result selected fixed local_plane128 as a strong comparator on Autzen 2010. No new method is asserted. Test the unchanged eight fixed interpolators and two nested selectors on public COPC acquisitions Chicago Downtown, Copenhagen Kastellet, and Autzen 2023. Source catalog pages:
- https://pointcloud.org/datasets/chicago-downtown/
- https://pointcloud.org/datasets/copenhagen-kastellet/
- https://pointcloud.org/datasets/autzen-2023/

Each source supplies three preselected fractional bounding-box centers (.4,.4), (.5,.5), (.6,.6), patch side 30.48 m and requested COPC resolution 0.6096 m. Explicit projected horizontal and vertical CRS axes required, no guessed z units. Retain every failure; no replacement patches or data-driven geographic selection. Class 2 only, 300–25000 ground points and >=95% held-out coverage. Nonoverlap required. Frozen 3x3 folds and 1 m training exclusion buffer, same test points across methods, training-only nested selection. Equal-patch aggregation within source then equal-acquisition weighting across sources; require >=2 qualified patches per acquisition and >=2 acquisitions. Report paired differences nested_extended minus local_plane128 and descriptive range. At most three acquisitions cannot support a reliable generalization CI. No absolute survey accuracy claim, because targets remain withheld points from the same source.

Existing literature documents interpolation error and density effects: https://www.sciencedirect.com/science/article/pii/S0098300408002537 and https://www.mdpi.com/1999-4907/12/3/265. USGS public data access: https://registry.opendata.aws/usgs-lidar/. This external validation is a test of transfer, not proof of originality.

Execution outputs must be obtained from the workflow; no results prefilled.
