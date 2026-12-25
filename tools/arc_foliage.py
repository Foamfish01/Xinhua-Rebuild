"""Make low-cost, shared plant meshes from the crowns in the Arc scene."""
import numpy as np

def plant(mesh):
    return mesh.name.startswith(('枝叶 •', '花序 •', '紫薇 •'))

def simplify(points, faces, colors, names):
    # Preserve stem connectivity by merging neighbouring branch vertices.
    # Instead of sampling individual leaves (which makes a tree transparent),
    # cluster their actual centres and assign a compact crown to each group.
    wood = np.array(['树皮' in n for n in names])[colors]
    if wood.all():return points,faces,colors
    size = np.ptp(points, axis=0).max()
    tree = len(faces) > 50000
    step = size / (10.5 if tree else 4)
    stems = faces[wood]
    stem_points = np.empty((0,3),dtype='f')
    stem_ids = np.empty(0,dtype='i')
    if len(stems):
        base=points[stems].reshape(-1,3)
        _, first, inverse = np.unique(np.rint(base/(size/(46 if tree else 15))),axis=0,return_index=True,return_inverse=True)
        stem_points=base[first]
        stems=inverse.reshape(-1,3)
        v=np.sort(stems,axis=1)
        stems=stems[(v[:,0]!=v[:,1]) & (v[:,1]!=v[:,2])]
        # Remove duplicates after collapsing the fine twigs.
        stems=stems[np.unique(np.sort(stems,axis=1),axis=0,return_index=True)[1]]
        stem_ids=np.full(len(stems),colors[wood][0],dtype='i')
    centres=points[faces[~wood]].mean(1)
    cells, first, groups, counts=np.unique(np.rint(centres/step),axis=0,return_index=True,return_inverse=True,return_counts=True)
    # Stay close to actual clusters instead of snapping the canopy to a grid.
    origin=np.zeros_like(cells)
    np.add.at(origin,groups.ravel(),centres)
    origin/=counts[:,None]
    rng=np.random.default_rng(99)
    origin+=rng.uniform(-.12,.12,cells.shape)*step
    cone=np.array([[1,0,0],[-.5,.87,0],[-.5,-.87,0],[0,0,.93],[0,0,-.95]])
    radii=step*np.clip(.41+.086*np.log2(counts),.53,1.10)
    spin=rng.uniform(-np.pi,np.pi,len(cells))
    offsets=cone[None,:,:]+rng.uniform(-.29,.29,(len(cells),5,3))
    dev=offsets[:,:,0]+1j*offsets[:,:,1]
    dev*=np.exp(1j*spin[:,None])
    offsets[:,:,0],offsets[:,:,1]=dev.real,dev.imag
    leaves=origin[:,None,:]+offsets*radii[:,None,None]
    triangles=np.array([[0,1,3],[1,2,3],[2,0,3],[0,4,1],[1,4,2],[2,4,0]])
    idx=triangles[None,:,:]+(len(stem_points)+np.arange(len(cells))*5)[:,None,None]
    return (np.vstack((stem_points,leaves.reshape(-1,3))).astype('f'),
            np.vstack((stems,idx.reshape(-1,3))).astype('i'),
            np.concatenate((stem_ids,np.repeat(colors[~wood][first],6))))

def transforms(objects):
    # Convert the stored Blender matrices to Three.js (east, up, south).
    basis=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],dtype='f')
    matrices=np.array([np.array(o.matrix_world) for o in objects],dtype='f')
    return (basis@matrices@basis.T).transpose(0,2,1).astype('<f4').tobytes()
