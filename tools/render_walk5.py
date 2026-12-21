from pathlib import Path
import bpy as B,sys,time
p=Path(__file__).resolve().parent;out=p.parent/'build'/'v5'
img=p/'walk5';img.mkdir(exist_ok=True)
B.ops.wm.open_mainfile(filepath=str(out/'XinhuaCampus.blend'))
scene=next(s for s in B.data.scenes if s.name.startswith('漫游'))
B.context.window.scene=scene
scene.render.resolution_x=960;scene.render.resolution_y=540;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.compression=12
scene.render.use_persistent_data=True
scene.cycles.samples=5;scene.cycles.use_denoising=True;scene.cycles.seed=11
scene.cycles.max_bounces=3;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
scene.render.use_motion_blur=False
scene.render.threads_mode='FIXED';scene.render.threads=12
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
frames=[int(k) for k in a] if a else list(range(1,553))
for frame in frames:
 file=img/f'{frame:04}.png'
 if file.exists() and file.stat().st_size>9999:continue
 scene.frame_set(frame);B.context.view_layer.update()
 scene.render.filepath=str(file)
 B.ops.render.render(write_still=True)
print('Rendered route frames',len(frames))