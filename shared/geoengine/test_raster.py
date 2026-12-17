import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from importlib.util import find_spec
from raster import load_geotiff

@unittest.skipUnless(find_spec("rasterio"),"optional rasterio unavailable")
class TestRaster(unittest.TestCase):
    def fixture(self,p,crs="EPSG:25832",nodata=None):
        import rasterio
        import numpy as np
        from rasterio.transform import from_origin
        with rasterio.open(p,"w",driver="GTiff",height=2,width=2,count=1,dtype="float32",crs=crs,transform=from_origin(500000,7000000,2,2),nodata=nodata) as ds:
            ds.write(np.array([[1,2],[3,4]],dtype="float32"),1)
    def test_roundtrip(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"fixture.tif"
            self.fixture(p)
            t,a=load_geotiff(p,vertical_datum="synthetic",source="fixture",license="original")
            self.assertEqual(t.heights,((1,2),(3,4)))
            self.assertEqual(t.spacing_m,2)
            self.assertEqual(t.crs,"EPSG:25832")
            self.assertEqual(a[2],500000)
    def test_geographic_rejected(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"fixture.tif"
            self.fixture(p,"EPSG:4326")
            with self.assertRaises(ValueError):
                load_geotiff(p,vertical_datum="synthetic",source="fixture",license="original")
    def test_nodata_rejected(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"fixture.tif"
            self.fixture(p,nodata=1)
            with self.assertRaises(ValueError):
                load_geotiff(p,vertical_datum="synthetic",source="fixture",license="original")
