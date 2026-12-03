"""Make a social-media image of the matches you pick.

    python3 generator/post.py                 list upcoming tips, numbered
    python3 generator/post.py 1 3 5           square-ish feed post (1080x1350) of picks 1, 3 and 5
    python3 generator/post.py 1 3 5 --story   WhatsApp status / Instagram story (1080x1920)
    python3 generator/post.py all             every upcoming tip (max 8)

Images are saved in posts/.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
MAX_PICKS = 8

NAVY, CARD, LINE = (11, 15, 46), (21, 27, 74), (42, 50, 112)
WHITE, MUTED = (244, 246, 255), (169, 178, 230)
LIME, ORANGE, PINK, CYAN = (198, 255, 26), (255, 106, 43), (255, 46, 136), (43, 228, 255)

FONT_FILES = {
    "bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"],
    "italic": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "regular": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"],
}


def font(kind, size):
    for path in FONT_FILES[kind]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def upcoming(tz):
    preds = json.loads((ROOT / "data" / "predictions.json").read_text()).values()
    now = datetime.now(timezone.utc)
    rows = [p for p in preds if p["outcome"] == "pending"
            and datetime.fromisoformat(p["utc"].replace("Z", "+00:00")) > now]
    return sorted(rows, key=lambda p: p["utc"])


def local(p, tz):
    return datetime.fromisoformat(p["utc"].replace("Z", "+00:00")).astimezone(tz)


def name(p, side):
    return p.get(f"{side}_short") or p[side]


def fit(draw, text, kind, size, max_w, min_size=24):
    """Largest font (down to min_size) at which text fits max_w; ellipsize if still too long."""
    while size > min_size and draw.textlength(text, font=font(kind, size)) > max_w:
        size -= 2
    f = font(kind, size)
    while draw.textlength(text, font=f) > max_w and len(text) > 4:
        text = text[:-2].rstrip() + "…"
    return text, f


def background(w, h):
    img = Image.new("RGB", (w, h), NAVY)
    glow = Image.new("RGB", (w, h), NAVY)
    g = ImageDraw.Draw(glow)
    g.ellipse((w * 0.45, -h * 0.15, w * 1.3, h * 0.35), fill=(70, 30, 130))
    g.ellipse((-w * 0.4, h * 0.55, w * 0.5, h * 1.1), fill=(15, 61, 110))
    return Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 0.9)


def gradient_bar(w, h):
    bar = Image.new("RGB", (w, h))
    px = bar.load()
    for x in range(w):
        t = x / (w - 1)
        c = tuple(int(ORANGE[i] + (PINK[i] - ORANGE[i]) * t) for i in range(3))
        for y in range(h):
            px[x, y] = c
    return bar


def render(picks, cfg, tz, story=False):
    W, H = (1080, 1920) if story else (1080, 1350)
    M = 60  # side margin
    img = background(W, H)
    d = ImageDraw.Draw(img)

    # Header band with logo
    head_h = 150
    img.paste(gradient_bar(W, head_h), (0, 0))
    site = cfg["site_name"]
    caps = [i for i, ch in enumerate(site) if ch.isupper()]
    cut = caps[-1] if len(caps) > 1 else len(site)
    a, b = site[:cut], site[cut:]
    fa, fb = font("italic", 70), font("bold", 64)
    x = M
    d.text((x, head_h / 2), a, font=fa, fill=WHITE, anchor="lm")
    x += d.textlength(a, font=fa) + 14
    if b:
        bw = d.textlength(b, font=fb) + 32
        d.rounded_rectangle((x, 36, x + bw, head_h - 36), radius=14, fill=LIME)
        d.text((x + bw / 2, head_h / 2 + 2), b, font=fb, fill=NAVY, anchor="mm")
    d.rounded_rectangle((W - M - 96, 50, W - M, 100), radius=10, fill=NAVY)
    d.text((W - M - 48, 75), "18+", font=font("bold", 30), fill=LIME, anchor="mm")

    # Title
    days = sorted({local(p, tz).date() for p in picks})
    today = datetime.now(tz).date()
    title = "TODAY'S PICKS" if days == [today] else "TOP PICKS"
    if len(days) == 1:
        date_line = f"{days[0]:%A %d %B %Y}"
    else:
        date_line = f"{days[0]:%a %d %b} – {days[-1]:%a %d %b %Y}"
    y = head_h + 70
    d.text((M, y), title, font=font("bold", 76), fill=WHITE, anchor="ls")
    d.text((M, y + 54), date_line.upper(), font=font("bold", 30), fill=LIME, anchor="ls")

    # Pick cards
    footer_h = 170
    top = y + 100
    avail = H - footer_h - top
    gap = 18
    card_h = min(230 if story else 200, (avail - gap * (len(picks) - 1)) / len(picks))
    scale = card_h / 200
    top += (avail - (len(picks) * card_h + gap * (len(picks) - 1))) / 2  # center few picks
    for i, p in enumerate(picks):
        cy = top + i * (card_h + gap)
        d.rounded_rectangle((M, cy, W - M, cy + card_h), radius=22, fill=CARD, outline=LINE, width=2)
        d.rounded_rectangle((M, cy, M + 10, cy + card_h), radius=5, fill=ORANGE if i % 2 else LIME)
        pad = M + 36
        conf = f"{round(p['tip']['prob'] * 100)}%"
        pf = font("bold", int(46 * scale))
        pw = d.textlength(conf, font=pf) + 44 * scale
        ph = 74 * scale
        px1 = W - M - 30
        d.rounded_rectangle((px1 - pw, cy + card_h / 2 - ph / 2, px1, cy + card_h / 2 + ph / 2),
                            radius=ph / 2, fill=LIME)
        d.text((px1 - pw / 2, cy + card_h / 2), conf, font=pf, fill=NAVY, anchor="mm")
        text_w = px1 - pw - 30 - pad

        meta = f"{local(p, tz):%H:%M} EAT  ·  {p['comp_name']}"
        if len(days) > 1:
            meta = f"{local(p, tz):%a} " + meta
        meta, mf = fit(d, meta.upper(), "bold", int(26 * scale), text_w, 16)
        d.text((pad, cy + 50 * scale), meta, font=mf, fill=CYAN, anchor="ls")
        match, tf = fit(d, f"{name(p, 'home')} vs {name(p, 'away')}", "bold", int(46 * scale), text_w, 22)
        d.text((pad, cy + 112 * scale), match, font=tf, fill=WHITE, anchor="ls")
        tip, tipf = fit(d, p["tip"]["label"], "bold", int(38 * scale), text_w, 20)
        d.text((pad, cy + 166 * scale), tip, font=tipf, fill=ORANGE, anchor="ls")

    # Footer
    fy = H - footer_h
    d.line((M, fy + 10, W - M, fy + 10), fill=LINE, width=2)
    url = cfg["base_url"].replace("https://", "").replace("http://", "").rstrip("/")
    url, uf = fit(d, f"Full analysis: {url}", "bold", 36, W - 2 * M, 22)
    d.text((W / 2, fy + 70), url, font=uf, fill=WHITE, anchor="mm")
    d.text((W / 2, fy + 125), "18+ only · Tips are model estimates, never guaranteed · Bet responsibly",
           font=font("regular", 24), fill=MUTED, anchor="mm")
    return img


def main(argv):
    cfg = json.loads((ROOT / "config.json").read_text())
    tz = ZoneInfo(cfg["timezone"])
    rows = upcoming(tz)
    story = "--story" in argv
    args = [a for a in argv if a != "--story"]
    if not rows:
        sys.exit("No upcoming tips. Run python3 generator/build.py first.")
    if not args:
        print("Upcoming tips (pick by number):\n")
        for i, p in enumerate(rows, 1):
            print(f"{i:>3}. {local(p, tz):%a %H:%M}  {name(p, 'home')} vs {name(p, 'away')}"
                  f"  [{p['comp_name']}]  ->  {p['tip']['label']} ({round(p['tip']['prob'] * 100)}%)")
        print("\nExample: python3 generator/post.py 1 3 5   (add --story for 1080x1920)")
        return
    if args == ["all"]:
        picks = rows[:MAX_PICKS]
    else:
        try:
            idx = [int(a) for a in args]
        except ValueError:
            sys.exit("Give pick numbers from the list, e.g. 1 3 5")
        bad = [i for i in idx if not 1 <= i <= len(rows)]
        if bad:
            sys.exit(f"No tip numbered {bad[0]}. Run without arguments to see the list.")
        picks = [rows[i - 1] for i in dict.fromkeys(idx)]
    if len(picks) > MAX_PICKS:
        sys.exit(f"Pick at most {MAX_PICKS} matches so the image stays readable.")
    picks.sort(key=lambda p: p["utc"])
    img = render(picks, cfg, tz, story)
    out = ROOT / "posts"
    out.mkdir(exist_ok=True)
    stamp = datetime.now(tz).strftime("%Y-%m-%d-%H%M")
    path = out / f"sportslot-{'story' if story else 'post'}-{stamp}.png"
    img.save(path, optimize=True)
    print(f"Saved {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
