"""Deterministic, per-quad UV charts for Cycles and the web mesh exporter."""
import numpy as np
import sys
HD = '--arc03' in sys.argv

SIZE = 4096
EXCLUDE = ('枝叶 •', '花序 •', '紫薇 •', 'Context', 'Tree study', 'Street plane tree', 'Court | layered',
           'Plinth', 'Diamond', 'Oval', 'Campus base', 'Pitch', 'Setting',
           'Front / fired', 'East end / solid', 'Entrance vestibule / brick',
           'Shenggong | rear fired', 'Seasonal')

def charts(scene):
    items = []
    for o in scene.objects:
        if o.type != 'MESH' or o.hide_render or (o.name.startswith(EXCLUDE) or o.data.name.startswith(EXCLUDE)):
            continue
        m = o.data
        if HD and o.name.startswith(('远处街区', '外围街区', '校外', '街坊', '03 · 远景', '03 · 街坊', '03 · 北侧原树位')): continue
        n = len(m.polygons)
        area = np.empty(n, np.float32)
        m.polygons.foreach_get('area', area)
        count = np.empty(n, np.int32)
        m.polygons.foreach_get('loop_total', count)
        take = np.flatnonzero((count == 4) & (area > .15))
        if not len(take):
            continue
        first = np.empty(n, np.int32)
        m.polygons.foreach_get('loop_start', first)
        idx = np.empty(len(m.loops), np.int32)
        m.loops.foreach_get('vertex_index', idx)
        v = np.empty(len(m.vertices)*3, np.float32)
        m.vertices.foreach_get('co', v)
        mat = np.array(o.matrix_world)
        v = v.reshape(-1,3) @ mat[:3,:3].T + mat[:3,3]
        pos = v[idx[first[take,None] + np.arange(4)]]
        e = pos[:,1] - pos[:,0]
        g = pos[:,3] - pos[:,0]
        w, h = np.linalg.norm(e,axis=1), np.linalg.norm(g,axis=1)
        normal = np.cross(e,g)
        norm = np.maximum(1e-8, np.linalg.norm(normal,axis=1))
        normal /= norm[:,None]
        center = pos.mean(1)
        # Keep masonry, piers, columns and deep soffits. Very thin details get
        # their lighting from the runtime sky and filtered directional shadow.
        ok = ((np.minimum(w,h) > .097) & (norm > .15) &
              (center[:,2] > .14) & (center[:,2] < (45. if HD else 37.)) &
              ((normal[:,2] < .92) | (center[:,2] < (42. if HD else 8.))) &
              (np.linalg.norm(pos[:,2]+pos[:,0]-pos[:,1]-pos[:,3],axis=1) < .16))
        for k in np.flatnonzero(ok):
            # Prioritize ground-level detail, especially near the gate.
            x,y,z = center[k]
            density = (1.25 if z < 12 else .78) * (1.24 if x < 5 and y < -15 else 1.)
            if HD:
                if z < 5.7: density *= 1.25
                if z > 15 and normal[k,2] > .91: density *= .52
                if 6 < z <= 12: density *= .73
                if z > 12: density *= .75
                if min(w[k],h[k]) < .24 and z>5: density *= .6
                if max(w[k],h[k]) > 80: density *= .5
            xyz = pos[k] + .004*normal[k]
            items.append((o.name, int(first[take[k]]), xyz, w[k]*density, h[k]*density))
    return items

def pack(items):
    pad = 2 if HD else 3
    for scale in ([14,13,12,11,10,9] if HD else []) + [8,7.5,7,6.5,6,5.5,5,4.5,4,3.5,3,2]:
        # Pad each chart, rotate taller ones, pack equal-height shelves.
        extents = [(max(2,int(np.ceil(w*scale))),max(2,int(np.ceil(h*scale)))) for _,_,_,w,h in items]
        order = sorted(range(len(items)), key=lambda i: min(extents[i]), reverse=True)
        x = y = height = 0
        charts = []
        for i in order:
            w,h = extents[i]
            a,b = max(w,h)+2*pad,min(w,h)+2*pad
            if x+a > SIZE:
                x, y, height = 0, y+height, 0
            if y+b > SIZE or a > SIZE:
                break
            l,r = x+pad+.5, x+a-pad-.5
            lo,hi = y+pad+.5,y+b-pad-.5
            uv = [(l,lo),(r,lo),(r,hi),(l,hi)] if w >= h else [(l,lo),(l,hi),(r,hi),(r,lo)]
            charts.append((i,uv))
            height = max(height,b)
            x += a
        else:
            print('Light atlas',len(items),'charts, scale',scale,'height',y+height,flush=True)
            return charts
    raise RuntimeError('Light atlas overflow')

def layout(scene, cache):
    items = charts(scene)
    verts, faces, uvs = [], [], []
    mapping = {}
    for i,uv in pack(items):
        name, start, points, _, _ = items[i]
        offset = len(verts)
        verts.extend(points.tolist())
        faces.append((offset,offset+1,offset+2,offset+3))
        uvs.extend(uv)
        mapping.setdefault(name, []).append((start,*np.asarray(uv).ravel()))
    np.savez(cache, **{name: np.asarray(rows,np.float32) for name, rows in mapping.items()})
    return verts,faces,np.asarray(uvs)/SIZE
