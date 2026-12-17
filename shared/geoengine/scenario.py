"""Deterministic scenario comparison, not probabilistic forecasting."""
from math import isfinite

def compare(terrain, levels, seeds):
    levels=tuple(levels)
    seeds=tuple(seeds)
    if not levels or any(not isfinite(x) for x in levels):
        raise ValueError("finite levels required")
    results=[]
    for level in sorted(set(levels)):
        wet=terrain.connected_water(level,seeds)
        results.append({"level_m":level,"wet_cells":len(wet),"area_m2":len(wet)*terrain.spacing_m**2})
    return results
