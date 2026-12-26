"""Pack the six material pairs embedded by Arc 03 into a WebGL array.
All distances are metres. Each 512-square slice repeats once per metre.
The last slice is a procedural coverage mask for crossed leaf clusters.
"""
from pathlib import Path
import numpy as np
import cv2, sys
from math import sin,cos,pi
from PIL import Image
root=Path(__file__).resolve().parents[1]
source=root/'build'/'walk-hd'
out=root/'web'/'world'
size=512
families=('ceramic','stucco','stone','metal','asphalt','roof')

def load(p):
    a=cv2.imdecode(np.fromfile(p,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
    assert a.shape[:2]==(1024,1024)
    return cv2.resize(a.astype('f'),(size,size),interpolation=cv2.INTER_AREA)

def finish(kind):
    # Blender stores a tangent normal as OpenGL unsigned 16-bit RGB.
    # Use the two signed slopes and reserve blue for roughness.
    n=load(source/'maps'/(kind+'_N.png'))[:,:,::-1]/32767.5-1.
    r=load(source/'maps'/(kind+'_R.png'))
    assert n[:,:,2].min()>.6 and r.min()>0 and r.max()<255
    a=np.stack([128+n[:,:,0]*640.,128+n[:,:,1]*640.,r],axis=-1)
    return np.rint(a[::-1]).clip(0,255).astype(np.uint8)

def canopy():
    rng=np.random.default_rng(913)
    rnd=rng.uniform
    tile=np.zeros((1024,1024,3),np.uint8)
    center=np.array([512.,512.])
    def unit(t):return np.array([cos(t),sin(t)])
    def leaf(p,theta,length):
        a=unit(theta);b=unit(theta+pi*.5)
        end=p+a*length
        half=length*rnd(.18,.33)
        mid=p+a*(.49*length)
        light=int(rnd(87,220))
        for side in (-1,1):
            points=[p,mid-a*length*.23+b*side*half*.71,mid+b*side*half,end-a*length*.24+b*side*half*.61,end]
            cv2.fillConvexPoly(tile,np.int32(points),(255,light+side*10,137+side*42),lineType=cv2.LINE_AA)
    # Interleaved, curved shoots, with alternate smaller leaves at their tips.
    for j in range(27):
        angle=j*2.399963+rnd(-.24,.24)
        reach=rnd(260,454)
        p=center+rnd(-39,39,2)
        turn=rnd(-.35,.35)
        for i in range(8):
            a=angle+turn*i/8+rnd(-.22,.22)
            q=p+unit(a)*reach/8
            cv2.line(tile,tuple(np.int32(p)),tuple(np.int32(q)),(252,68,128),max(2,8-i),cv2.LINE_AA)
            for side in (-1,1):
                b=a+side*rnd(.54,1.47)
                start=p+(q-p)*rnd(.1,.86)
                r=start+unit(b)*rnd(25,85)*(1.-.05*i)
                cv2.line(tile,tuple(np.int32(start)),tuple(np.int32(r)),(250,99,128),2,cv2.LINE_AA)
                leaf(r,b,rnd(37,85)*(1.-.03*i))
                for d in (-1,1):
                    leaf((start+r)*.5,b+d*rnd(.54,1.24),rnd(32,76))
            p=q
    radius=np.linalg.norm((np.indices((1024,1024)).transpose(1,2,0)-512)/512.,axis=-1)
    tile[:,:,0]=(tile[:,:,0]*np.clip((.986-radius)*18.,0.,1.)).astype('B')
    tile=cv2.resize(tile,(size,size),interpolation=cv2.INTER_AREA)
    mask=tile[:,:,0]>123
    print('leaf coverage',mask.mean())
    assert .27<mask.mean()<.86
    return tile

def run():
    maps=np.vstack([finish(k) for k in families]+[canopy()])
    file=out/'detail.png'
    Image.fromarray(maps).save(file,compress_level=8)
    assert np.array_equal(maps,np.asarray(Image.open(file)))
    print('material array RGB',maps.shape,file.stat().st_size)

if __name__=='__main__':
    run()
