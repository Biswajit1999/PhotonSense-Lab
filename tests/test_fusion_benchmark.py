import unittest
import numpy as np
from scipy.ndimage import gaussian_filter
from fusion_benchmark import fuse,scene,rmse
class FusionTests(unittest.TestCase):
    def test_constant(self):
        obs=np.ones((2,32,32))*2
        self.assertTrue(np.allclose(fuse(obs,[.8,2],[.1,.03],10),2))
    def test_noiseless_low_frequency(self):
        y,x=np.indices((64,64)); truth=.5+.2*np.sin(x*2*np.pi/64)
        a=np.array([gaussian_filter(truth,s,mode="wrap") for s in [.8,2.]])
        self.assertLess(rmse(truth,fuse(a,[.8,2.],[.01,.01],.01)),1e-6)
    def test_scene_reproducible(self):
        self.assertTrue(np.array_equal(scene(7)[1],scene(7)[1]))
    def test_bad_noise(self):
        with self.assertRaises(ValueError): fuse(np.ones((2,16,16)),[1,2],[0,.1],1)
