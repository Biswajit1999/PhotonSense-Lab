import unittest
import numpy as np
from photon_transfer import pair_statistics,fit_gain

class PhotonTransferTests(unittest.TestCase):
    def test_synthetic_gain(self):
        rng=np.random.default_rng(2026)
        shape=(160,160); K=.5; read_dn=2.; bias=100.
        rows=[]
        for e in (100,300,600,1000,1800,2500):
            def dark(): return bias+rng.normal(0,read_dn,shape)
            def flat(): return dark()+K*rng.poisson(e,shape)
            rows.append(pair_statistics(flat(),flat(),dark(),dark(),4095))
        fit=fit_gain(rows)
        self.assertAlmostEqual(fit["gain_e_per_dn"],2.,delta=.15)
        self.assertAlmostEqual(fit["temporal_dark_noise_dn"],2.,delta=.15)
    def test_saturation(self):
        a=np.ones((20,20))*4095
        with self.assertRaises(ValueError): pair_statistics(a,a,a,a,4095)
