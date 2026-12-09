from pathlib import Path
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont, features

W, H = 720, 1280
FPS = 25
SCENE_SECONDS = 7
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


def font_path():
    # Ask fontconfig for the installed Devanagari font instead of assuming one filename.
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
        raise RuntimeError(
            "Pillow was built without RAQM text shaping; Hindi rendering cannot be guaranteed."
        )
    return ImageFont.truetype(font_path(), size, layout_engine=ImageFont.Layout.RAQM)


def latin_font(size):
    # Use a Latin-capable font for English labels; the Devanagari font may lack these glyphs.
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    raise RuntimeError("No Latin font was found for the English labels.")


def wrap(text, selected_font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and selected_font.getlength(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return "\n".join(lines)


def make_frame(index, title, caption):
    im = Image.new("RGB", (W, H), (15, 25, 48))
    px = im.load()
    for y in range(H):
        t = y / H
        c = (int(17 + 25 * t), int(31 + 10 * t), int(62 + 48 * t))
        for x in range(W):
            px[x, y] = c

    d = ImageDraw.Draw(im)
    d.ellipse((470, 110, 760, 400), outline=(75, 125, 190), width=5)
    d.ellipse((-130, 850, 210, 1190), outline=(55, 105, 160), width=5)
    d.rounded_rectangle(
        (155, 300, 565, 710), radius=34,
        fill=(238, 226, 195), outline=(255, 255, 255), width=5
    )
    for y, end_x in [(380, 510), (450, 510), (520, 460), (590, 480)]:
        d.line((210, y, end_x, y), fill=(110, 130, 150), width=5)
    for y in (365, 435, 505):
        d.ellipse((188, y, 208, y + 20), fill=(38, 150, 105))

    small = latin_font(25)
    headline = font(54)
    body = font(34)
    footer = latin_font(22)

    d.rounded_rectangle((42, 58, 220, 116), radius=20, fill=(32, 160, 130))
    d.text((60, 70), f"SCENE {index + 1}/6", font=small, fill="white")

    d.multiline_text(
        (W // 2, 805), wrap(title, headline, 630), font=headline,
        fill=(255, 255, 255), anchor="mm", align="center", spacing=16,
        stroke_width=1, stroke_fill=(20, 30, 50)
    )
    d.multiline_text(
        (W // 2, 1035), wrap(caption, body, 620), font=body,
        fill=(225, 238, 250), anchor="mm", align="center", spacing=16
    )
    d.text((W // 2, 1210), "ATP • DAILY SHORTS", font=footer,
           fill=(150, 190, 220), anchor="mm")

    path = FRAMES / f"scene_{index + 1:02d}.png"
    im.save(path)
    return path


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    for i, (title, caption) in enumerate(SCENES):
        make_frame(i, title, caption)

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
            frame = (FRAMES / f"scene_{i + 1:02d}.png").resolve()
            f.write(f"file '{frame}'\n")
            f.write(f"duration {SCENE_SECONDS}\n")
        # concat demuxer requires the final image to be repeated.
        f.write(f"file '{(FRAMES / f'scene_{len(SCENES):02d}.png').resolve()}'\n")

    duration = len(SCENES) * SCENE_SECONDS
    silent = OUT / "silent.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-vf", f"fps={FPS},scale={W}:{H},format=yuv420p",
        "-t", str(duration), "-frames:v", str(duration * FPS), "-r", str(FPS),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(silent)
    ])

    final = OUT / "atp-daily-short.mp4"
    run([
        "ffmpeg", "-y", "-i", str(silent), "-i", str(voice),
        "-filter:a", "apad", "-t", str(duration), "-c:v", "copy",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-movflags", "+faststart", str(final)
    ])
    print(f"Created video: {final} (target {duration} seconds, vertical 9:16)")


if __name__ == "__main__":
    main()
