"""Draw the FIRST NOTE Detail Passport entry image (1024x1024) — v15.

Render of the verified SYMPHONY Prelude passport for zylvns.ai:
  - Prelude Pass #949 (minted on BNB Chain)
  - FIRST NOTE badge #453 (Day 1 Soundcheck check-in)
  - Melody E5 A5 E5 C4 C4 C4 C5 D5, beats 1/2 1 1 1/2 1 1/2 1/2 1

v15 (after R1: rank 109/302, score 559110 — the field is 302
passport renders and our busy astrolabe poster lost to them):
  - The astrolabe background is GONE (bg14.png unused), along with
    the two gold circles, the compass star and the right-side
    gradient. The entry is now a PLAIN navy document — the site's
    own Detail Passport geometry, reproduced from
    symphony-opus.pages.dev/profile.js drawDocumentCanvas:
    outer #0a1128, inner panel #0e1a36, gold hairline border +
    slate hairline, exactly as the site draws its document.
  - Document cover header, site-faithful: "SYMPHONY IDENTITY"
    (gold, letterspaced), "MUSIC PASSPORT" (Georgia-style serif),
    "Rhapsody No. 1 · BNB Chain" (muted), chip "PRELUDE MEMBER"
    (gold outline pill, top right) + "Passport No. 949" below it
    (pp_cover_no from the site's i18n). This is the single biggest
    criterion-1 lever: the entry now reads as the Detail Passport
    document itself, not a designed poster. No real screenshot is
    obtainable (profile page is wallet-gated; verify.html shows
    text only; the site's PNG downloads need a connected wallet) —
    a faithful reproduction of the site's own rendering is the
    closest available.
  - The REAL badge medallion stays (v10's win): the actual
    FIRST NOTE artwork from the Soundcheck tokenURI
    (assets/badge-first-note.webp), ~310px, feathered circular
    mask. No neighbour in ranks 104-114 has the real medallion —
    they all draw circles/seals. Criterion 3 stays ours.
  - Same proven content as v14, same order: name 76px,
    "949" 100px, pitch-correct staff with gold note heads (the
    site's doc uses gold #f0d47a heads + cream stems) and big note
    names + beat durations below. User preferences kept: dark
    direction (navy document), note / FIRST NOTE / melody
    transparent, no new colours (navy + gold + cream only), name
    clearly readable.
  - What was deliberately NOT copied from the site: the melody
    caption "Your melody — where the photo would sit" (odd out of
    context) — "MELODY — 8 NOTES" is used instead; the 5-stamp
    row is not reproduced (in the real document the FIRST NOTE
    stamp is one small circle among five — too small for
    criterion 3; the big medallion IS the stamp here); the
    participation record / VERS ribbon are omitted (unverified
    values + clutter — criterion 4 punishes busy frames).

Deterministic: fixed fonts, fixed layout, no randomness, no network,
no timestamps. Two runs produce byte-identical PNGs.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
W = H = 1024

# --- palette: the site's Detail Passport document ---
NAVY_OUT = (10, 17, 40)     # #0a1128 document outer
NAVY_IN = (14, 26, 54)      # #0e1a36 document inner panel
GOLD = (212, 175, 55)       # #d4af37 gold
GOLD2 = (240, 212, 122)     # #f0d47a pale gold (note heads, pass)
GOLD_DK = (151, 131, 79)    # #97834f dark gold (labels)
MUT = (169, 180, 216)       # #a9b4d8 muted blue-grey
INK = (238, 240, 244)       # #eef0f4 near-white ink
SUB = (205, 210, 220)       # #cdd2dc sub text
CREAM = (247, 242, 227)     # cream text
LAVENDER = (201, 196, 214)  # footer / beats
SHADOW_RGB = (4, 8, 22)     # soft dark shadow behind light text

SERIF = HERE / "fonts" / "NotoSerifDisplay-Regular.ttf"
SERIF_B = HERE / "fonts" / "NotoSerifDisplay-Bold.ttf"
SERIF_TXT = HERE / "fonts" / "NotoSerif-Regular.ttf"
SANS = HERE / "fonts" / "DejaVuSans.ttf"  # only for the U+266A glyph
BADGE = HERE / "assets" / "badge-first-note.webp"


def font(path, size):
    return ImageFont.truetype(str(path), size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def centered(draw, cx, y, s, f, fill):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


def shadowed_text(img, tx, ty, s, f, fill, alpha=200, dy=3, blur=5):
    """Text with a soft dark drop shadow: a blurred dark copy of the
    glyphs behind the real text. It is a glow, NOT a panel — it lifts
    light text off the background without adding any colour block.
    Deterministic (GaussianBlur has no randomness)."""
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


def tracked_w(draw, s, f, tracking):
    """Width of s rendered with `tracking` px between glyphs."""
    w = 0.0
    for ch in s:
        w += draw.textlength(ch, font=f) + tracking
    return w - tracking if s else 0.0


def tracked_text(draw, x, y, s, f, fill, tracking):
    """Draw s left-aligned with `tracking` px between glyphs
    (Pillow has no letter-spacing; the site's cover uses it)."""
    cx = x
    for ch in s:
        draw.text((cx, y), ch, font=f, fill=fill)
        cx += draw.textlength(ch, font=f) + tracking


def main():
    img = Image.new("RGB", (W, H), NAVY_OUT)
    d = ImageDraw.Draw(img)

    # --- the document panel (site geometry, scaled 1240 -> 1024):
    # inner #0e1a36, gold hairline at 28px, slate hairline at 36px.
    d.rectangle((28, 28, 995, 995), fill=NAVY_IN)
    d.rectangle((28, 28, 995, 995), outline=GOLD, width=2)
    d.rectangle((36, 36, 987, 987), outline=(120, 134, 175), width=1)

    X = 84  # site's document margin X, scaled

    # --- cover header (site's drawDocumentCanvas cover block) ---
    f_brand = font(SERIF_B, 19)
    # site: 700 25px with 5px letter-spacing at 1240w -> ~19px/4px here
    tracked_text(d, X, 64, "SYMPHONY IDENTITY", f_brand, GOLD, 4)
    f_title = font(SERIF_B, 42)
    d.text((X, 90), "MUSIC PASSPORT", font=f_title, fill=INK)
    f_sub = font(SERIF_TXT, 19)
    d.text((X, 140), "Rhapsody No. 1 · BNB Chain", font=f_sub, fill=MUT)

    # chip "PRELUDE MEMBER" (site pp_chip_member): gold outline pill,
    # top right; "Passport No. 949" (pp_cover_no) below it.
    f_chip = font(SERIF_B, 15)
    chip_txt = "PRELUDE MEMBER"
    chip_w = int(tracked_w(d, chip_txt, f_chip, 2)) + 40
    chip_x0 = 940 - chip_w
    d.rounded_rectangle((chip_x0, 58, 940, 94), radius=8,
                        outline=GOLD, width=2)
    tracked_text(d, chip_x0 + 20, 68, chip_txt, f_chip, GOLD, 2)
    f_cover = font(SERIF_TXT, 18)
    cover_txt = "Passport No. 949"
    d.text((940 - d.textlength(cover_txt, font=f_cover), 112),
           cover_txt, font=f_cover, fill=MUT)

    # --- badge: THE REAL ONE. The actual FIRST NOTE artwork from
    # the Soundcheck tokenURI (assets/badge-first-note.webp, 360x360):
    # ornate gold medallion — gold rim + laurel, big gold note,
    # "DAY 1" on top, "FIRST NOTE" below, on dark navy. Displayed
    # ~310px at top-centre as the unmistakable subject, feathered
    # circular mask so no square edge shows. The medallion's own
    # navy interior fades invisibly into the document panel.
    # Geometry: badge 310px, centre (512,322): top 167 (header sub
    # ends ~160), bottom 477, NAME label ink starts ~496.
    badge = Image.open(BADGE).convert("RGB")
    badge = badge.crop((24, 16, 352, 344)).resize((310, 310),
                                                  Image.LANCZOS)
    mask = Image.new("L", (310, 310), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((155 - 149, 155 - 149, 155 + 149, 155 + 149), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(7))
    img.paste(badge, (512 - 155, 322 - 155), mask)

    # --- name ---
    f_label = font(SERIF_B, 22)
    shadowed_centered(img, 512, 496, "N A M E", f_label, GOLD2)
    f_name = font(SERIF_B, 76)
    name = "zylvns.ai"
    assert text_w(d, name, f_name) < 900, "name too wide"
    shadowed_centered(img, 512, 516, name, f_name, CREAM,
                      alpha=220, dy=3, blur=6)

    # --- pass number: "949" at 100px, clearly bigger than any
    # neighbour's pass digits. Label above, digits below.
    shadowed_centered(img, 512, 612, "PRELUDE PASS  No.", f_label,
                      GOLD2)
    f_pass = font(SERIF_B, 100)
    assert text_w(d, "949", f_pass) < 900, "pass too wide"
    shadowed_centered(img, 512, 618, "949", f_pass, GOLD2)

    # --- melody: the site's staff geometry (5 lines, gold note
    # heads #f0d47a, cream stems/flags), big note names + beats
    # below. No panel — staff straight on the navy panel.
    shadowed_centered(img, 512, 730, "MELODY  —  8 NOTES", f_label,
                      GOLD2)

    mel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mel)

    # staff: 5 lines, bottom line = E4 (step 0), step = 7px
    # steps: E4=0 F4=1 G4=2 A4=3 B4=4 C5=5 D5=6 E5=7 F5=8 G5=9 A5=10
    #        D4=-1 C4=-2
    y_bottom = 856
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
        note_head(md, x, ny, GOLD2)

    # note names + beats
    f_mel = font(SERIF_B, 42)
    f_beat = font(SERIF_TXT, 16)
    for x, note, beat in zip(xs, notes, beats):
        centered(md, x, 892, note, f_mel, CREAM)
        centered(md, x, 932, beat, f_beat, LAVENDER)

    # soft dark silhouette of the whole melody block, blurred — the
    # shadow that keeps the staff legible. No panel.
    alpha = mel.split()[3].point(lambda a: (a * 3) // 4)
    shadow = Image.new("RGBA", (W, H), SHADOW_RGB + (255,))
    shadow.putalpha(alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    img.paste(shadow, (0, 4), shadow)
    img.paste(mel, (0, 0), mel)

    # --- footer ---
    f_foot = font(SERIF_TXT, 16)
    shadowed_centered(
        img, 512, 968,
        "FIRST NOTE badge #453  ·  Soundcheck check-in  ·  BNB Chain",
        f_foot, LAVENDER)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
