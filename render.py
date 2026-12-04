"""Build-time poster renderer for the make.fun bounty news-image-20261204.

Needs Pillow, so it runs only on the build machine. It lays out a newspaper
front page for Friday 4 December 2026 and saves it as entry.png next to this
file. The graded program (main.py) only copies that PNG.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

W = H = 1024
MARGIN = 40

PAPER = (248, 244, 236)
INK = (25, 25, 25)
SOFT_INK = (62, 60, 56)
RED = (179, 32, 44)
RULE = (196, 188, 174)
LEAD_TINT = (240, 232, 220)
CARD_BG = (252, 250, 245)
NAVY = (22, 38, 66)
NAVY_TEXT = (236, 240, 247)
NAVY_SOFT = (182, 196, 220)

LIB = "/usr/share/fonts/truetype/liberation/"
SERIF_BOLD = LIB + "LiberationSerif-Bold.ttf"
SERIF = LIB + "LiberationSerif-Regular.ttf"
SANS = LIB + "LiberationSans-Regular.ttf"
SANS_BOLD = LIB + "LiberationSans-Bold.ttf"

DATE_LINE = "Friday, 4 December 2026"

# Muted colour per category, used for chips and card borders.
CATEGORY_COLOURS = {
    "UKRAINE WAR": (179, 32, 44),
    "DIPLOMACY": (46, 84, 140),
    "JUSTICE": (110, 72, 132),
    "ECONOMY": (36, 112, 84),
    "POLITICS": (168, 98, 30),
    "AFRICA": (140, 86, 50),
    "TECHNOLOGY": (34, 108, 128),
    "CLIMATE": (52, 92, 150),
}

STORIES = [
    {
        "cat": "UKRAINE WAR", "place": "KYIV",
        "head": "Russian Strike on Kyiv Mall Kills Four",
        "body": ("A Russian strike hits a crowded Kyiv shopping mall on Thursday, "
                 "killing four people, after days of deadly attacks. An earlier wave "
                 "on Wednesday killed at least 21 and damaged the German embassy and "
                 "the historic opera house."),
    },
    {
        "cat": "DIPLOMACY", "place": "WASHINGTON",
        "head": "Rubio: Russia “Not Serious” About Peace Deal",
        "body": ("US Secretary of State Marco Rubio tells NATO allies that Russia is "
                 "not serious about negotiating an end to the war, sources say. "
                 "Trump's envoys Kushner and Witkoff press on with talks in Washington."),
    },
    {
        "cat": "JUSTICE", "place": "THE HAGUE",
        "head": "Ressa Ends ICC Testimony; Trial Resumes Today",
        "body": ("Nobel laureate Maria Ressa finishes testifying in the "
                 "crimes-against-humanity trial of former Philippine president "
                 "Rodrigo Duterte, correcting herself on one name before stepping "
                 "down. The court resumes today with its second witness."),
    },
    {
        "cat": "ECONOMY", "place": "MUMBAI",
        "head": "RBI Rate Decision Due Today",
        "body": ("India's central bank announces its December rate decision today, "
                 "with markets expecting a hike from 5.5% as inflation tops 6%. Most "
                 "economists see a quarter-point rise to 5.75%."),
    },
    {
        "cat": "POLITICS", "place": "MANILA",
        "head": "Sara Duterte Due to Testify Today",
        "body": ("Vice President Sara Duterte is scheduled to take the stand today at "
                 "the Senate impeachment court, answering questions on the remaining "
                 "charge of alleged unexplained wealth."),
    },
    {
        "cat": "AFRICA", "place": "DUBAI",
        "head": "UAE Quits Sudan Quad; Khartoum Welcomes Exit",
        "body": ("The United Arab Emirates quits the four-nation Quad mediating "
                 "Sudan's war, saying its call for an immediate ceasefire won no full "
                 "consensus. Sudan welcomes the exit and urges an end to interference."),
    },
    {
        "cat": "TECHNOLOGY", "place": "NEW YORK",
        "head": "Anthropic Joins Nasdaq 100",
        "body": ("Nasdaq says AI company Anthropic will join the Nasdaq\u00a0100 index "
                 "later this month, placing it alongside the top tech heavyweights "
                 "after a volatile post-IPO ride."),
    },
    {
        "cat": "CLIMATE", "place": "GENEVA",
        "head": "Strongest El Niño on Record Set to Peak",
        "body": ("The UN says the strongest El Niño ever recorded is set to peak "
                 "in December and January, raising the risk of extreme weather "
                 "worldwide."),
    },
]

FOOTER = ("Compiled from Reuters, AP, AsiaToday and other wire reports "
          "· 4 December 2026")


_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(f, s):
    return f.getlength(s)


def wrap(f, text, width):
    """Greedy word wrap measured in pixels. Fails loudly on an unbreakable word."""
    lines, cur = [], ""
    for word in text.split(" "):  # split on plain spaces only; NBSP keeps pairs together
        trial = word if not cur else cur + " " + word
        if text_w(f, trial) <= width:
            cur = trial
        else:
            if not cur:
                raise ValueError(f"word too wide: {word!r}")
            lines.append(cur)
            cur = word
            if text_w(f, cur) > width:
                raise ValueError(f"word too wide: {word!r}")
    if cur:
        lines.append(cur)
    return lines


def line_h(f, lead=1.22):
    return round(f.size * lead)


def block_h(f, lines, lead=1.22):
    return len(lines) * line_h(f, lead)


def draw_lines(d, x, y, f, lines, fill, lead=1.22, centre_w=None):
    lh = line_h(f, lead)
    for ln in lines:
        if centre_w is not None:
            d.text((x + (centre_w - text_w(f, ln)) / 2, y), ln, font=f, fill=fill)
        else:
            d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def chip(d, x, y, label, colour, size):
    """Filled rounded label; returns (width, height)."""
    f = font(SANS_BOLD, size)
    pad_x, pad_y = 9, 5
    asc, desc = f.getmetrics()
    tw = text_w(f, label)
    h = size + 2 * pad_y
    d.rounded_rectangle((x, y, x + tw + 2 * pad_x, y + h), radius=4, fill=colour)
    # Vertically centre the cap height inside the chip.
    bbox = f.getbbox("HX")
    ty = y + (h - (bbox[3] - bbox[1])) / 2 - bbox[1]
    d.text((x + pad_x, ty), label, font=f, fill=(255, 255, 255))
    return tw + 2 * pad_x, h


def chip_h(size):
    return size + 10


# ---------------------------------------------------------------- sections

def masthead(d):
    inner = W - 2 * MARGIN
    y = 18
    d.line((MARGIN, y, W - MARGIN, y), fill=INK, width=3)
    d.line((MARGIN, y + 5, W - MARGIN, y + 5), fill=INK, width=1)
    y += 13
    title = font(SERIF_BOLD, 52)
    t = "THE WORLD IN ONE IMAGE"
    bb = title.getbbox(t)
    d.text((MARGIN + (inner - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), t,
           font=title, fill=INK)
    y += bb[3] - bb[1] + 10
    date_f = font(SERIF_BOLD, 29)
    bb = date_f.getbbox(DATE_LINE)
    dw = bb[2] - bb[0]
    dx = MARGIN + (inner - dw) / 2
    d.text((dx - bb[0], y - bb[1]), DATE_LINE, font=date_f, fill=RED)
    # small flanking rules around the date
    mid = y + (bb[3] - bb[1]) / 2
    d.line((MARGIN, mid, dx - 22, mid), fill=RULE, width=1)
    d.line((dx + dw + 22, mid, W - MARGIN, mid), fill=RULE, width=1)
    y += bb[3] - bb[1] + 8
    tag_f = font(SERIF, 17)
    tag = "The day's essential stories, on one page"
    bb = tag_f.getbbox(tag)
    d.text((MARGIN + (inner - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), tag,
           font=tag_f, fill=SOFT_INK)
    y += bb[3] - bb[1] + 8
    d.line((MARGIN, y, W - MARGIN, y), fill=INK, width=1)
    d.line((MARGIN, y + 4, W - MARGIN, y + 4), fill=INK, width=3)
    return y + 4


def pin_icon(d, cx, top, size, colour):
    """A simple map-marker: circle head tapering to a point, with a white dot."""
    r = size / 2
    cy = top + r
    d.polygon([(cx - r * 0.86, cy + r * 0.5), (cx + r * 0.86, cy + r * 0.5),
               (cx, top + size * 1.55)], fill=colour)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=colour)
    hr = r * 0.4
    d.ellipse((cx - hr, cy - hr, cx + hr, cy + hr), fill=PAPER)


def lead_layout(s, head_size, body_size):
    pad = 16
    tx = MARGIN + 6 + pad
    tw = W - MARGIN - pad - tx
    hf = font(SERIF_BOLD, head_size)
    bf = font(SANS, body_size)
    hl = wrap(hf, s["head"], tw - PIN_W)
    bl = wrap(bf, s["body"], tw)
    h = (pad + chip_h(16) + 8 + block_h(hf, hl, 1.08) + 6
         + block_h(bf, bl, 1.24) + pad - 2)
    return h, hl, bl


PIN_W = 36


def lead(d, y0, s, head_size, body_size):
    colour = CATEGORY_COLOURS[s["cat"]]
    height, hl, bl = lead_layout(s, head_size, body_size)
    x0, x1 = MARGIN, W - MARGIN
    d.rectangle((x0, y0, x1, y0 + height), fill=LEAD_TINT)
    d.rectangle((x0, y0, x0 + 5, y0 + height), fill=colour)
    pad = 16
    tx = x0 + 6 + pad
    y = y0 + pad
    cw, ch = chip(d, tx, y, f"{s['cat']}  \u00b7  {s['place']}", colour, 16)
    lab = font(SANS_BOLD, 15)
    d.text((tx + cw + 12, y + (ch - 15) / 2 - 1), "LEAD STORY", font=lab,
           fill=colour)
    y += ch + 8
    hf = font(SERIF_BOLD, head_size)
    # map-marker motif beside the headline
    pin_icon(d, tx + 13, y + 3, 24, colour)
    y = draw_lines(d, tx + PIN_W, y, hf, hl, INK, lead=1.08)
    y += 6
    y = draw_lines(d, tx, y, font(SANS, body_size), bl, SOFT_INK, lead=1.24)
    assert y <= y0 + height
    return height


CARD_PAD = 10
BORDER = 5


def card_layout(s, width, hs, bs, cs):
    tw = width - BORDER - 2 * CARD_PAD
    hf = font(SANS_BOLD, hs)
    bf = font(SANS, bs)
    hl = wrap(hf, s["head"], tw)
    bl = wrap(bf, s["body"], tw)
    h = (CARD_PAD + chip_h(cs) + 7 + block_h(hf, hl, 1.1) + 4
         + block_h(bf, bl, 1.2) + CARD_PAD - 2)
    return h, hl, bl


def card(d, x, y, width, height, s, hs, bs, cs):
    colour = CATEGORY_COLOURS[s["cat"]]
    d.rectangle((x, y, x + width, y + height), fill=CARD_BG, outline=RULE)
    d.rectangle((x, y, x + BORDER - 1, y + height), fill=colour)
    _, hl, bl = card_layout(s, width, hs, bs, cs)
    tx = x + BORDER + CARD_PAD
    ty = y + CARD_PAD
    _, ch = chip(d, tx, ty, f"{s['cat']}  \u00b7  {s['place']}", colour, cs)
    ty += ch + 7
    ty = draw_lines(d, tx, ty, font(SANS_BOLD, hs), hl, INK, lead=1.1)
    ty += 4
    ty = draw_lines(d, tx, ty, font(SANS, bs), bl, SOFT_INK, lead=1.2)
    assert ty <= y + height, (s["head"], ty, y + height)


WAVE_W = 44


def closing_layout(s, hs, bs, cs):
    pad = 12
    tx = MARGIN + pad + WAVE_W + 18
    tw = W - MARGIN - pad - tx
    label = f"{s['cat']}  \u00b7  {s['place']}"
    cw = text_w(font(SANS_BOLD, cs), label) + 18
    hf = font(SANS_BOLD, hs)
    bf = font(SANS, bs)
    hl = wrap(hf, s["head"], tw - cw - 12)
    if len(hl) != 1:
        raise ValueError("closing headline must fit on one line")
    bl = wrap(bf, s["body"], tw)
    top_row = max(chip_h(cs), line_h(hf, 1.1))
    h = pad + top_row + 6 + block_h(bf, bl, 1.22) + pad - 2
    return h, tx, top_row, bl


def closing_strip(d, y0, s, hs, bs, cs):
    import math
    height, tx, top_row, bl = closing_layout(s, hs, bs, cs)
    x0, x1 = MARGIN, W - MARGIN
    d.rectangle((x0, y0, x1, y0 + height), fill=NAVY)
    # three stacked waves: a simple ocean motif
    wx, wy = x0 + 14, y0 + height / 2
    for i, off in enumerate((-11, 0, 11)):
        pts = [(wx + k, wy + off + 4.5 * math.sin(k / WAVE_W * 2 * math.pi))
               for k in range(0, WAVE_W + 1, 2)]
        d.line(pts, fill=(232, 150, 90) if i == 1 else (120, 170, 220), width=3)
    y = y0 + 12
    cw, ch = chip(d, tx, y + (top_row - chip_h(cs)) / 2, f"{s['cat']}  \u00b7  {s['place']}",
                  (196, 86, 52), cs)
    hf = font(SANS_BOLD, hs)
    hb = hf.getbbox("Hg")
    d.text((tx + cw + 12, y + (top_row - (hb[3] - hb[1])) / 2 - hb[1]), s["head"],
           font=hf, fill=NAVY_TEXT)
    y += top_row + 6
    y = draw_lines(d, tx, y, font(SANS, bs), bl, NAVY_SOFT, lead=1.22)
    assert y <= y0 + height
    return height


CARD_SIZES = [(28, 21, 17), (27, 20, 17), (26, 20, 16), (26, 19, 16),
              (25, 19, 16), (24, 18, 16), (24, 18, 15), (23, 17, 15),
              (22, 17, 15), (21, 17, 15), (21, 17, 14), (22, 16, 14), (21, 16, 14), (20, 15, 14),
              (19, 15, 13)]


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    y = masthead(d) + 9
    y += lead(d, y, STORIES[0], 36, 18) + 9

    foot_f = font(SANS, 15)
    foot_y = H - 26
    close_sizes = (22, 17, 15)
    clh = closing_layout(STORIES[7], *close_sizes)[0]
    close_y = foot_y - 9 - clh

    grid_top, grid_bottom = y, close_y - 9
    gap = 8
    col_gap = 14
    col_w = (W - 2 * MARGIN - col_gap) // 2
    cards = STORIES[1:7]

    space = grid_bottom - grid_top - 2 * gap
    for hs, bs, cs in CARD_SIZES:
        rows = [max(card_layout(s, col_w, hs, bs, cs)[0] for s in cards[i:i + 2])
                for i in (0, 2, 4)]
        if sum(rows) <= space:
            break
    else:
        raise SystemExit("cards do not fit")
    print(f"cards: head {hs}px body {bs}px chip {cs}px rows {rows} "
          f"need {sum(rows)} of {space}")

    extra = (space - sum(rows)) // 3
    ry = grid_top
    for r in range(3):
        rh = rows[r] + extra
        for c in range(2):
            card(d, MARGIN + c * (col_w + col_gap), ry, col_w, rh,
                 cards[2 * r + c], hs, bs, cs)
        ry += rh + gap

    closing_strip(d, close_y, STORIES[7], *close_sizes)

    d.line((MARGIN, foot_y - 3, W - MARGIN, foot_y - 3), fill=RULE, width=1)
    fw = text_w(foot_f, FOOTER)
    d.text(((W - fw) / 2, foot_y + 3), FOOTER, font=foot_f, fill=SOFT_INK)

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    render()
