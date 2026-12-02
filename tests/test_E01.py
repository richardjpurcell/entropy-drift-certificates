import sys
from pathlib import Path
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from run_E01 import target_metrics, wilson, bootstrap_mean, binom_upper, tail_screen


class E01Tests(unittest.TestCase):
    def test_first_crossing_and_censor(self):
        H=np.array([[3,2,1,3],[3,3,3,2],[3,3,3,3],[1,3,3,3]])
        d=np.array([[1,2,0],[1,1,1],[2,2,2],[1,1,1]])
        v=target_metrics(H,d,2,2)
        np.testing.assert_array_equal(v['hit'],[1,3,4,0])
        np.testing.assert_array_equal(v['reached'],[True,True,False,True])
        np.testing.assert_array_equal(v['restricted'],[1,3,3,0])
        np.testing.assert_array_equal(v['attempts'],[2,6,6,0])
        np.testing.assert_array_equal(v['delivered'],[1,3,6,0])
        np.testing.assert_array_equal(v['exposure'],[3,9,9,0])

    def test_paired_bootstrap_constant(self):
        rng=np.random.default_rng(123)
        ind=rng.integers(0,4,size=(200,4))
        self.assertEqual(bootstrap_mean(np.full(4,-2.),ind),(-2.,-2.))

    def test_intervals(self):
        self.assertAlmostEqual(wilson(0,100)[0],0.)
        self.assertAlmostEqual(wilson(100,100)[1],1.)
        self.assertAlmostEqual(binom_upper(0,100),1-.025**.01)
        self.assertEqual(binom_upper(100,100),1.)
        self.assertAlmostEqual(binom_upper(1,2),.975**.5)

    def test_tail_screen(self):
        a=np.full(1000,30); reached=np.ones(1000,dtype=bool)
        self.assertTrue(tail_screen(a,reached,50,1,2)['bound_alarm'])
        self.assertTrue(tail_screen(a,reached,50,45,50)['bound_alarm'])
        self.assertFalse(tail_screen(a,reached,50,1,float('inf'))['bound_alarm'])
        self.assertGreater(tail_screen(a,reached,50,1,40)['survivor_upper_975'],0.)

if __name__=='__main__': unittest.main()
