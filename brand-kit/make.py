"""YoRHa Software brand kit: renders README banners, social previews and installer artwork.

    python make.py OUTDIR

Everything is drawn from the logo outlines in assets/ and the Inter / Vazirmatn fonts,
with text converted to outlines, so the SVGs look the same everywhere.
"""
import base64
import io
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image
from textpath import path as tp, width as tw

HERE = Path(__file__).parent
ASSETS = HERE / "assets"

# ---- palette (approved) ----
PAPER, PAPER_MID, PAPER_WARM, HAIRLINE = "#F2F1EC", "#E8E5DC", "#D6D3CA", "#D9D6CC"
INK, INK_DEEP, NIGHT_SURFACE, NIGHT_RAISED = "#1F1E1C", "#14140F", "#1F1E1C", "#2A2925"
MUTE, STEEL = "#6E6D66", "#505050"
GOLD, GOLD_SOFT, GOLD_TINT, GOLD_DEEP = "#E0A23B", "#F8D090", "#FAEBCD", "#886000"
BLUE, BLUE_TINT, BLUE_DEEP = "#3B4FD2", "#E0E5FA", "#202880"

THEMES = {
    "light": dict(bg=PAPER, fg=INK, sub=STEEL, mute=MUTE, line=HAIRLINE, ghost=PAPER_MID, accent=GOLD),
    "dark": dict(bg=INK_DEEP, fg=PAPER, sub="#C9C7BF", mute="#A0A098", line="#34332E", ghost=NIGHT_RAISED, accent=GOLD),
}


def _paths(svgfile):
    s = (ASSETS / svgfile).read_text()
    g = re.search(r'<g transform="([^"]*)"', s).group(1)
    body = "".join(f'<path d="{d}"/>' for d in re.findall(r'<path d="([^"]*)"', s))
    w, h = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
    return g, body, w, h


def logo(x, y, height, fill):
    """The 'yorha SOFTWARE' wordmark, top-left at (x, y)."""
    g, body, w, h = _paths("logo.svg")
    s = height / h
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.5f})"><g transform="{g}" fill="{fill}">{body}</g></g>', w * s


def mark(cx, cy, size, fill, opacity=1):
    """The star-in-a-circle mark, centred at (cx, cy)."""
    g, body, w, h = _paths("mark.svg")
    s = size / max(w, h)
    return (f'<g opacity="{opacity}" transform="translate({cx - w * s / 2:.1f},{cy - h * s / 2:.1f}) scale({s:.5f})">'
            f'<g transform="{g}" fill="{fill}">{body}</g></g>')


def text(t, font, size, x, y, fill, anchor="start", tracking=0.0):
    return f'<path fill="{fill}" d="{tp(t, font, size, x, y, anchor, tracking)}"/>'


def image(png, x, y, size):
    im = Image.open(png).convert("RGBA").resize((size * 2, size * 2), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()
    return f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/png;base64,{data}"/>'


def dots(x0, y0, x1, y1, step, fill, r=1.2):
    out = []
    y = y0
    while y <= y1:
        x = x0
        while x <= x1:
            out.append(f"M{x:.1f} {y:.1f}h{0.01}")
            x += step
        y += step
    return f'<path d="{"".join(out)}" stroke="{fill}" stroke-width="{r * 2}" stroke-linecap="round"/>'


def svg(w, h, body, radius=0, bg=None):
    rect = f'<rect width="{w}" height="{h}" rx="{radius}" fill="{bg}"/>' if bg else ""
    clip = (f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>' if radius else "")
    inner = f'<g clip-path="url(#c)">{rect}{body}</g>' if radius else rect + body
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"<defs>{clip}</defs>{inner}</svg>")


def banner(app, theme):
    """README header, 1280x400."""
    c = THEMES[theme]
    W, H = 1280, 400
    b = []
    b.append(dots(824, 40, 1260, 380, 22, c["line"]))
    b.append(mark(1060, 215, 420, c["ghost"]))
    # top bar
    b.append(mark(92, 52, 22, c["fg"]))
    b.append(text("YORHA SOFTWARE", "Inter-600", 13, 112, 57, c["fg"], tracking=0.22))
    b.append(text(app["kind"].upper(), "Inter-600", 13, W - 80, 57, c["mute"], "end", 0.22))
    b.append(f'<rect x="80" y="84" width="{W - 160}" height="1" fill="{c["line"]}"/>')
    # identity
    b.append(image(app["icon"], 80, 142, 148))
    tx = 268
    b.append(text(app["name"], "Inter-700", 74, tx, 206, c["fg"], tracking=-0.02))
    b.append(text(app["tagline"], "Inter-400", 26, tx, 252, c["sub"]))
    # bottom row
    b.append(f'<rect x="80" y="330" width="40" height="3" fill="{c["accent"]}"/>')
    b.append(text("  ·  ".join(app["platforms"]).upper(), "Inter-600", 13, 136, 337, c["fg"], tracking=0.22))
    b.append(text(app["tagline_fa"], "Vazirmatn-400", 22, W - 80, 340, c["mute"], "end"))
    return svg(W, H, "".join(b), radius=20, bg=c["bg"])


def social(app):
    """GitHub social preview, 1280x640 (upload in Settings → Social preview)."""
    c = THEMES["light"]
    W, H = 1280, 640
    b = [dots(760, 40, 1250, 600, 24, c["line"]), mark(1010, 320, 600, c["ghost"])]
    b.append(image(app["icon"], 96, 150, 176))
    b.append(text(app["name"], "Inter-700", 96, 96, 420, c["fg"], tracking=-0.02))
    b.append(text(app["tagline"], "Inter-400", 32, 96, 474, c["sub"]))
    b.append(f'<rect x="96" y="540" width="48" height="4" fill="{c["accent"]}"/>')
    lg, lw = logo(0, 0, 44, c["fg"])
    b.append(f'<g transform="translate({W - 96 - lw:.1f},520)">{lg}</g>')
    b.append(text("  ·  ".join(app["platforms"]).upper(), "Inter-600", 15, 164, 548, c["fg"], tracking=0.22))
    return svg(W, H, "".join(b), bg=c["bg"])


def profile(theme):
    """Header for the da3m0nz profile README, 1280x360."""
    c = THEMES[theme]
    W, H = 1280, 360
    b = [dots(760, 30, 1260, 340, 22, c["line"]), mark(1050, 190, 380, c["ghost"])]
    lg, lw = logo(80, 92, 120, c["fg"])
    b.append(lg)
    b.append(text("Desktop apps and tools for the web.", "Inter-400", 26, 82, 268, c["sub"]))
    b.append(f'<rect x="80" y="306" width="40" height="3" fill="{c["accent"]}"/>')
    b.append(text("DESKTOP  ·  WEB  ·  MOBILE  ·  AI", "Inter-600", 13, 136, 313, c["fg"], tracking=0.22))
    b.append(text("DESIGNED BY DA3M0NZ", "Inter-600", 13, W - 80, 313, c["mute"], "end", 0.22))
    return svg(W, H, "".join(b), radius=20, bg=c["bg"])


def chip(label, value, fill=PAPER, color=INK):
    """README badge in the brand style: ink label, coloured value, Inter caps."""
    size, track, pad, h = 11, 0.14, 10, 24
    lw = tw(label, "Inter-600", size, track) + pad * 2
    vw = tw(value, "Inter-600", size, track) + pad * 2
    W = lw + vw
    b = [f'<rect width="{W:.1f}" height="{h}" rx="4" fill="{fill}"/>',
         f'<path d="M4 0H{lw:.1f}V{h}H4A4 4 0 0 1 0 {h - 4}V4A4 4 0 0 1 4 0Z" fill="{INK}"/>',
         text(label, "Inter-600", size, pad, 16, "#C9C7BF", tracking=track),
         text(value, "Inter-600", size, lw + pad, 16, color, tracking=track)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {h}" width="{W:.1f}" height="{h}">'
            + "".join(b) + "</svg>")


def card(app, theme):
    """Project card for the profile README, 600x170."""
    c = THEMES[theme]
    W, H = 600, 170
    b = [dots(430, 20, 590, 160, 16, c["line"]), mark(520, 85, 190, c["ghost"])]
    b.append(image(app["icon"], 28, 37, 96))
    b.append(text(app["name"], "Inter-700", 30, 148, 78, c["fg"], tracking=-0.01))
    b.append(text(app["tagline"], "Inter-400", 15, 148, 104, c["sub"]))
    b.append(f'<rect x="148" y="128" width="24" height="2" fill="{c["accent"]}"/>')
    b.append(text("  ·  ".join(app["platforms"]).upper(), "Inter-600", 10, 182, 133, c["fg"], tracking=0.2))
    return svg(W, H, "".join(b), radius=16, bg=c["bg"])


def wordmarks(out):
    for name, fill in (("logo-ink", INK), ("logo-paper", PAPER)):
        g, w = logo(0, 0, 200, fill)
        (out / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} 200" width="{w:.0f}" height="200">{g}</svg>')
    for name, fill in (("mark-ink", INK), ("mark-paper", PAPER)):
        (out / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">{mark(100, 100, 200, fill)}</svg>')


def render(svgfile, png, width):
    subprocess.run(["rsvg-convert", "-w", str(width), str(svgfile), "-o", str(png)], check=True)


# ---- installer artwork ----
def nsis_sidebar(app, out):
    """Welcome/Finish image, 164x314 (drawn at 2x and reduced for crisp edges)."""
    W, H = 164, 314
    b = [dots(14, 200, 150, 300, 12, HAIRLINE, 0.9), mark(W / 2, 248, 120, PAPER_MID)]
    b.append(image(app["icon"], 42, 46, 80))
    b.append(text(app["name"], "Inter-700", 17, W / 2, 158, INK, "middle"))
    b.append(f'<rect x="{W / 2 - 12}" y="172" width="24" height="2" fill="{GOLD}"/>')
    lg, lw = logo(0, 0, 18, INK)
    b.append(f'<g transform="translate({(W - lw) / 2:.1f},284)">{lg}</g>')
    f = out / "sidebar.svg"
    f.write_text(svg(W, H, "".join(b), bg=PAPER))
    _bmp(f, out / "installer-sidebar.bmp", W, H)


def nsis_header(app, out):
    """Header image on inner pages, 150x57, shown at the right edge."""
    W, H = 150, 57
    b = [image(app["icon"], 104, 10, 37)]
    lg, lw = logo(0, 0, 18, INK)
    b.append(f'<g transform="translate({96 - lw:.1f},20)">{lg}</g>')
    f = out / "header.svg"
    f.write_text(svg(W, H, "".join(b), bg="#FFFFFF"))
    _bmp(f, out / "installer-header.bmp", W, H)


def _bmp(svgfile, bmp, w, h):
    png = svgfile.with_suffix(".png")
    render(svgfile, png, w * 3)
    Image.open(png).convert("RGB").resize((w, h), Image.Resampling.LANCZOS).save(bmp)
    png.unlink()
    svgfile.unlink()


def pkg_background(app, out):
    """macOS Installer background (bottom-left aligned, scaled to fit), 620x418 @2x, light and dark."""
    W, H = 620, 418
    for suffix, c in (("", THEMES["light"]), ("-dark", THEMES["dark"])):
        b = [dots(18, 250, 210, 400, 14, c["line"], 1), mark(110, 330, 170, c["ghost"])]
        lg, lw = logo(0, 0, 22, c["fg"])
        b.append(f'<g transform="translate(26,380)">{lg}</g>')
        f = out / "pkg.svg"
        f.write_text(svg(W, H, "".join(b)))
        render(f, out / f"installer-background{suffix}.png", W * 2)
        f.unlink()


APPS = {
    # Desktop apps (Windows, macOS, Linux), in the order the profile page lists them
    "roozpod": dict(name="RoozPod", kind="Desktop app  ·  Free", tagline="A Persian calendar with notes and reminders.",
                    tagline_fa="تقویم شمسی، یادداشت و یادآور", platforms=["Windows", "macOS"],
                    icon=HERE / "icons" / "roozpod.png"),
    "yorha-fm": dict(name="YoRHa FM", kind="Desktop app  ·  Free", tagline="Internet radio, live TV and podcasts.",
                     tagline_fa="رادیو، تلویزیون زنده و پادکست", platforms=["Windows", "macOS", "Linux"],
                     icon=HERE / "icons" / "yorha-fm.png"),
    "yorify": dict(name="Yorify", kind="Desktop app  ·  Free", tagline="A music player for your local library.",
                   tagline_fa="پخش و مدیریت موسیقی روی رایانه", platforms=["Windows", "macOS", "Linux"],
                   icon=HERE / "icons" / "yorify.png"),
    "catpod": dict(name="CatPod", kind="Desktop app  ·  Free", tagline="A tray cat that runs with your PC, and instant file search.",
                   tagline_fa="گربه‌ای در نوار وظیفه و جستجوی فوری فایل‌ها", platforms=["Windows"],
                   icon=HERE / "icons" / "catpod.png"),
    "podbox": dict(name="PodBox", kind="Desktop app  ·  Free", tagline="Notes, tasks, a Persian calendar and focus.",
                   tagline_fa="یادداشت، کار، تقویم شمسی و تمرکز", platforms=["Windows", "macOS", "Linux", "Android"],
                   icon=HERE / "icons" / "podbox.png"),
    "yorget": dict(name="Yorget", kind="Windows app  ·  Free", tagline="Installs your programs after a fresh Windows install.",
                   tagline_fa="نصب خودکار برنامه‌ها بعد از نصب ویندوز", platforms=["Windows"],
                   icon=HERE / "icons" / "yorget.png"),
    # Browser extensions
    "webpod": dict(name="WebPod", kind="Browser extension  ·  Free", tagline="Persian text, translation and screenshots.",
                   tagline_fa="راست‌چین، ترجمه و ثبت تصویر در مرورگر", platforms=["Chrome 120+"],
                   icon=HERE / "icons" / "webpod.png", extension=True),
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    for key, app in APPS.items():
        d = out / key
        d.mkdir(parents=True, exist_ok=True)
        for theme in THEMES:
            (d / f"banner-{theme}.svg").write_text(banner(app, theme))
        (d / "social.svg").write_text(social(app))
        render(d / "social.svg", d / "social-preview.png", 1280)
        (d / "social.svg").unlink()
        if app.get("extension"):
            (d / "badge-install.svg").write_text(chip("INSTALL", "FROM SOURCE", GOLD, INK))
        else:
            nsis_sidebar(app, d)
            nsis_header(app, d)
            pkg_background(app, d)
            (d / "badge-download.svg").write_text(chip("DOWNLOAD", "LATEST RELEASE", GOLD, INK))
        (d / "badge-platforms.svg").write_text(chip("PLATFORMS", "  ·  ".join(app["platforms"]).upper()))
        (d / "badge-yorha.svg").write_text(chip("MADE BY", "YORHA SOFTWARE", BLUE, PAPER))
    p = out / "profile"
    p.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (p / f"header-{theme}.svg").write_text(profile(theme))
        for key, app in APPS.items():
            (p / f"card-{key}-{theme}.svg").write_text(card(app, theme))
    (out / "logo").mkdir(exist_ok=True)
    wordmarks(out / "logo")
