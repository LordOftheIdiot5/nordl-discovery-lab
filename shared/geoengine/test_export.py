import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from core import Terrain
from export import export_obj

class TestExport(unittest.TestCase):
    def test_obj(self):
        t=Terrain(((0,1),(2,3)),2,"synthetic","synthetic","fixture","original")
        with TemporaryDirectory() as d:
            p=Path(d)/"mesh.obj"
            self.assertEqual(export_obj(t,p),(4,2))
            lines=p.read_text().splitlines()
            self.assertEqual(lines[1],"v 0 0 0")
            self.assertEqual(lines[-2],"f 1 2 3")
            self.assertEqual(lines[-1],"f 2 4 3")
