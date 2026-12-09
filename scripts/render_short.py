from pathlib import Path
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont, features

W, H = 720, 1280
FPS = 25
SCENE_SECONDS = 7
OUT = Path("output")
FRAMES = OUT / "frames"
OUT.mkdir(exist_ok=True)
FRAMES.mkdir(exist_ok=True)

SCENES = [
    ("सुबह फिर वही उलझन?", "सुबह उठकर समझ नहीं आता कि पहले क्या करें?", "morning"),
    ("एक छोटी-सी तरकीब", "रात के बस 20 सेकंड आपकी सुबह बदल सकते हैं।", "idea"),
    ("तीन काम लिखिए", "डायरी में कल के सिर्फ तीन ज़रूरी काम लिख लें।", "write"),
    ("अब आराम से सोइए", "योजना बन गई, अब चैन से आराम कीजिए।", "sleep"),
    ("सुबह साफ़ शुरुआत", "उठते ही सूची देखें और पहले काम से शुरू करें।", "start"),
    ("छोटी आदत, बड़ा फर्क", "आज रात से आज़माएँ। ऐसी टिप्स के लिए जुड़े रहें!", "success"),
]
NARRATION = (
    "क्या आपके साथ भी ऐसा होता है कि सुबह उठते ही समझ नहीं आता कि पहले क्या करना है? "
    "तो एक छोटी सी आदत आपकी सुबह को आसान बना सकती है। रात को सोने से पहले एक डायरी उठाइए "
    "और अगले दिन के सिर्फ तीन ज़रूरी काम लिख लीजिए। सुबह उठते ही आपको पता होगा कि क्या करना है। "
    "समय बेहतर तरीके से इस्तेमाल होगा और ज़रूरी काम भूलने की संभावना कम होगी। "
    "आज रात इसे ज़रूर आज़माइए। छोटी आदतें अच्छे बदलाव की शुरुआत हो सकती हैं।"
)

BG_TOP = (18, 35, 67)
BG_BOTTOM = (45, 83, 125)
INK = (31, 47, 69)
CREAM = (255, 247, 225)
YELLOW = (255, 202, 83)
TEAL = (48, 190, 166)
BLUE = (83, 151, 222)
SKIN = (194, 133, 91)
HAIR = (43, 34, 31)
SHIRT = (245, 139, 91)


def font_path():
    result = subprocess.run(
        ["fc-match", "-f", "%{file}", "Noto Sans Devanagari"],
        check=True, capture_output=True, text=True
    )
    path = result.stdout.strip()
    if not path or not Path(path).exists():
        raise RuntimeError("Noto Sans Devanagari font was not found.")
    return path


def font(size):
    if not features.check_feature("raqm"):
        raise RuntimeError("Pillow RAQM text shaping is required for correct Hindi rendering.")
    return ImageFont.truetype(font_path(), size, layout_engine=ImageFont.Layout.RAQM)


def latin_font(size):
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    raise RuntimeError("No Latin font was found.")


def wrap(text, selected_font, max_width):
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and selected_font.getlength(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return "\n".join(lines)


def background():
    im = Image.new("RGB", (W, H))
    pix = im.load()
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[k] * (1-t) + BG_BOTTOM[k] * t) for k in range(3))
        for x in range(W):
            pix[x, y] = c
    d = ImageDraw.Draw(im)
    d.ellipse((500, 110, 820, 430), outline=(82, 132, 177), width=5)
    d.ellipse((-180, 560, 170, 910), outline=(66, 119, 166), width=5)
    for x, y, r in [(90,190,5),(610,530,7),(540,210,4),(120,620,4),(630,700,5)]:
        d.ellipse((x-r,y-r,x+r,y+r), fill=(150,195,220))
    return im


def draw_character(d, cx, cy, pose="standing", scale=1.0):
    # Recurring friendly cartoon character: same hair, face and orange shirt in every scene.
    s = scale
    def box(x1,y1,x2,y2):
        return tuple(int(v) for v in (cx+x1*s, cy+y1*s, cx+x2*s, cy+y2*s))
    def line(points, fill=INK, width=9):
        d.line([(int(cx+x*s),int(cy+y*s)) for x,y in points], fill=fill, width=max(2,int(width*s)), joint="curve")
    # legs and shoes
    if pose == "sleep":
        d.rounded_rectangle(box(-58,70, -22,145), radius=int(15*s), fill=(48,75,115))
        d.rounded_rectangle(box(20,70, 56,145), radius=int(15*s), fill=(48,75,115))
        d.ellipse(box(-72,128,-12,153), fill=INK)
        d.ellipse(box(10,128,70,153), fill=INK)
    else:
        line([(-28,72),(-38,145)], fill=(48,75,115), width=23)
        line([(28,72),(40,145)], fill=(48,75,115), width=23)
        d.ellipse(box(-66,132,-10,158), fill=INK)
        d.ellipse(box(12,132,68,158), fill=INK)
    # body
    d.rounded_rectangle(box(-67,-5,67,95), radius=int(28*s), fill=SHIRT, outline=INK, width=max(2,int(5*s)))
    # neck and face
    d.rounded_rectangle(box(-17,-34,17,5), radius=int(8*s), fill=SKIN)
    d.ellipse(box(-53,-112,53,-15), fill=SKIN, outline=INK, width=max(2,int(4*s)))
    # hair silhouette and fringe
    d.pieslice(box(-56,-124,56,-24), 180, 360, fill=HAIR)
    d.ellipse(box(-54,-104,-13,-72), fill=HAIR)
    d.ellipse(box(-15,-111,25,-76), fill=HAIR)
    # eyes, eyebrows, smile
    d.ellipse(box(-29,-72,-19,-62), fill=INK)
    d.ellipse(box(19,-72,29,-62), fill=INK)
    if pose == "confused":
        line([(-31,-82),(-19,-86)], width=4)
        line([(19,-86),(31,-82)], width=4)
        d.arc(box(-17,-52,17,-32), 200, 340, fill=INK, width=max(2,int(4*s)))
    elif pose == "sleep":
        line([(-30,-66),(-18,-66)], width=4)
        line([(18,-66),(30,-66)], width=4)
        d.arc(box(-12,-53,12,-38), 10, 170, fill=INK, width=max(2,int(4*s)))
    else:
        d.arc(box(-19,-58,19,-31), 5, 175, fill=INK, width=max(2,int(4*s)))
    # arms and pose-specific gestures
    if pose == "write":
        line([(-58,18),(-95,48),(-120,32)], fill=SKIN, width=18)
        line([(58,18),(90,52),(118,40)], fill=SKIN, width=18)
    elif pose == "idea":
        line([(-58,18),(-94,48),(-112,20)], fill=SKIN, width=18)
        line([(58,18),(88,-22),(96,-72)], fill=SKIN, width=18)
        d.ellipse(box(84,-86,108,-62), fill=SKIN)
    elif pose == "success":
        line([(-58,18),(-94,-15),(-105,-62)], fill=SKIN, width=18)
        line([(58,18),(94,-15),(105,-62)], fill=SKIN, width=18)
        d.ellipse(box(-116,-77,-94,-55), fill=SKIN)
        d.ellipse(box(94,-77,116,-55), fill=SKIN)
    elif pose == "sleep":
        line([(-58,18),(-94,40),(-105,58)], fill=SKIN, width=18)
        line([(58,18),(94,40),(105,58)], fill=SKIN, width=18)
    else:
        line([(-58,18),(-93,48),(-100,80)], fill=SKIN, width=18)
        line([(58,18),(91,45),(100,73)], fill=SKIN, width=18)


def draw_clock(d, x, y):
    d.ellipse((x-58,y-58,x+58,y+58), fill=CREAM, outline=INK, width=6)
    d.line((x,y,x,y-34), fill=INK, width=7)
    d.line((x,y,x+28,y+18), fill=INK, width=7)
    d.ellipse((x-6,y-6,x+6,y+6), fill=TEAL)


def draw_notebook(d, x, y, checklist=False):
    d.rounded_rectangle((x-150,y-120,x+150,y+125), radius=22, fill=CREAM, outline=INK, width=7)
    d.rounded_rectangle((x-150,y-120,x-112,y+125), radius=12, fill=(236,177,103))
    for i in range(3):
        yy = y-60+i*75
        d.ellipse((x-85,yy-12,x-61,yy+12), outline=TEAL, width=5)
        if checklist:
            d.line((x-82,yy,x-74,yy+8,x-61,yy-10), fill=TEAL, width=5)
        d.line((x-35,yy,x+105,yy), fill=(115,137,153), width=5)


def draw_scene_art(im, kind):
    d = ImageDraw.Draw(im)
    if kind == "morning":
        d.ellipse((470,160,625,315), fill=YELLOW)
        d.rectangle((0,540,720,760), fill=(42,69,93))
        d.rounded_rectangle((55,440,665,680), radius=34, fill=(93,125,151), outline=INK, width=8)
        d.rounded_rectangle((75,420,645,535), radius=30, fill=(238,224,198))
        draw_character(d, 355, 450, "confused", 1.18)
        d.text((490,360), "?", font=latin_font(100), fill=YELLOW)
    elif kind == "idea":
        d.rounded_rectangle((75,400,645,690), radius=36, fill=(74,101,132), outline=INK, width=7)
        draw_character(d, 330, 480, "idea", 1.12)
        d.ellipse((480,260,600,380), fill=YELLOW, outline=(255,235,160), width=8)
        for a in range(0,360,45):
            x1=540+75*math.cos(math.radians(a)); y1=320+75*math.sin(math.radians(a))
            x2=540+96*math.cos(math.radians(a)); y2=320+96*math.sin(math.radians(a))
            d.line((x1,y1,x2,y2), fill=YELLOW, width=6)
    elif kind == "write":
        draw_notebook(d, 380, 470, False)
        draw_character(d, 175, 475, "write", 0.95)
        d.line((490,365,560,300), fill=(230,111,88), width=13)
        d.polygon([(560,300),(574,282),(568,316)], fill=YELLOW)
    elif kind == "sleep":
        d.ellipse((485,190,600,305), fill=(239,226,181))
        d.ellipse((525,165,625,265), fill=BG_TOP)
        d.rounded_rectangle((70,470,650,675), radius=45, fill=(74,110,151), outline=INK, width=7)
        d.rounded_rectangle((90,435,630,540), radius=35, fill=(228,224,209))
        draw_character(d, 360, 490, "sleep", 1.05)
        d.text((510,340), "Z", font=latin_font(65), fill=CREAM)
        d.text((565,290), "z", font=latin_font(42), fill=CREAM)
    elif kind == "start":
        d.rectangle((0,600,720,760), fill=(58,100,113))
        d.ellipse((470,145,625,300), fill=YELLOW)
        draw_notebook(d, 500, 480, True)
        draw_character(d, 190, 470, "standing", 1.0)
        d.rounded_rectangle((75,320,290,390), radius=24, fill=TEAL)
        d.text((105,337), "GO!", font=latin_font(34), fill="white")
    else:
        draw_notebook(d, 355, 465, True)
        draw_character(d, 175, 470, "success", 0.95)
        for x,y in [(105,300),(570,330),(540,610),(115,640)]:
            d.line((x-14,y,x+14,y), fill=YELLOW, width=7)
            d.line((x,y-14,x,y+14), fill=YELLOW, width=7)


def make_frame(index, title, caption, kind):
    im = background()
    draw_scene_art(im, kind)
    d = ImageDraw.Draw(im)
    # Consistent header and readable caption card.
    d.rounded_rectangle((38,48,245,105), radius=22, fill=TEAL)
    d.text((58,61), f"ATP SHORTS  {index+1}/6", font=latin_font(22), fill="white")
    d.rounded_rectangle((28,790,692,1160), radius=34, fill=(12,25,45), outline=(101,151,190), width=3)
    headline = font(51)
    body = font(31)
    d.multiline_text(
        (W//2,875), wrap(title,headline,610), font=headline,
        fill=(255,255,255), anchor="mm", align="center", spacing=12,
        stroke_width=1, stroke_fill=(15,25,40)
    )
    d.multiline_text(
        (W//2,1035), wrap(caption,body,590), font=body,
        fill=(222,237,249), anchor="mm", align="center", spacing=13
    )
    d.rounded_rectangle((245,1185,475,1228), radius=18, fill=(26,48,73))
    d.text((W//2,1193), "FOLLOW FOR MORE", font=latin_font(18), fill=(169,207,230), anchor="ma")
    path = FRAMES / f"scene_{index+1:02d}.png"
    im.save(path)
    return path


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    for i, (title, caption, kind) in enumerate(SCENES):
        make_frame(i, title, caption, kind)

    voice = OUT / "voice_hi.wav"
    voice_result = subprocess.run(
        ["espeak-ng", "-v", "hi", "-s", "142", "-w", str(voice), NARRATION],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    if voice_result.returncode != 0 or not voice.exists() or voice.stat().st_size == 0:
        raise RuntimeError(
            "Hindi eSpeak voice is unavailable. Install/enable the Hindi voice; "
            "English fallback is disabled to avoid producing the wrong-language narration."
        )

    concat = OUT / "frames.txt"
    with concat.open("w", encoding="utf-8") as f:
        for i in range(len(SCENES)):
            frame = (FRAMES / f"scene_{i+1:02d}.png").resolve()
            f.write(f"file '{frame}'\n")
            f.write(f"duration {SCENE_SECONDS}\n")
        f.write(f"file '{(FRAMES / f'scene_{len(SCENES):02d}.png').resolve()}'\n")

    duration = len(SCENES) * SCENE_SECONDS
    silent = OUT / "silent.mp4"
    run([
        "ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),
        "-vf",f"fps={FPS},scale={W}:{H},format=yuv420p",
        "-t",str(duration),"-frames:v",str(duration*FPS),"-r",str(FPS),
        "-c:v","libx264","-pix_fmt","yuv420p",str(silent)
    ])
    final = OUT / "atp-daily-short.mp4"
    run([
        "ffmpeg","-y","-i",str(silent),"-i",str(voice),
        "-filter:a","apad","-t",str(duration),"-c:v","copy",
        "-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",str(final)
    ])
    print(f"Created illustrated video: {final} ({duration}s, {W}x{H}, {FPS}fps)")


if __name__ == "__main__":
    main()
