import bpy, math, json, os
from mathutils import Vector
from pathlib import Path

OUT=Path("output")
FRAMES=OUT/"blender_frames"
FRAMES.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples=8
scene.render.resolution_x=480; scene.render.resolution_y=854; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene.view_settings.view_transform="Standard"
scene.view_settings.look="AgX - Medium High Contrast"
scene.camera=None
scene.render.fps=12
scene.frame_start=1; scene.frame_end=360
scene.world.color=(0.055,0.075,0.12)

def mat(name,color,rough=.62,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 bs=m.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=rough; bs.inputs["Metallic"].default_value=metal
 return m

skin=[mat("warm skin",(.66,.38,.23)),mat("golden skin",(.83,.57,.39)),mat("deep skin",(.46,.25,.16))]
shirts=[mat("coral jacket",(.82,.19,.11)),mat("teal shirt",(.035,.43,.34)),mat("royal blue shirt",(.10,.25,.66))]
pants=[mat("navy trousers",(.055,.09,.17)),mat("sand trousers",(.43,.27,.14)),mat("charcoal trousers",(.08,.10,.14))]
hair=[mat("dark hair",(.035,.022,.018)),mat("brown hair",(.12,.055,.025)),mat("black hair",(.018,.016,.018))]
white=mat("eye white",(.96,.95,.88)); black=mat("pupils",(.012,.018,.025)); shoe=mat("shoes",(.025,.03,.045))
groundm=mat("warm ground",(.18,.29,.24)); wallm=mat("blue backdrop",(.10,.19,.30)); gold=mat("gold accents",(.95,.61,.16))

def uv(name,loc,scale,material,seg=24,rings=16):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=1,location=loc)
 o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
 bpy.ops.object.shade_smooth(); return o
def cube(name,loc,scale,material,bevel=.12):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material)
 if bevel:
  mod=o.modifiers.new("soft rounded edges","BEVEL"); mod.width=bevel; mod.segments=3
  o.modifiers.new("weighted corner normals","WEIGHTED_NORMAL")
 return o
def rod(name,a,b,r,material):
 mid=(Vector(a)+Vector(b))/2; direction=Vector(b)-Vector(a)
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=direction.length,location=mid)
 o=bpy.context.object; o.name=name; o.data.materials.append(material); o.rotation_mode="QUATERNION"; o.rotation_quaternion=direction.to_track_quat("Z","Y")
 bevel=o.modifiers.new("rounded ends","BEVEL"); bevel.width=r*.45; bevel.segments=3
 o.modifiers.new("smooth normals","WEIGHTED_NORMAL"); return o

def look(obj,point): obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()
# Studio lighting
bpy.ops.object.light_add(type="AREA", location=(-5,-7,9)); key=bpy.context.object; key.data.energy=1250; key.data.shape="DISK"; key.data.size=7
look(key,(0,0,2.5))
bpy.ops.object.light_add(type="AREA", location=(5,1,6)); fill=bpy.context.object; fill.data.energy=900; fill.data.size=5; look(fill,(0,0,2.5))
bpy.ops.object.light_add(type="AREA", location=(0,4,7)); rim=bpy.context.object; rim.data.energy=1500; rim.data.size=4; look(rim,(0,0,2.5))
# Camera
bpy.ops.object.camera_add(location=(0,-14,4.2)); cam=bpy.context.object; look(cam,(0,0,2.5)); cam.data.type="ORTHO"; cam.data.ortho_scale=8.9; scene.camera=cam

# Set dressing
cube("stage floor",(0,0,-.28),(200,200,.5),groundm,0)
cube("studio backdrop",(0,4,5),(200,.3,20),wallm,0)
# distant stylized buildings / trees
for i,x in enumerate([-6,-4.7,4.7,6]):
 h=2.5+(i%2)*1.2
 cube("distant house",(x,2,h/2),(1.7,.5,h),mat("building"+str(i),(.13+.025*i,.23,.34)),.12)
 uv("tree canopy",(x*.82,.6,2.7),(1.05,.8,1.3),mat("foliage"+str(i),(.08,.28+.025*i,.18)))
 rod("tree trunk",(x*.82,.6,.1),(x*.82,.6,1.8),.17,mat("bark"+str(i),(.19,.10,.055)))

# Three consistent 3D cartoon actors. Root empties allow expressive body motion.
actors=[]
for i,x in enumerate([-2.05,0,2.05]):
 root=bpy.data.objects.new("CharacterRoot"+str(i),None); scene.collection.objects.link(root); root.location=(x,0,0)
 # objects are parented while preserving world positions
 def parent(o):
  o.parent=root; return o
 torso=parent(uv("soft stylized torso",(x,0,1.58),(.62,.43,.88),shirts[i]))
 neck=parent(uv("neck",(x,-.01,2.35),(.20,.20,.28),skin[i]))
 head=parent(uv("expressive head",(x,-.04,2.92),(.57,.48,.62),skin[i],32,24))
 # hair cap + fringe
 parent(uv("hair cap",(x,.0,3.31),(.59,.49,.31),hair[i]))
 for k in [-1,0,1]:
  parent(uv("hair curl",(x+k*.26,-.39,3.24+(.06 if k==0 else 0)),(.19,.16,.22),hair[i]))
 # ears
 for side in [-1,1]: parent(uv("ear",(x+side*.56,-.02,2.95),(.12,.12,.18),skin[i]))
 for ex in [-.20,.20]:
  parent(uv("eye whites",(x+ex,-.48,3.02),(.105,.055,.13),white))
  parent(uv("pupil",(x+ex,-.531,3.01),(.047,.028,.065),black))
  parent(rod("eyebrow",(x+ex-.09,-.51,3.22),(x+ex+.09,-.51,3.24),.035,hair[i]))
 parent(uv("nose",(x,-.53,2.89),(.085,.08,.12),skin[i]))
 mouth=parent(uv("smiling mouth",(x,-.505,2.70),(.14,.035,.055),mat("mouth"+str(i),(.20,.025,.035))))
 # jacket collar and buttons
 parent(uv("collar",(x,-.42,2.25),(.19,.07,.22),shirts[i]))
 for z in [1.85,1.55,1.25]: parent(uv("shirt button",(x,-.432,z),(.035,.025,.035),gold))
 # trousers and legs
 for side in [-1,1]:
  xx=x+side*.24
  parent(rod("trouser leg",(xx,0,1.0),(xx+side*.04,-.02,.20),.19,pants[i]))
  parent(uv("shoe",(xx+side*.05,-.14,.12),(.29,.43,.14),shoe))
 # arms, animated pivots at shoulders
 arms=[]
 for side in [-1,1]:
  pivot=bpy.data.objects.new("arm pivot",None); scene.collection.objects.link(pivot); pivot.location=(x+side*.52,0,2.12); pivot.parent=root
  upper=uv("sleeve",(x+side*.78,0,1.95),(.23,.25,.53),shirts[i]); upper.parent=pivot; upper.location=(side*.26,0,-.17)
  fore=rod("forearm",(x+side*.84,-.01,1.72),(x+side*.98,-.05,1.40),.13,skin[i]); fore.parent=pivot
  hand=uv("hand",(x+side*.98,-.05,1.38),(.16,.15,.17),skin[i]); hand.parent=pivot
  arms.append(pivot)
 actors.append({"root":root,"arms":arms,"mouth":mouth,"x":x})

# Animated story actions, expressions, gestures. Character identities remain identical.
for i,a in enumerate(actors):
 root=a["root"]
 for f in range(1,361,12):
  t=(f-1)/12
  root.location.z=.045*math.sin(t*.9+i)
  root.rotation_euler[2]=.035*math.sin(t*.35+i)
  root.keyframe_insert(data_path="location",frame=f); root.keyframe_insert(data_path="rotation_euler",frame=f)
  for side,p in enumerate(a["arms"]):
   phase=t*.7+i*.8+side*1.8
   p.rotation_euler[1]=(.28 if (i+side)%2==0 else -.25)+.42*math.sin(phase)
   p.rotation_euler[0]=.16*math.sin(phase*1.3)
   p.keyframe_insert(data_path="rotation_euler",frame=f)
  a["mouth"].scale.z=.055+(.10 if math.sin(t*4+i)>0.15 else .0)
  a["mouth"].keyframe_insert(data_path="scale",frame=f)

# Six environments, prop cues and camera beats via changing light color and camera.
colors=[(.12,.22,.34,1),(.24,.16,.12,1),(.12,.25,.22,1),(.19,.14,.28,1),(.22,.19,.11,1),(.10,.23,.28,1)]
for idx,start in enumerate([1,61,121,181,241,301]):
 scene.frame_set(start)
 key.data.color=colors[idx][:3]; key.data.keyframe_insert(data_path="color",frame=start)
 cam.location.x=[0,-.35,.25,0,.4,0][idx]; cam.keyframe_insert(data_path="location",frame=start)
 # story-specific hero gestures
 for j,a in enumerate(actors):
  for side,p in enumerate(a["arms"]):
   p.rotation_euler[1]=[.6,-.55,.95,-.25,.75,-.9][idx] * (1 if side==0 else -1)
   p.keyframe_insert(data_path="rotation_euler",frame=start)
# smooth keyframes
for obj in scene.objects:
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for kp in fc.keyframe_points: kp.interpolation="BEZIER"

# Render 360 actual 3D frames at 12fps
for frame in range(1,361):
 scene.frame_set(frame)
 scene.render.filepath=str(FRAMES/f"frame_{frame:05d}.png")
 bpy.ops.render.render(write_still=True)
 if frame%60==0: print("Rendered 3D frame",frame,flush=True)

# Encode; preserve the full video even if narration is shorter, padding silence only at end.
import subprocess
silent=OUT/"blender_silent.mp4"
subprocess.run(["ffmpeg","-y","-framerate","12","-i",str(FRAMES/"frame_%05d.png"),"-vf","scale=720:1280:flags=lanczos,format=yuv420p","-c:v","libx264","-preset","ultrafast","-crf","22",str(silent)],check=True)
voice=OUT/"voice_hi.wav"
final=OUT/"atp-daily-short.mp4"
subprocess.run(["ffmpeg","-y","-i",str(silent),"-i",str(voice),"-filter_complex","[1:a]apad=pad_dur=30[a]","-map","0:v","-map","[a]","-t","30","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(final)],check=True)
# thumbnail from an actual 3D frame
subprocess.run(["ffmpeg","-y","-ss","3","-i",str(final),"-frames:v","1","-q:v","2",str(OUT/"thumbnail.jpg")],check=True)
probe=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,duration,width,height","-of","json",str(final)],capture_output=True,text=True,check=True)
streams=json.loads(probe.stdout)["streams"]
v=next(s for s in streams if s["codec_type"]=="video"); a=next(s for s in streams if s["codec_type"]=="audio")
if int(v["width"])!=720 or int(v["height"])!=1280 or float(v["duration"])<29.8 or float(a["duration"])<29.8: raise RuntimeError("Final 3D video failed validation")
print("Validated stylized 3D cartoon animation",v["duration"],"seconds",flush=True)
