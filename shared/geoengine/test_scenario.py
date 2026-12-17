import unittest
from core import Terrain
from scenario import compare

class TestScenario(unittest.TestCase):
    def setUp(self):
        self.t=Terrain(((0,2,0),(0,2,0)),5,"synthetic","synthetic","fixture","original")
    def test_area(self):
        self.assertEqual(compare(self.t,[2,0],[(0,0)]),[{"level_m":0,"wet_cells":2,"area_m2":50},{"level_m":2,"wet_cells":6,"area_m2":150}])
    def test_generator(self):
        self.assertEqual(len(compare(self.t,[0,1],iter([(0,0)]))),2)
    def test_invalid(self):
        for levels in ([],[float("inf")]):
            with self.assertRaises(ValueError): compare(self.t,levels,[(0,0)])
