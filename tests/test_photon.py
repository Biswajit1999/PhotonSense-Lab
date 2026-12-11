import unittest
import numpy as np
from simulate import tof_range,gsd,gaussian_mtf,snr,C
from raster import ndvi
from pointcloud import fit_plane
class TestPhoton(unittest.TestCase):
    def test_range(self): self.assertAlmostEqual(float(tof_range(2/C)),1)
    def test_gsd(self): self.assertAlmostEqual(gsd(100,2e-6,4e-3),.05)
    def test_mtf(self): self.assertAlmostEqual(float(gaussian_mtf(0,2)),1)
    def test_snr(self): self.assertAlmostEqual(float(snr(100,0,0)),10)
    def test_ndvi(self):
        self.assertAlmostEqual(float(ndvi(.2,.6)),.5)
        self.assertTrue(np.isnan(ndvi(0,0)))
    def test_plane(self):
        x,y=np.meshgrid(np.arange(4),np.arange(4))
        xyz=np.column_stack([x.ravel(),y.ravel(),(2*x+3*y+1).ravel()])
        _,_,r=fit_plane(xyz); self.assertLess(np.max(np.abs(r)),1e-10)
if __name__=='__main__': unittest.main()
