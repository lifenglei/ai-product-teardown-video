#!/usr/bin/env python3
"""Build a 75s 16:9 AI product teardown video from a config JSON.

Config fields:
  workdir, output, accent [r,g,b]
  segments: [{image, crop [x0,y0,x1,y1] optional, kicker, title [..], sub [..],
              chip, audio, chunks ["line1\\Nline2 with *keyword*", ...]}]
Audio files must already exist (TTS per segment). Slides, ASS subtitles and
concat lists are written into workdir. Pass --render to also run ffmpeg.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def font(p, s):
    try:
        return ImageFont.truetype(p, s, index=0)
    except Exception:
        return ImageFont.truetype(p, s)

def rounded(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0]-1, img.size[1]-1], radius=r, fill=255)
    o = Image.new("RGBA", img.size, (0, 0, 0, 0))
    o.paste(img, (0, 0), m)
    return o

def main():
    cfg = json.load(open(sys.argv[1]))
    work = cfg["workdir"]; os.makedirs(f"{work}/slides", exist_ok=True)
    THEMES = {
        "rose":   dict(accent=(255, 51, 94),  bg=(18, 14, 28), bg2=(26, 16, 34)),
        "blue":   dict(accent=(46, 168, 255), bg=(10, 18, 32), bg2=(14, 24, 42)),
        "green":  dict(accent=(32, 201, 151), bg=(10, 26, 22), bg2=(14, 34, 28)),
        "orange": dict(accent=(255, 138, 42), bg=(30, 20, 12), bg2=(38, 26, 16)),
        "violet": dict(accent=(150, 105, 255), bg=(22, 16, 38), bg2=(30, 22, 48)),
        "gold":   dict(accent=(245, 179, 1),  bg=(32, 26, 10), bg2=(42, 34, 14), chip_text=(30, 24, 5)),
    }
    theme = THEMES.get(cfg.get("theme", "rose"), THEMES["rose"])
    accent = tuple(cfg.get("accent", theme["accent"]))
    segs = cfg["segments"]; n = len(segs)
    BG, BG2 = theme["bg"], theme["bg2"]
    TXT, MUTED = (248, 246, 242), (192, 186, 205)
    positions = []
    for idx, s in enumerate(segs, 1):
        slide = Image.new("RGB", (W, H), BG if idx % 2 else BG2)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([1250, -350, 2150, 550], fill=accent + (55,))
        slide = Image.alpha_composite(slide.convert("RGBA"),
                                      glow.filter(ImageFilter.GaussianBlur(140))).convert("RGB")
        img = Image.open(s["image"]).convert("RGB")
        if s.get("crop"):
            img = img.crop(tuple(s["crop"]))
        scale = min(560 / img.width, 780 / img.height)
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
        px, py = 1920 - 120 - img.width, (880 - img.height) // 2 + 30
        if s.get("circle"):
            mask = Image.new("L", img.size, 0)
            ImageDraw.Draw(mask).ellipse([0, 0, img.size[0]-1, img.size[1]-1], fill=255)
            material_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
            material_img.paste(img, (0, 0), mask)
        else:
            material_img = rounded(img, 44)
        pad = 24
        material = Image.new("RGBA", (img.width + pad*2, img.height + pad*2), (0, 0, 0, 0))
        shadow = Image.new("RGBA", material.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle(
            [pad+10, pad+14, pad+img.width+10, pad+img.height+14], radius=48, fill=(0, 0, 0, 120))
        material = Image.alpha_composite(material, shadow.filter(ImageFilter.GaussianBlur(18)))
        material.paste(material_img, (pad, pad), material_img)
        material.save(f"{work}/slides/material{idx}.png")
        positions.append([px - pad, py - pad])
        d = ImageDraw.Draw(slide, "RGBA"); x, y = 110, 130
        d.text((x, y), s["kicker"], font=font(BOLD, 36), fill=accent)
        d.line([(x, y+66), (x+120, y+66)], fill=accent, width=5); y += 118
        for line in s["title"]:
            d.text((x, y), line, font=font(BOLD, 96), fill=TXT); y += 120
        y += 22
        for line in s["sub"]:
            d.text((x, y), line, font=font(REG, 42), fill=MUTED); y += 62
        y += 34
        cf = font(BOLD, 30); tw = d.textlength(s["chip"], font=cf)
        while tw + 48 > 1080 and cf.size > 22:
            cf = font(BOLD, cf.size - 2); tw = d.textlength(s["chip"], font=cf)
        d.rounded_rectangle([x, y, x+tw+48, y+64], radius=32, fill=accent)
        d.text((x+24, y+14), s["chip"], font=cf, fill=theme.get("chip_text", (255, 255, 255)))
        # centered segmented page indicator, clear of player timeline
        total_w, gap = 1120, 14
        seg_w = (total_w - gap * (n - 1)) // n
        bx = (W - total_w) // 2; bar_y = H - 56
        for k in range(n):
            sx = bx + k * (seg_w + gap)
            fill = accent if k < idx else (255, 255, 255, 60)
            d.rounded_rectangle([sx, bar_y, sx + seg_w, bar_y + 8], radius=4, fill=fill)
        cnt = f"{idx} / {n}"; cf2 = font(BOLD, 28)
        d.text(((W - d.textlength(cnt, font=cf2)) / 2, bar_y - 42), cnt, font=cf2, fill=MUTED)
        slide.save(f"{work}/slides/slide_bg{idx}.png")
        full = slide.convert("RGBA")
        full.paste(material, (px - pad, py - pad), material)
        full.convert("RGB").save(f"{work}/slides/slide{idx}.png")
    durs = []
    for s in segs:
        durs.append(float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", s["audio"]])))
    print("segment durations", [round(d, 2) for d in durs], "total", round(sum(durs), 2))
    def ts(t):
        return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080",
             "WrapStyle: 0", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             "Style: Default,Noto Sans CJK SC,60,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,3,1,2,40,40,118,1",
             "", "[Events]",
             "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    start = 0.0
    for dur, s in zip(durs, segs):
        weights = [len(re.sub(r"[*\\N]", "", c)) for c in s["chunks"]]
        t = start
        for c, wgt in zip(s["chunks"], weights):
            cd = dur * wgt / sum(weights)
            text = re.sub(r"\*(.+?)\*", r"{\\c&H00FFFF&}\1{\\c&HFFFFFF&}", c)
            lines.append(f"Dialogue: 0,{ts(t+0.05)},{ts(t+cd-0.03)},Default,,0,0,0,,{text}")
            t += cd
        start += dur
    open(f"{work}/subs_yellow.ass", "w").write("\n".join(lines) + "\n")
    with open(f"{work}/video_list.txt", "w") as f:
        for i, d in enumerate(durs, 1):
            f.write(f"file '{work}/slides/slide{i}.png'\nduration {d:.3f}\n")
        f.write(f"file '{work}/slides/slide{n}.png'\n")
    with open(f"{work}/audio_list.txt", "w") as f:
        for s in segs:
            f.write(f"file '{s['audio']}'\n")
    if "--render" in sys.argv:
        os.makedirs(f"{work}/clips", exist_ok=True)
        clip_list = f"{work}/clip_list.txt"
        with open(clip_list, "w") as f:
            for i, (dur, (px, py)) in enumerate(zip(durs, positions), 1):
                clip = f"{work}/clips/clip{i}.mp4"
                # material fades in while sliding in from the right, whole frame fades in
                fc = (f"[1:v]format=rgba,fade=t=in:st=0.1:d=0.55:alpha=1[img];"
                      f"[0:v][img]overlay=x='{px}+36*max(0,1-t/0.55)':y={py}:format=auto,"
                      f"fps=30,fade=t=in:st=0:d=0.3,format=yuv420p[v]")
                subprocess.run(["ffmpeg", "-y", "-v", "error",
                                "-loop", "1", "-t", f"{dur:.3f}", "-i", f"{work}/slides/slide_bg{i}.png",
                                "-loop", "1", "-t", f"{dur:.3f}", "-i", f"{work}/slides/material{i}.png",
                                "-filter_complex", fc, "-map", "[v]",
                                "-c:v", "libx264", "-preset", "medium", "-crf", "19", clip], check=True)
                f.write(f"file '{clip}'\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                        "-i", clip_list, "-f", "concat", "-safe", "0",
                        "-i", f"{work}/audio_list.txt",
                        "-vf", f"ass={work}/subs_yellow.ass",
                        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", cfg["output"]], check=True)
        print("rendered", cfg["output"])

if __name__ == "__main__":
    main()
