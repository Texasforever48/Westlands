"""Bake a single three-dimensional view. Usage: work/py -B game/road.py 13 [ao_samples]"""
import atlas, sys, json, importlib
from pathlib import Path
import numpy as np
i=int(sys.argv[1])
assert 13<=i<=24
mod=importlib.import_module('road_'+('west','middle','east')[(i-13)//4])
pose=mod.build(i)
eye,focus,fov,light,pan,sea=pose
assert 0<=int(light)<5 and float(fov)>10 and len(eye)==len(focus)==len(pan)==3
assert np.isfinite([eye,focus,pan]).all()
prefix='Road%d'%i
atlas.dest=atlas.root/'build'/'road'/'assets'
atlas.dest.mkdir(parents=True,exist_ok=True)
atlas.generate(prefix,int(sys.argv[2]) if len(sys.argv)>2 else 26)
data=dict(eye=list(map(float,eye)),focus=list(map(float,focus)),lens=float(fov),light=int(light),slide=list(map(float,pan)),sea=bool(sea))
(atlas.dest/(prefix+'.json')).write_text(json.dumps(data))
print(prefix,data)
