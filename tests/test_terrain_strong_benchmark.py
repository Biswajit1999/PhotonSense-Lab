import unittest
import numpy as np
from terrain_strong_benchmark import local,predict,blocks
class StrongBaselineTests(unittest.TestCase):
    def test_constant(self):
        rng=np.random.default_rng(2);x=rng.random((150,2));t=rng.random((20,2))
        self.assertTrue(np.allclose(local(x,np.ones(150)*7,t,128,True),7))
    def test_local_plane(self):
        rng=np.random.default_rng(8);x=rng.random((150,2));t=rng.random((20,2));z=3+x[:,0]-2*x[:,1]
        self.assertLess(np.max(np.abs(local(x,z,t,128,True)-(3+t[:,0]-2*t[:,1]))),1e-3)
    def test_no_leakage(self):
        x,y=np.meshgrid(np.linspace(0,30,30),np.linspace(0,30,30));xy=np.column_stack([x.ravel(),y.ravel()]);w=np.array([30.,30.])
        for _,tr,te in blocks(xy,w,np.ones(len(xy),bool)):
            for _,a,b in blocks(xy,w,tr):self.assertFalse(np.any((a|b)&te))
