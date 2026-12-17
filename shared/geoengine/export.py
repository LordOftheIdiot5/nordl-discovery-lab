"""Portable local-coordinate OBJ export."""
from pathlib import Path

def export_obj(terrain, destination):
    vertices, faces = terrain.mesh()
    lines = ["# GeoEngine local metric offsets; not georeferenced"]
    lines.extend(f"v {x:.9g} {z:.9g} {-y:.9g}" for x,y,z in vertices)
    lines.extend("f " + " ".join(str(i+1) for i in face) for face in faces)
    Path(destination).write_text("\n".join(lines)+"\n",encoding="utf-8")
    return len(vertices),len(faces)
