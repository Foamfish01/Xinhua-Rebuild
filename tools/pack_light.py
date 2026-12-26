"""Encode light data after running bake_light.py and panoramas.py -- sky."""
import sys
import shutil
import numpy as np
import cv2
from pathlib import Path
from PIL import Image, ImageFilter

root = Path(__file__).resolve().parents[1]
hd='--arc03' in sys.argv
if hd: cv2.setNumThreads(1)
src = root / 'build' / ('walk-hd' if hd else 'light')
dst = root / 'web' / 'world'
dst.mkdir(exist_ok=True, parents=True)
# A 48^3 RGB LUT with the scene's Blender view and exposure, red changing fastest.
lut = np.asarray(Image.open(src/'display.png').convert('RGB'))[::-1].copy()
assert lut.shape == (48, 48*48, 3)
(dst/'agx.rgb').write_bytes(lut.tobytes())
if not hd: Image.open(root/'build'/'sky.jpg').convert('RGB').save(dst/'daylight.webp', quality=91)

def filter_charts(encoded):
    # Filter each wall separately, extending its own border rather than
    # allowing neighbouring charts to bleed into window recesses.
    result = np.zeros_like(encoded)
    with np.load(src/'mapping.npz') as atlas:
        for key in atlas.files:
            uv = atlas[key][:,1:].reshape(-1,4,2)
            boxes = np.column_stack([np.floor(uv.min(1)), np.ceil(uv.max(1))]).astype(int)
            for x,y,u,v in boxes:
                crop = encoded[y:v,x:u].copy()
                smooth = cv2.GaussianBlur(crop,(5,5),1.02) if hd else cv2.GaussianBlur(crop,(15,15),3.0)
                # Keep the high contrast between open sky and cast shadow.
                if min(crop.shape[:2]) >= 6:
                    detail = cv2.medianBlur(crop, 3)
                    detail = cv2.GaussianBlur(detail, (5,5), 1.1)
                    smooth = cv2.addWeighted(smooth, .5 if hd else .79, detail, .5 if hd else .21, 0)
                pad = 2 if hd else 3
                result[y-pad:v+pad,x-pad:u+pad] = cv2.copyMakeBorder(
                    smooth,pad,pad,pad,pad,cv2.BORDER_REPLICATE)
    return result

for name in ['floor','walls']:
    raw = np.load(src/(name+'.npy'), mmap_mode='r')
    encoded = np.empty(raw.shape, np.uint8)
    for i in range(0,len(raw),256):
        light = raw[i:i+256].astype(np.float32)
        encoded[i:i+256] = np.rint(127.5*np.sqrt(np.clip(light,0,4))).astype(np.uint8)
    rgb = Image.fromarray(encoded[::-1].copy())
    # Suppress isolated high-energy samples without blurring contact shadows.
    if name == 'floor':
        rgb = Image.blend(rgb, rgb.filter(ImageFilter.MedianFilter(3)), .56 if hd else .75)
    else:
        rgb = Image.fromarray(filter_charts(encoded)[::-1].copy())
    path = dst/(name+'.webp')
    rgb.save(path, quality=94 if hd else 90, method=4)
    print(name, rgb.size, path.stat().st_size)

if hd:
    shutil.copyfile(src/'campus.xh', dst/'campus.xh')
