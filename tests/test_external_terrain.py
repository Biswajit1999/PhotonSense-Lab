import unittest
import numpy as np
from external_terrain import patch_bounds,aggregate,SIDE_M,scales
from pyproj import CRS
class ExternalTerrainTests(unittest.TestCase):
    def test_metric_bounds(self):
        b=patch_bounds(np.array([0,0,0]),np.array([1000,1000,100]),np.array([.3048,.3048,1.]),(.5,.5))
        self.assertTrue(np.allclose((b[1]-b[0])*.3048,SIDE_M))
    def test_no_vertical_assumption(self):
        with self.assertRaises(ValueError):scales(CRS.from_epsg(26910))
    def test_acquisition_weighting(self):
        rr=[]
        for name,n,v in [('chicago',3,1.),('copenhagen',2,3.)]:
            for i in range(n):rr.append(dict(status='SUCCESS',acquisition=name,coverage=1,n_test=100,rmse={'nested_extended':v,'local_plane128':v+1}))
        a=aggregate(rr);self.assertEqual(a['n_acquisitions'],2);self.assertEqual(a['equal_acquisition_mean_rmse_m']['nested_extended'],2)
