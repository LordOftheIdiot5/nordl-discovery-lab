"""Synthetic, local-first terrain primitives; no archaeological inference."""
from dataclasses import dataclass
from math import isfinite
from collections import deque

@dataclass(frozen=True)
class Terrain:
    heights: tuple
    spacing_m: float
    crs: str
    vertical_datum: str
    source: str
    license: str

    def __post_init__(self):
        if not self.heights or not self.heights[0]:
            raise ValueError("empty terrain")
        if any(len(r) != len(self.heights[0]) for r in self.heights):
            raise ValueError("ragged terrain")
        if not isfinite(self.spacing_m) or self.spacing_m <= 0:
            raise ValueError("invalid spacing")
        if any(not isfinite(v) for r in self.heights for v in r):
            raise ValueError("invalid elevation")
        if not all(s.strip() for s in (self.crs,self.vertical_datum,self.source,self.license)):
            raise ValueError("missing provenance")

    def mesh(self):
        rows, cols = len(self.heights), len(self.heights[0])
        vertices = [(x*self.spacing_m,y*self.spacing_m,z) for y,r in enumerate(self.heights) for x,z in enumerate(r)]
        faces = []
        for y in range(rows-1):
            for x in range(cols-1):
                a=y*cols+x
                faces.extend([(a,a+1,a+cols),(a+1,a+cols+1,a+cols)])
        return vertices,faces

    def connected_water(self, level, seeds):
        """Four-neighbour inundation, explicit water seeds, no flow dynamics."""
        if not isfinite(level):
            raise ValueError("invalid level")
        rows,cols=len(self.heights),len(self.heights[0])
        wet=set()
        queue=deque()
        for y,x in seeds:
            if not (0<=y<rows and 0<=x<cols):
                raise ValueError("invalid seed")
            if self.heights[y][x]<=level and (y,x) not in wet:
                wet.add((y,x))
                queue.append((y,x))
        while queue:
            y,x=queue.popleft()
            for a,b in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                if 0<=a<rows and 0<=b<cols and (a,b) not in wet and self.heights[a][b]<=level:
                    wet.add((a,b))
                    queue.append((a,b))
        return frozenset(wet)
