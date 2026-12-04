"""Draw the FIRST NOTE Detail Passport entry image (1024x1024) — v4.

Render of the verified SYMPHONY Prelude passport for zylvns.ai:
  - Prelude Pass #949 (minted on BNB Chain)
  - FIRST NOTE badge #453 (Day 1 Soundcheck check-in)
  - Melody E5 A5 E5 C4 C4 C4 C5 D5, beats 1/2 1 1 1/2 1 1/2 1/2 1

A real screenshot of the passport stamp could not be obtained (the
profile page is wallet-gated and no wallet can connect from here),
so this is a clean programmatic render of the verified facts.

v5 (user direction): background swapped to the user's astrolabe /
star-chart artwork — clean dark charcoal with faint gold chart
arcs sweeping in from the right edge. The chart's cover text
("NOW LOADING" banner, Japanese title, studio line, vertical
strips, ring numerals XI/IX near the content) was painted over
with flipped clean-texture copies (see work/build_bg_v5.py), so
no cover text survives; only thin gold chart linework remains,
and it never crosses the content. Layout, fonts, badge and
melody are unchanged from v4 (transparent badge ring + note,
transparent staff, serif, 76px name with shadow).

Layout and text positions are unchanged from v2/v3 (the name/pass
spacing fix is preserved: the "y" descender clears the gold pass
label by >=20px of ink-to-ink space).

Deterministic: fixed fonts, fixed layout, no randomness, no network,
no timestamps. Two runs produce byte-identical PNGs.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
W = H = 1024

# --- palette ---
NAVY = (13, 27, 46)        # outer mat
GOLD = (185, 138, 31)      # gold accents / borders
GOLD_LIGHT = (201, 162, 39)
GOLD_PALE = (227, 200, 120)  # pale gold for text on the dark sky
CREAM = (247, 242, 227)    # cream text on the dark sky
LAVENDER = (201, 196, 214)  # footer / beats on the dark sky
WHITE = (255, 255, 255)
INK = (27, 42, 74)         # navy text (on the gold pill only)
SHADOW_RGB = (4, 8, 22)    # soft dark shadow behind light text

SERIF = HERE / "fonts" / "NotoSerifDisplay-Regular.ttf"
SERIF_B = HERE / "fonts" / "NotoSerifDisplay-Bold.ttf"
SERIF_TXT = HERE / "fonts" / "NotoSerif-Regular.ttf"
SANS = HERE / "fonts" / "DejaVuSans.ttf"  # only for the U+266A glyph
BG = HERE / "assets" / "bg.png"


def font(path, size):
    return ImageFont.truetype(str(path), size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def centered(draw, cx, y, s, f, fill):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


def shadowed_text(img, tx, ty, s, f, fill, alpha=200, dy=3, blur=5):
    """Text with a soft dark drop shadow: a blurred dark copy of the
    glyphs behind the real text. It is a glow, NOT a panel — it lifts
    light text off the busy starry sky without adding any colour
    block. Deterministic (GaussianBlur has no randomness)."""
    d = ImageDraw.Draw(img)
    bbox = d.textbbox((0, 0), s, font=f)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    pad = blur * 3 + 2
    layer = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text((pad - bbox[0], pad - bbox[1]), s, font=f,
            fill=SHADOW_RGB + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.paste(layer, (int(tx + bbox[0] - pad), int(ty + bbox[1] - pad + dy)),
              layer)
    d.text((tx, ty), s, font=f, fill=fill)


def shadowed_centered(img, cx, y, s, f, fill, **kw):
    d = ImageDraw.Draw(img)
    w = d.textlength(s, font=f)
    shadowed_text(img, cx - w / 2, y, s, f, fill, **kw)


def note_head(draw, cx, cy, fill, rx=11, ry=8):
    """Filled ellipse note head, slightly tilted, via a rotated layer."""
    layer = Image.new("RGBA", (rx * 2 + 8, ry * 2 + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse((4, 4, 4 + rx * 2, 4 + ry * 2), fill=fill + (255,))
    layer = layer.rotate(18, expand=False, resample=Image.BICUBIC)
    draw._image.paste(layer, (int(cx - rx - 4), int(cy - ry - 4)), layer)


def compass_star(draw, cx, cy, r, fill, fill_inner):
    """8-point compass star (like the cover's gold star): thin long
    rays plus a smaller inner 8-point star rotated 22.5 degrees."""
    pts = []
    for i in range(16):
        ang = math.pi / 2 + i * math.pi / 8
        rad = r if i % 2 == 0 else r * 0.20
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    draw.polygon(pts, fill=fill)
    pts2 = []
    for i in range(16):
        ang = math.pi / 2 + math.pi / 8 + i * math.pi / 8
        rad = r * 0.45 if i % 2 == 0 else r * 0.45 * 0.28
        pts2.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    draw.polygon(pts2, fill=fill_inner)
    draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=fill_inner)


def main():
    img = Image.new("RGB", (W, H), NAVY)
    # starry-sky background inside the card
    bg = Image.open(BG).convert("RGB")
    assert bg.size == (W, H), f"bg size {bg.size}"
    img.paste(bg.crop((16, 16, 1007, 1007)), (16, 16))
    d = ImageDraw.Draw(img)

    # --- card: double gold border over the sky ---
    d.rectangle((16, 16, 1007, 1007), outline=GOLD, width=4)
    d.rectangle((28, 28, 995, 995), outline=GOLD_LIGHT, width=2)

    # --- compass star accent, left margin beside the badge ---
    compass_star(d, 210, 260, 62, GOLD_LIGHT, GOLD_PALE)

    # --- header ---
    f_head = font(SERIF_B, 34)
    shadowed_centered(img, 512, 44, "SYMPHONY  ·  DETAIL PASSPORT",
                      f_head, CREAM)
    d.line((120, 92, 904, 92), fill=GOLD, width=3)

    # --- badge: TRANSPARENT. No green fill, no panel — a thin gold
    # ring (outline only) around a big gold note + FIRST NOTE, all
    # straight on the starry sky. The ring keeps the badge reading
    # as one medallion and as the unmistakable subject. ---
    cx, cy, r = 512, 250, 148
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD_LIGHT, width=6)
    d.ellipse((cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14),
              outline=GOLD_LIGHT, width=2)
    # big gold eighth-note glyph
    f_note = font(SANS, 185)
    nw = text_w(d, "\u266a", f_note)
    shadowed_text(img, cx - nw / 2, cy - 122, "\u266a", f_note, GOLD_PALE)
    # FIRST NOTE inside the ring, directly on the sky
    f_badge = font(SERIF_B, 32)
    badge_w = text_w(d, "FIRST NOTE", f_badge)
    assert badge_w < 240, f"FIRST NOTE too wide: {badge_w}"
    shadowed_centered(img, cx, 315, "FIRST NOTE", f_badge, CREAM)

    # --- DAY 1 pill (small gold label; kept — user only objected to
    # the big green/mint blocks) ---
    f_pill = font(SERIF_B, 30)
    pill_text = "DAY 1  ·  SOUNDCHECK"
    pw = text_w(d, pill_text, f_pill)
    px0, px1 = 512 - pw / 2 - 34, 512 + pw / 2 + 34
    d.rounded_rectangle((px0, 416, px1, 454), radius=19, fill=GOLD)
    centered(d, 512, 421, pill_text, f_pill, INK)

    # --- name (v2 spacing preserved; 76px + stronger shadow so it
    # reads clearly on the busy sky) ---
    f_label = font(SERIF_B, 24)
    shadowed_centered(img, 512, 462, "N A M E", f_label, GOLD_PALE)
    f_name = font(SERIF_B, 76)
    name = "zylvns.ai"
    assert text_w(d, name, f_name) < 900, "name too wide"
    shadowed_centered(img, 512, 482, name, f_name, CREAM,
                      alpha=220, dy=3, blur=6)

    # --- pass number ---
    shadowed_centered(img, 512, 594, "PRELUDE PASS  No.", f_label, GOLD_PALE)
    f_pass = font(SERIF_B, 88)
    assert text_w(d, "949", f_pass) < 900, "pass too wide"
    shadowed_centered(img, 512, 608, "949", f_pass, GOLD_PALE)

    # --- melody: NO panel. Staff + notes + names straight on the
    # sky, in cream/pale gold, drawn on a transparent layer whose
    # blurred dark silhouette sits behind it (shadow, not a block).
    shadowed_centered(img, 512, 716, "MELODY  —  8 NOTES", f_label,
                      GOLD_PALE)

    mel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mel)

    # staff: 5 lines, bottom line = E4 (step 0), step = 7px
    # steps: E4=0 F4=1 G4=2 A4=3 B4=4 C5=5 D5=6 E5=7 F5=8 G5=9 A5=10
    #        D4=-1 C4=-2
    y_bottom = 866
    step = 7
    for i in range(5):
        y = y_bottom - i * 2 * step
        md.line((110, y, 914, y), fill=CREAM, width=3)

    notes = ["E5", "A5", "E5", "C4", "C4", "C4", "C5", "D5"]
    beats = ["1/2", "1", "1", "1/2", "1", "1/2", "1/2", "1"]
    pitch = {"C4": -2, "D4": -1, "E4": 0, "F4": 1, "G4": 2, "A4": 3,
             "B4": 4, "C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}
    xs = [150 + i * (724 / 7) for i in range(8)]
    for x, note, beat in zip(xs, notes, beats):
        ny = y_bottom - pitch[note] * step
        # ledger lines for A5 (step 10) and C4 (step -2)
        if pitch[note] in (10, -2):
            md.line((x - 18, ny, x + 18, ny), fill=CREAM, width=3)
        # stem: down for notes above the middle line (step >= 5), else up
        if pitch[note] >= 5:
            md.line((x - 9, ny, x - 9, ny + 38), fill=CREAM, width=3)
            if beat == "1/2":
                md.polygon([(x - 9, ny + 38), (x + 8, ny + 48),
                            (x - 6, ny + 52)], fill=CREAM)
        else:
            md.line((x + 9, ny, x + 9, ny - 38), fill=CREAM, width=3)
            if beat == "1/2":
                md.polygon([(x + 9, ny - 38), (x + 24, ny - 28),
                            (x + 12, ny - 24)], fill=CREAM)
        note_head(md, x, ny, CREAM)

    # note names + beats
    f_mel = font(SERIF_B, 46)
    f_beat = font(SERIF_TXT, 18)
    for x, note, beat in zip(xs, notes, beats):
        centered(md, x, 908, note, f_mel, CREAM)
        centered(md, x, 952, beat, f_beat, LAVENDER)

    # soft dark silhouette of the whole melody block, blurred — the
    # shadow that keeps the staff legible on the sky. No panel.
    alpha = mel.split()[3].point(lambda a: (a * 3) // 4)
    shadow = Image.new("RGBA", (W, H), SHADOW_RGB + (255,))
    shadow.putalpha(alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    img.paste(shadow, (0, 4), shadow)
    img.paste(mel, (0, 0), mel)

    # --- footer ---
    f_foot = font(SERIF_TXT, 18)
    shadowed_centered(
        img, 512, 976,
        "FIRST NOTE badge #453  ·  Soundcheck check-in  ·  BNB Chain",
        f_foot, LAVENDER)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
