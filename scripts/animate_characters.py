from pathlib import Path
import json, math, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 25
SECONDS_PER_SCENE = 7
TOTAL_FRAMES = FPS * SECONDS_PER_SCENE * 6
OUT = Path("output")
FRAMES = OUT / "animated_frames"
FRAMES.mkdir(parents=True, exist_ok=True)

INK = (27, 39, 57)
CREAM = (255, 248, 229)
PALETTE = [
    {"shirt": (244, 126, 82), "skin": (191, 129, 91), "hair": (48, 34, 31), "pants": (48, 68, 99)},
    {"shirt": (79, 184, 155), "skin": (224, 170, 128), "hair": (58, 43, 35), "pants": (55, 78, 112)},
    {"shirt": (91, 143, 218), "skin": (171, 111, 78), "hair": (39, 31, 29), "pants": (51, 63, 91)},
]

def get_font(size, hindi=False):
    if hindi:
        candidates = ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
                      "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf"]
    else:
        candidates = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def rounded(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def make_background(scene):
    im = Image.new("RGB", (W,H))
    p = im.load()
    top = [(24,43,73),(35,61,82),(48,56,83),(23,39,67),(42,72,91),(31,57,84)][scene]
    bottom = [(102,145,158),(101,143,133),(123,112,105),(67,91,133),(110,151,125),(89,119,150)][scene]
    for y in range(H):
        t=y/(H-1)
        c=tuple(int(top[k]*(1-t)+bottom[k]*t) for k in range(3))
        for x in range(W): p[x,y]=c
    d=ImageDraw.Draw(im)
    # Layered scenery and recognizable scene changes.
    d.rectangle((0,820,W,H), fill=(44,83,73) if scene in (0,4,5) else (59,77,92))
    for x in (45,675):
        d.ellipse((x-90,600,x+90,900), fill=(48,103,83))
        d.rectangle((x-12,820,x+12,1030), fill=(91,67,49))
    if scene in (0,3):
        d.ellipse((500,120,650,270), fill=(255,211,111))
    if scene == 1:
        rounded(d,(80,430,640,780),30,(88,112,137),INK,7)
        d.rectangle((110,485,610,515), fill=(231,219,191))
    if scene == 2:
        rounded(d,(230,510,520,730),25,(238,222,187),INK,6)
        for yy in (565,625,685): d.line((285,yy,465,yy),fill=(90,132,146),width=6)
    if scene == 3:
        rounded(d,(80,640,640,900),45,(63,93,132),INK,7)
    if scene == 4:
        rounded(d,(430,420,640,680),24,(238,221,182),INK,6)
        for yy in (480,540,600): d.line((465,yy,600,yy),fill=(65,145,125),width=8)
    if scene == 5:
        for x,y in ((110,320),(590,390),(530,700),(170,740)):
            d.line((x-18,y,x+18,y),fill=(255,218,112),width=7)
            d.line((x,y-18,x,y+18),fill=(255,218,112),width=7)
    return im

def draw_person(d, x, y, scale, person, t, action, speaking=False):
    s=scale
    shirt, skin, hair, pants = person["shirt"],person["skin"],person["hair"],person["pants"]
    # Gentle walk/bounce and changing arm angles create continuous movement.
    phase=t*2*math.pi
    bob=math.sin(phase*2)*7*s
    stride=math.sin(phase*1.6)*22*s if action in ("walk","run","arrive") else math.sin(phase)*5*s
    cy=y+bob
    def pt(a,b): return (int(x+a*s),int(cy+b*s))
    def limb(points, color, width):
        d.line([pt(a,b) for a,b in points], fill=color, width=max(3,int(width*s)), joint="curve")
        for a,b in points[1:-1]:
            r=max(3,int(7*s)); xx,yy=pt(a,b); d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=color)
    # legs, feet
    limb([(-19,57),(-24+stride,105),(-29+stride,137)],pants,17)
    limb([(19,57),(24-stride,105),(29-stride,137)],pants,17)
    d.ellipse((int(x-48*s+stride),int(cy+127*s),int(x-5*s+stride),int(cy+145*s)),fill=INK)
    d.ellipse((int(x+5*s-stride),int(cy+127*s),int(x+48*s-stride),int(cy+145*s)),fill=INK)
    # torso and neck
    rounded(d,(int(x-43*s),int(cy-20*s),int(x+43*s),int(cy+78*s)),int(22*s),shirt,INK,max(2,int(4*s)))
    rounded(d,(int(x-11*s),int(cy-42*s),int(x+11*s),int(cy-12*s)),int(6*s),skin)
    # head
    hx,hy=pt(0,-82)
    r=int(42*s)
    d.ellipse((hx-r,hy-r,hx+r,hy+r),fill=skin,outline=INK,width=max(2,int(3*s)))
    d.pieslice((hx-r-2,hy-r-9,hx+r+2,hy+int(8*s)),180,360,fill=hair)
    d.ellipse((hx-int(39*s),hy-int(30*s),hx-int(13*s),hy-int(5*s)),fill=hair)
    d.ellipse((hx+int(5*s),hy-int(39*s),hx+int(34*s),hy-int(8*s)),fill=hair)
    blink = int((t*3.2)%1*100) in range(96,100)
    for ex in (-15,15):
        if blink: d.line((hx+int((ex-4)*s),hy-int(5*s),hx+int((ex+4)*s),hy-int(5*s)),fill=INK,width=max(2,int(3*s)))
        else: d.ellipse((hx+int((ex-3)*s),hy-int(8*s),hx+int((ex+3)*s),hy-int(2*s)),fill=INK)
    mouth_y=hy+int(15*s)
    if speaking and math.sin(phase*4)>0:
        d.ellipse((hx-int(6*s),mouth_y-int(2*s),hx+int(6*s),mouth_y+int(9*s)),fill=(105,47,48))
    else:
        d.arc((hx-int(12*s),mouth_y-int(5*s),hx+int(12*s),mouth_y+int(8*s)),5,175,fill=INK,width=max(2,int(2*s)))
    # Gesture changes continuously: explain, point, celebrate, listen.
    swing=math.sin(phase*1.7)*18
    if action in ("celebrate","success"):
        limb([(-39,0),(-67,-28-swing),(-73,-72)],skin,13)
        limb([(39,0),(67,-28+swing),(73,-72)],skin,13)
    elif action in ("point","idea","talk"):
        limb([(-39,0),(-65,28+swing),(-78,48)],skin,13)
        limb([(39,0),(61,-24), (72,-67+swing)],skin,13)
    elif action in ("write","work"):
        limb([(-39,0),(-60,32),(-75,57)],skin,13)
        limb([(39,0),(62,34+swing),(77,51)],skin,13)
    else:
        limb([(-39,0),(-62,24+swing),(-69,57)],skin,13)
        limb([(39,0),(62,24-swing),(69,57)],skin,13)

def draw_speech(d, x, y, text, f):
    rounded(d,(x-142,y-52,x+142,y+42),22,(255,250,233),INK,3)
    d.polygon([(x-18,y+40),(x+8,y+40),(x-5,y+59)],fill=(255,250,233))
    d.text((x,y-6),text[:25],font=f,fill=(34,49,66),anchor="mm")

def main():
    data=json.loads((OUT/"daily-short.json").read_text(encoding="utf-8"))
    voice=OUT/"voice_hi.wav"
    if not voice.exists(): raise RuntimeError("Narration WAV is missing; run render_short.py first.")
    titles=data["scene_titles"]; captions=data["scene_captions"]
    if len(titles)!=6 or len(captions)!=6: raise RuntimeError("Expected six story scenes.")
    hindi=get_font(30,True); small=get_font(22,True); latin=get_font(20)
    frame_no=0
    first_frame=None
    for scene in range(6):
        bg=make_background(scene)
        for local in range(SECONDS_PER_SCENE*FPS):
            t=local/(SECONDS_PER_SCENE*FPS)
            im=bg.copy()
            # Slow camera drift is paired with independently animated characters.
            d=ImageDraw.Draw(im)
            progress=local/(SECONDS_PER_SCENE*FPS)
            shift=int(math.sin(progress*math.pi)*8)
            people=[
                (185+shift,690,0.93,PALETTE[0]),
                (365-shift//2,700,0.82,PALETTE[1]),
                (555+shift//3,715,0.76,PALETTE[2]),
            ]
            actions=["talk","listen","point","work","walk","celebrate"]
            for j,(x,y,scale,p) in enumerate(people):
                action=actions[scene] if j==0 else ("listen" if j==1 else ("talk" if scene in (1,4,5) else "listen"))
                draw_person(d,x,y,scale,p,t+scene*0.17,action,speaking=(j==scene%3))
            # Speech bubbles make the interaction readable; narration remains the soundtrack.
            if local in range(18,105):
                draw_speech(d,365,scene*0+445,captions[scene],small)
            # Header and timed story caption.
            rounded(d,(28,34,252,88),18,(24,43,67),None)
            d.text((48,49),f"ATP STORY  {scene+1}/6",font=latin,fill=(255,255,255))
            rounded(d,(28,925,692,1165),28,(12,25,45), (101,151,190),3)
            d.text((360,990),titles[scene],font=hindi,fill=(255,255,255),anchor="mm",stroke_width=1,stroke_fill=(12,25,45))
            d.text((360,1085),captions[scene],font=small,fill=(223,239,249),anchor="mm")
            d.text((360,1207),"FOLLOW FOR MORE",font=latin,fill=(204,222,237),anchor="mm")
            path=FRAMES/f"frame_{frame_no:05d}.png"
            im.save(path,optimize=False)
            if first_frame is None: first_frame=im.copy()
            frame_no+=1
    if frame_no != TOTAL_FRAMES: raise RuntimeError(f"Frame count mismatch: {frame_no}")
    final=OUT/"atp-daily-short.mp4"
    subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(FRAMES/"frame_%05d.png"),
                    "-i",str(voice),"-vf","format=yuv420p","-af","apad","-t",str(SECONDS_PER_SCENE*6),"-c:v","libx264","-preset","ultrafast",
                    "-crf","23","-c:a","aac","-b:a","160k","-movflags","+faststart",str(final)],check=True)
    thumb=first_frame.resize((405,720))
    canvas=Image.new("RGB",(1280,720),(24,43,73)); canvas.paste(thumb,(0,0))
    td=ImageDraw.Draw(canvas); rounded(td,(440,110,1235,610),36,(12,25,45),(101,151,190),4)
    td.multiline_text((835,360),data.get("title_hi",data["topic"]),font=get_font(56,True),fill="white",anchor="mm",align="center")
    canvas.save(OUT/"thumbnail.jpg",quality=92)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,duration,width,height","-of","json",str(final)],check=True,capture_output=True,text=True)
    streams=json.loads(probe.stdout)["streams"]
    v=next((s for s in streams if s["codec_type"]=="video"),None)
    a=next((s for s in streams if s["codec_type"]=="audio"),None)
    if not v or not a or int(v.get("width",0))!=W or int(v.get("height",0))!=H:
        raise RuntimeError("Animated MP4 validation failed.")
    if float(v.get("duration",0)) < 41.8 or float(a.get("duration",0)) < 10:
        raise RuntimeError("Animated MP4 duration/audio validation failed.")
    print(f"Rendered {frame_no} frame-by-frame animated character frames; {v['duration']}s, {W}x{H}. This is procedural 2D animation, not AI-generated 3D footage.")

if __name__=="__main__": main()
