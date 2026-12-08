from pathlib import Path
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
OUT = Path("output")
FRAMES = OUT / "frames"
OUT.mkdir(exist_ok=True)
FRAMES.mkdir(exist_ok=True)

SCENES = [
    ("सुबह फिर वही उलझन?", "कभी सुबह उठकर समझ नहीं आता कि पहले क्या करें?"),
    ("एक छोटी-सी तरकीब", "इसके लिए बस रात के 20 सेकंड निकालिए।"),
    ("तीन काम लिखिए", "डायरी में कल के सिर्फ तीन ज़रूरी काम लिख लें।"),
    ("अब आराम से सोइए", "आपका अगला दिन पहले से थोड़ा साफ़ और आसान होगा।"),
    ("सुबह साफ़ शुरुआत", "उठते ही अपनी सूची देखें और पहले काम से शुरू करें।"),
    ("छोटी आदत, बड़ा फर्क", "आज रात इसे आज़माएँ। ऐसी और टिप्स के लिए जुड़े रहें!"),
]
NARRATION = (
    "क्या आपके साथ भी ऐसा होता है कि सुबह उठते ही समझ नहीं आता कि पहले क्या करना है? "
    "तो एक छोटी सी आदत आपकी सुबह को आसान बना सकती है। रात को सोने से पहले एक डायरी उठाइए "
    "और अगले दिन के सिर्फ तीन ज़रूरी काम लिख लीजिए। सुबह उठते ही आपको पता होगा कि क्या करना है। "
    "समय बेहतर तरीके से इस्तेमाल होगा और ज़रूरी काम भूलने की संभावना कम होगी। "
    "आज रात इसे ज़रूर आज़माइए। छोटी आदतें अच्छे बदलाव की शुरुआत हो सकती हैं।"
)

def font(size):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(text, width=22):
    return "\n".join(textwrap.wrap(text, width=width))

def make_frame(index, title, caption):
    im = Image.new("RGB", (W, H), (15, 25, 48))
    px = im.load()
    for y in range(H):
        t = y / H
        c = (int(17 + 25*t), int(31 + 10*t), int(62 + 48*t))
        for x in range(W):
            px[x, y] = c
    d = ImageDraw.Draw(im)
    # Decorative orbit shapes and a simple notebook illustration.
    d.ellipse((470, 110, 760, 400), outline=(75, 125, 190), width=5)
    d.ellipse((-130, 850, 210, 1190), outline=(55, 105, 160), width=5)
    d.rounded_rectangle((155, 300, 565, 710), radius=34, fill=(238, 226, 195), outline=(255,255,255), width=5)
    d.line((210, 380, 510, 380), fill=(110, 130, 150), width=5)
    d.line((210, 450, 510, 450), fill=(110, 130, 150), width=5)
    d.line((210, 520, 460, 520), fill=(110, 130, 150), width=5)
    d.line((210, 590, 480, 590), fill=(110, 130, 150), width=5)
    d.ellipse((188, 365, 208, 385), fill=(38, 150, 105))
    d.ellipse((188, 435, 208, 455), fill=(38, 150, 105))
    d.ellipse((188, 505, 208, 525), fill=(38, 150, 105))
    # Scene marker
    d.rounded_rectangle((42, 58, 190, 112), radius=20, fill=(32, 160, 130))
    d.text((66, 68), f"SCENE {index+1}/6", font=font(25), fill="white")
    # Headline and caption
    d.multiline_text((W//2, 805), wrap(title, 18), font=font(54), fill=(255,255,255),
                     anchor="mm", align="center", spacing=12, stroke_width=1, stroke_fill=(20,30,50))
    d.multiline_text((W//2, 1035), wrap(caption, 25), font=font(34), fill=(225,238,250),
                     anchor="mm", align="center", spacing=14)
    d.text((W//2, 1210), "ATP • DAILY SHORTS", font=font(22), fill=(150,190,220), anchor="mm")
    path = FRAMES / f"scene_{index+1:02d}.png"
    im.save(path)
    return path

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    for i, (title, caption) in enumerate(SCENES):
        make_frame(i, title, caption)

    voice = OUT / "voice_hi.wav"
    # eSpeak NG is a free offline speech engine; fall back to English if Hindi voice is unavailable.
    voice_result = subprocess.run(
        ["espeak-ng", "-v", "hi", "-s", "142", "-w", str(voice), NARRATION],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    if voice_result.returncode != 0 or not voice.exists() or voice.stat().st_size == 0:
        run(["espeak-ng", "-v", "en", "-s", "142", "-w", str(voice), NARRATION])

    concat = OUT / "frames.txt"
    with concat.open("w", encoding="utf-8") as f:
        for i in range(len(SCENES)):
            f.write(f"file '{(FRAMES / f'scene_{i+1:02d}.png').resolve()}'\n")
            f.write("duration 7\n")
        f.write(f"file '{(FRAMES / f'scene_{len(SCENES):02d}.png').resolve()}'\n")

    silent = OUT / "silent.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-vf", "scale=720:1280,format=yuv420p,zoompan=z='min(zoom+0.0007,1.04)':d=1:s=720x1280:fps=25",
        "-t", "42", "-r", "25", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(silent)
    ])
    final = OUT / "atp-daily-short.mp4"
    run([
        "ffmpeg", "-y", "-i", str(silent), "-i", str(voice),
        "-filter:a", "apad", "-t", "42", "-c:v", "copy", "-c:a", "aac",
        "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(final)
    ])
    print(f"Created video: {final} (target 42 seconds, vertical 9:16)")

if __name__ == "__main__":
    main()
