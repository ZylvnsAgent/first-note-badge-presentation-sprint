"""Draw the FIRST NOTE Detail Passport entry image (1024x1024).

Render of the verified SYMPHONY Prelude passport for zylvns.ai:
  - Prelude Pass #949 (minted on BNB Chain)
  - FIRST NOTE badge #453 (Day 1 Soundcheck check-in)
  - Melody E5 A5 E5 C4 C4 C4 C5 D5, beats 1/2 1 1 1/2 1 1/2 1/2 1

A real screenshot of the passport stamp could not be obtained (the
profile page is wallet-gated and no wallet can connect from here),
so this is a clean programmatic render of the verified facts, in the
passport's own cream-and-gold identity. Differentiators vs the only
other entry (teguezz): tighter framing (navy mat), a drawn music
staff with the 8 notes at their true pitches, a larger name and a
larger melody row.

Deterministic: fixed fonts, fixed layout, no randomness, no network,
no timestamps. Two runs produce byte-identical PNGs.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# --- palette ---
NAVY = (13, 27, 46)        # outer mat
CREAM = (247, 242, 227)    # card
GOLD = (185, 138, 31)      # gold accents / pass number
GOLD_LIGHT = (201, 162, 39)
GREEN = (14, 59, 44)       # badge circle
INK = (27, 42, 74)         # navy text
TEAL = (46, 107, 94)       # melody label / beats
TEAL_BG = (227, 241, 235)  # melody strip
GREY = (110, 110, 110)     # footer
WHITE = (255, 255, 255)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def centered(draw, cx, y, s, f, fill):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


def note_head(draw, cx, cy, fill, rx=11, ry=8):
    """Filled ellipse note head, slightly tilted, via a rotated layer."""
    layer = Image.new("RGBA", (rx * 2 + 8, ry * 2 + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse((4, 4, 4 + rx * 2, 4 + ry * 2), fill=fill + (255,))
    layer = layer.rotate(18, expand=False, resample=Image.BICUBIC)
    draw._image.paste(layer, (int(cx - rx - 4), int(cy - ry - 4)), layer)


def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # --- card: cream with double gold border ---
    d.rectangle((16, 16, 1007, 1007), fill=CREAM)
    d.rectangle((16, 16, 1007, 1007), outline=GOLD, width=4)
    d.rectangle((28, 28, 995, 995), outline=GOLD_LIGHT, width=2)

    # --- header ---
    f_head = font(SANS_B, 34)
    centered(d, 512, 44, "SYMPHONY  ·  DETAIL PASSPORT", f_head, INK)
    d.line((120, 92, 904, 92), fill=GOLD, width=3)

    # --- badge circle ---
    cx, cy, r = 512, 250, 148
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD_LIGHT, width=8)
    d.ellipse((cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16),
              outline=GOLD_LIGHT, width=2)
    # big gold eighth-note glyph
    f_note = font(SANS, 170)
    nw = text_w(d, "\u266a", f_note)
    d.text((cx - nw / 2, cy - 118), "\u266a", font=f_note, fill=GOLD_LIGHT)
    # FIRST NOTE inside the circle — small enough to fit the circle's
    # width at this height (circle narrows toward its bottom edge)
    f_badge = font(SANS_B, 30)
    badge_w = text_w(d, "FIRST NOTE", f_badge)
    assert badge_w < 240, f"FIRST NOTE too wide: {badge_w}"
    centered(d, cx, 318, "FIRST NOTE", f_badge, WHITE)

    # --- DAY 1 pill ---
    f_pill = font(SANS_B, 30)
    pill_text = "DAY 1  ·  SOUNDCHECK"
    pw = text_w(d, pill_text, f_pill)
    px0, px1 = 512 - pw / 2 - 34, 512 + pw / 2 + 34
    d.rounded_rectangle((px0, 416, px1, 454), radius=19, fill=GOLD)
    centered(d, 512, 421, pill_text, f_pill, INK)

    # --- name ---
    # v2 polish: the 76px name's "y" descender (ink bottom 581) exactly
    # touched the gold pass label (ink top 581). Name is now 72px and
    # shifted up, pass block shifted down, so the descender clears the
    # label by 24px of ink-to-ink space.
    f_label = font(SANS_B, 24)
    centered(d, 512, 465, "N A M E", f_label, GOLD)
    f_name = font(SANS_B, 72)
    name = "zylvns.ai"
    assert text_w(d, name, f_name) < 900, "name too wide"
    centered(d, 512, 490, name, f_name, INK)

    # --- pass number ---
    centered(d, 512, 592, "PRELUDE PASS  No.", f_label, GOLD)
    f_pass = font(SANS_B, 96)
    assert text_w(d, "949", f_pass) < 900, "pass too wide"
    centered(d, 512, 613, "949", f_pass, GOLD)

    # --- melody strip ---
    d.rounded_rectangle((64, 712, 960, 972), radius=18, fill=TEAL_BG)
    centered(d, 512, 722, "MELODY  —  8 NOTES", f_label, TEAL)

    # staff: 5 lines, bottom line = E4 (step 0), step = 7px
    # steps: E4=0 F4=1 G4=2 A4=3 B4=4 C5=5 D5=6 E5=7 F5=8 G5=9 A5=10
    #        D4=-1 C4=-2
    y_bottom = 866
    step = 7
    for i in range(5):
        y = y_bottom - i * 2 * step
        d.line((110, y, 914, y), fill=TEAL, width=2)

    notes = ["E5", "A5", "E5", "C4", "C4", "C4", "C5", "D5"]
    beats = ["1/2", "1", "1", "1/2", "1", "1/2", "1/2", "1"]
    pitch = {"C4": -2, "D4": -1, "E4": 0, "F4": 1, "G4": 2, "A4": 3,
             "B4": 4, "C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}
    xs = [150 + i * (724 / 7) for i in range(8)]
    for x, note, beat in zip(xs, notes, beats):
        ny = y_bottom - pitch[note] * step
        # ledger lines for A5 (step 10) and C4 (step -2)
        if pitch[note] in (10, -2):
            d.line((x - 18, ny, x + 18, ny), fill=TEAL, width=3)
        # stem: down for notes above the middle line (step >= 5), else up
        if pitch[note] >= 5:
            d.line((x - 9, ny, x - 9, ny + 38), fill=INK, width=3)
            if beat == "1/2":
                d.polygon([(x - 9, ny + 38), (x + 8, ny + 48),
                           (x - 6, ny + 52)], fill=INK)
        else:
            d.line((x + 9, ny, x + 9, ny - 38), fill=INK, width=3)
            if beat == "1/2":
                d.polygon([(x + 9, ny - 38), (x + 24, ny - 28),
                           (x + 12, ny - 24)], fill=INK)
        note_head(d, x, ny, INK)

    # note names + beats
    f_mel = font(SANS_B, 46)
    f_beat = font(SANS, 18)
    for x, note, beat in zip(xs, notes, beats):
        centered(d, x, 908, note, f_mel, INK)
        centered(d, x, 952, beat, f_beat, TEAL)

    # --- footer ---
    f_foot = font(SANS, 18)
    centered(d, 512, 976,
             "FIRST NOTE badge #453  ·  Soundcheck check-in  ·  BNB Chain",
             f_foot, GREY)

    img.save("entry.png", format="PNG")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
