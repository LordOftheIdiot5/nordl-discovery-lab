"""Optional raster adapter. Reject unsupported grids rather than silently distort."""
from core import Terrain
from math import isclose

def load_geotiff(path, *, vertical_datum, source, license):
    import rasterio
    with rasterio.open(path) as ds:
        if not ds.crs or not ds.crs.is_projected:
            raise ValueError("projected CRS required")
        if ds.crs.linear_units.lower() not in ("metre","meter","m"):
            raise ValueError("metric CRS required")
        t=ds.transform
        if t.b != 0 or t.d != 0 or t.a <= 0 or t.e >= 0 or not isclose(t.a,-t.e):
            raise ValueError("north-up square pixels required")
        if ds.count != 1:
            raise ValueError("single band required")
        a=ds.read(1,masked=True)
        if a.mask.any():
            raise ValueError("nodata requires explicit preprocessing")
        terrain=Terrain(tuple(tuple(float(v) for v in row) for row in a),t.a,ds.crs.to_string(),vertical_datum,source,license)
        return terrain, tuple(t)
