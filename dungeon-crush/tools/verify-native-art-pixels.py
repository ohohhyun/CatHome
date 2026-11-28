#!/usr/bin/env python3
"""Reproduce opaque RGB preservation against saved original generator PNGs.

Only source files are read. No scaling, editing, network, or image generation.
"""
from pathlib import Path
import argparse, hashlib, json
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(report,raw_dir):
    total=0
    for look in report['looks']:
        path=ROOT/look['file'];assert sha(path)==look['packedSha256'],path
        atlas=np.array(Image.open(path).convert('RGBA'))
        assert max(atlas.shape[:2])<=4096
        raws={}
        for source in look['rawFiles']:
            path=raw_dir/source['file'];assert sha(path)==source['sha256'],path
            raws[source['sha256']]=np.array(Image.open(path).convert('RGBA'))
        for frame in look['frames']:
            x,y,w,h=frame['packedRect'];rx,ry,rw,rh=frame['rawBox']
            a=atlas[y+10:y+h-10,x+10:x+w-10];b=raws[frame['rawSha256']][ry:ry+rh,rx:rx+rw]
            assert a.shape==b.shape,(look['id'],frame['index'])
            opaque=a[:,:,3]>200;assert int(opaque.sum())==frame['opaquePixelsCompared']
            assert np.array_equal(a[:,:,:3][opaque],b[:,:,:3][opaque]),(look['id'],frame['index'])
            total+=int(opaque.sum())
    print('PASS:',len(report['looks']),'native atlases;',total,'opaque source RGB pixels unchanged; no invented image detail')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--raw-dir',required=True,type=Path);p.add_argument('--report',type=Path,default=ROOT/'art-source/anatomy2206-native-pixel-restoration.json');a=p.parse_args();verify(json.loads(a.report.read_text()),a.raw_dir)
