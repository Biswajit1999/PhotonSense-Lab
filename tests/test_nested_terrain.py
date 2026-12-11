import unittest
import numpy as np
from nested_terrain import blocks,predict,evaluate
class NestedTests(unittest.TestCase):
    def test_no_leakage(self):
        x,y=np.meshgrid(np.linspace(0,30,30),np.linspace(0,30,30));xy=np.column_stack([x.ravel(),y.ravel()])
        for _,train,test in blocks(xy,np.array([30.,30.]),np.ones(len(xy),bool)):
            self.assertFalse(np.any(train&test))
            for _,tr,te in blocks(xy,np.array([30.,30.]),train):
                self.assertFalse(np.any((tr|te)&test))
    def test_plane(self):
        x,y=np.meshgrid(np.linspace(0,30,30),np.linspace(0,30,30));xy=np.column_stack([x.ravel(),y.ravel()]);z=1+xy[:,0]*.1-xy[:,1]*.2
        r=evaluate(np.column_stack([xy,z]),np.array([30.,30.]))
        self.assertEqual(r['n_test'],len(z));self.assertLess(r['rmse']['plane'],1e-10);self.assertLess(r['rmse']['nested'],1e-10)
    def test_idw_constant(self):
        a=np.random.default_rng(7).random((20,2))
        self.assertTrue(np.allclose(predict(a,np.ones(20)*3,a,'idw16',[1,1]),3))
