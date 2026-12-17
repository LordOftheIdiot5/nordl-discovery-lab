"""Vector field primitives for currents, flows and transport.

Any object usable as a field must support:
    field(t, x, y) -> (u, v)
where (x, y) are local metric coordinates (metres), t is time (seconds),
and (u, v) are velocity components in the same units (m/s).

This is the shared Nordl contract used by drift, flow visualisation and
network calculation layers. Synthetic / research use only until calibrated.
"""
from dataclasses import dataclass
from math import isfinite, floor


def validate_velocity(u, v):
    if not (isfinite(u) and isfinite(v)):
        raise ValueError("nonfinite velocity")
    return u, v


@dataclass(frozen=True)
class GridVectorField:
    """Regular grid of velocity components aligned with local metric axes.

    u_grid / v_grid are row-major (y, x) tuples of floats.
    origin_xy is the (x, y) of the (0, 0) cell centre or corner — documented
    by sample_mode. spacing_m must match the terrain / domain spacing.

    interpolation: "bilinear" (default) or "nearest".
    """
    u_grid: tuple
    v_grid: tuple
    spacing_m: float
    origin_xy: tuple = (0.0, 0.0)
    sample_mode: str = "cell_centre"  # or "corner"
    interpolation: str = "bilinear"  # or "nearest"
    source: str = "synthetic"
    license: str = "original"

    def __post_init__(self):
        if not self.u_grid or not self.u_grid[0]:
            raise ValueError("empty grid")
        if len(self.u_grid) != len(self.v_grid):
            raise ValueError("u/v row mismatch")
        cols = len(self.u_grid[0])
        if any(len(r) != cols for r in self.u_grid) or any(len(r) != cols for r in self.v_grid):
            raise ValueError("ragged grid")
        if not isfinite(self.spacing_m) or self.spacing_m <= 0:
            raise ValueError("invalid spacing")
        if len(self.origin_xy) != 2 or not all(map(isfinite, self.origin_xy)):
            raise ValueError("invalid origin")
        if self.sample_mode not in ("cell_centre", "corner"):
            raise ValueError("sample_mode must be cell_centre or corner")
        if self.interpolation not in ("bilinear", "nearest"):
            raise ValueError("interpolation must be bilinear or nearest")
        if any(not isfinite(v) for row in self.u_grid for v in row):
            raise ValueError("nonfinite u")
        if any(not isfinite(v) for row in self.v_grid for v in row):
            raise ValueError("nonfinite v")
        if not self.source.strip() or not self.license.strip():
            raise ValueError("missing provenance")

    @property
    def shape(self):
        return len(self.u_grid), len(self.u_grid[0])

    def _index(self, x, y):
        ox, oy = self.origin_xy
        fx = (x - ox) / self.spacing_m
        fy = (y - oy) / self.spacing_m
        if self.sample_mode == "cell_centre":
            fx -= 0.5
            fy -= 0.5
        return fx, fy

    def _at(self, i, j):
        return self.u_grid[j][i], self.v_grid[j][i]

    def sample(self, x, y):
        if not (isfinite(x) and isfinite(y)):
            raise ValueError("nonfinite position")
        fx, fy = self._index(x, y)
        rows, cols = self.shape

        if self.interpolation == "nearest":
            i = int(floor(fx + 0.5))
            j = int(floor(fy + 0.5))
            if not (0 <= i < cols and 0 <= j < rows):
                raise ValueError("position outside grid")
            return validate_velocity(*self._at(i, j))

        # Bilinear: require the sample point to lie within the grid span
        # of node indices [0, cols-1] x [0, rows-1]
        if fx < 0 or fy < 0 or fx > cols - 1 or fy > rows - 1:
            raise ValueError("position outside grid")

        i0 = int(floor(fx))
        j0 = int(floor(fy))
        # Clamp upper index so the last cell still interpolates
        i0 = min(i0, cols - 2) if cols >= 2 else 0
        j0 = min(j0, rows - 2) if rows >= 2 else 0
        i1 = min(i0 + 1, cols - 1)
        j1 = min(j0 + 1, rows - 1)

        tx = fx - i0 if cols >= 2 else 0.0
        ty = fy - j0 if rows >= 2 else 0.0
        # When on the exact last node, floor put us on cols-1; keep weight 0
        if i0 == i1:
            tx = 0.0
        if j0 == j1:
            ty = 0.0

        u00, v00 = self._at(i0, j0)
        u10, v10 = self._at(i1, j0)
        u01, v01 = self._at(i0, j1)
        u11, v11 = self._at(i1, j1)

        u = (u00 * (1 - tx) * (1 - ty) + u10 * tx * (1 - ty)
             + u01 * (1 - tx) * ty + u11 * tx * ty)
        v = (v00 * (1 - tx) * (1 - ty) + v10 * tx * (1 - ty)
             + v01 * (1 - tx) * ty + v11 * tx * ty)
        return validate_velocity(u, v)

    def __call__(self, t, x, y):
        """Time-independent field; t is accepted for interface compatibility."""
        if not isfinite(t):
            raise ValueError("nonfinite time")
        return self.sample(x, y)


def constant_field(u, v):
    """Return a simple callable constant vector field."""
    validate_velocity(u, v)

    def field(t, x, y):
        if not all(map(isfinite, (t, x, y))):
            raise ValueError("nonfinite argument")
        return u, v

    return field
