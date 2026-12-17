"""Generate a synthetic Studio dataset without network access."""
import json
from math import sin,cos
from pathlib import Path
from core import Terrain
from scenario import compare
from export import export_obj

def build(destination):
    p=Path(destination)
    p.mkdir(parents=True,exist_ok=True)
    t=Terrain(tuple(tuple(round(x*.3+2*sin(y/5)*cos(x/8)-3,3) for x in range(32)) for y in range(32)),10,"synthetic","synthetic","generated fixture","original")
    seeds=[(y,0) for y in range(32)]
    v,f=t.mesh()
    data={"synthetic":True,"vertices":v,"faces":f,"scenarios":compare(t,[0,2,4,4.5,5,6],seeds)}
    (p/"studio-demo.json").write_text(json.dumps(data),encoding="utf-8")
    export_obj(t,p/"studio-demo.obj")
    return data

if __name__=="__main__":
    import sys
    build(sys.argv[1])
