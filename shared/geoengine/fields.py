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
    """
    u_grid: tuple
    v_grid: tuple
    spacing_m: float
    origin_xy: tuple = (0.0, 0.0)
    sample_mode: str = "cell_centre"  # or "corner"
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
        # Map world (x,y) to fractional grid indices
        fx = (x - ox) / self.spacing_m
        fy = (y - oy) / self.spacing_m
        if self.sample_mode == "cell_centre":
            fx -= 0.5
            fy -= 0.5
        return fx, fy

    def sample(self, x, y):
        """Nearest-neighbour sample. Bilinear can be added later."""
        if not (isfinite(x) and isfinite(y)):
            raise ValueError("nonfinite position")
        fx, fy = self._index(x, y)
        rows, cols = self.shape
        i = int(floor(fx + 0.5))
        j = int(floor(fy + 0.5))
        if not (0 <= i < cols and 0 <= j < rows):
            raise ValueError("position outside grid")
        return validate_velocity(self.u_grid[j][i], self.v_grid[j][i])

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
