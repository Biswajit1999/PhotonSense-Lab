import unittest
import numpy as np
from terrain_validation import blocked_validate, metric_points, fit, design
class TerrainValidationTests(unittest.TestCase):
    def test_plane_holdout(self):
        x,y=np.meshgrid(np.linspace(0,30,30),np.linspace(0,30,30))
        pts=np.column_stack([x.ravel(),y.ravel(),(1+x*.1-y*.2).ravel()])
        result,_=blocked_validate(pts,[30,30])
        self.assertEqual(len(result["folds"]),9); self.assertAlmostEqual(result["coverage"],1)
        self.assertLess(result["models"]["plane"]["rmse_m"],1e-10)
    def test_robust_outlier(self):
        rng=np.random.default_rng(3); xy=rng.uniform(-1,1,(300,2)); z=1+2*xy[:,0]-xy[:,1]
        bad=z.copy(); bad[:30]+=30
        a=design(xy,"plane")
        self.assertLess(np.mean(np.abs(a@fit(xy,bad,"robust_plane")-z)),np.mean(np.abs(a@fit(xy,bad,"plane")-z)))
    def test_units(self):
        xyz=np.tile([10.,20.,100.],(100,1)); c=np.full(100,2)
        m={"axes":[{"unit":"foot","unit_conversion":.3048},{"unit":"foot","unit_conversion":.3048},{"unit":"US survey foot","unit_conversion":1200/3937}],"bounds_native":[0,0,100,100]}
        pts,w=metric_points(xyz,c,m)
        self.assertAlmostEqual(pts[0,2],100*1200/3937); self.assertAlmostEqual(w[0],30.48)
