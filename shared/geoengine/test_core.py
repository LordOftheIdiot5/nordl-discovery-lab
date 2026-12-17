import unittest
from core import Terrain

def terrain(h=((0,3,0),(0,3,0),(0,3,0)),spacing=2):
    return Terrain(h,spacing,"synthetic","synthetic","fixture","original")

class TestTerrain(unittest.TestCase):
    def test_mesh(self):
        v,f=terrain().mesh()
        self.assertEqual(len(v),9)
        self.assertEqual(len(f),8)
        self.assertEqual(v[-1],(4,4,0))
        self.assertTrue(all(0<=i<len(v) for face in f for i in face))
    def test_barrier(self):
        self.assertEqual(terrain().connected_water(1,[(0,0)]),{(0,0),(1,0),(2,0)})
    def test_overtopping(self):
        self.assertEqual(len(terrain().connected_water(3,[(0,0)])),9)
    def test_dry(self):
        self.assertFalse(terrain().connected_water(-1,[(0,0)]))
    def test_monotonic(self):
        t=terrain()
        self.assertLessEqual(t.connected_water(0,[(0,0)]),t.connected_water(3,[(0,0)]))
    def test_invalid(self):
        for h,s in [((),1),(((1,),(1,2)),1),(((float("nan"),),),1),(((1,),),0)]:
            with self.assertRaises(ValueError): terrain(h,s)
    def test_seed(self):
        with self.assertRaises(ValueError): terrain().connected_water(1,[(9,9)])
    def test_duplicate_seed(self):
        self.assertEqual(terrain().connected_water(1,[(0,0),(0,0)]),terrain().connected_water(1,[(0,0)]))

if __name__=="__main__": unittest.main()
