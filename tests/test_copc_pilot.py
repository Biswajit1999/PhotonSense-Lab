import unittest
import numpy as np
from copc_pilot import summarize
class CopcPilotTests(unittest.TestCase):
    def test_ground_plane(self):
        x,y=np.meshgrid(np.arange(5.),np.arange(5.))
        a=np.column_stack([x.ravel(),y.ravel(),(2*x-y+4).ravel()])
        c=np.full(len(a),2)
        d=summarize(a,c,[0,0,4,4])
        self.assertEqual(d["ground_points"],25)
        self.assertAlmostEqual(d["sampled_points_per_native_xy_squared"],25/16)
        self.assertLess(d["ground_plane_vertical_residual_rms_native"],1e-10)
    def test_empty(self):
        with self.assertRaises(ValueError): summarize(np.empty((0,3)),[],[0,0,1,1])
    def test_mixed_class(self):
        a=np.array([[0,0,1],[1,1,3],[2,2,5]])
        d=summarize(a,[2,5,5],[0,0,2,2])
        self.assertEqual(d["classes"],{"2":1,"5":2})
        self.assertNotIn("ground_plane_vertical_residual_rms_native",d)
