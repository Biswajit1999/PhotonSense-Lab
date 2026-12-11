import unittest
from terrain_replication import PATCHES,aggregate
class ReplicationTests(unittest.TestCase):
    def test_empty(self): self.assertEqual(aggregate([{'status':'FAILED'}])['n_success'],0)
    def test_equal_patch_weight(self):
        records=[{'status':'SUCCESS','models':{'plane':{'rmse_m':p},'robust_plane':{'rmse_m':p},'quadratic':{'rmse_m':q}}} for p,q in [(1,.5),(2,3)]]
        a=aggregate(records);self.assertEqual(a['quadratic_better_patches'],1);self.assertAlmostEqual(a['mean_paired_difference_m'],.25)
    def test_disjoint_patches(self):
        self.assertEqual(len(PATCHES),4)
        for x in PATCHES.values(): self.assertEqual(x[2]-x[0],100);self.assertEqual(x[3]-x[1],100)
