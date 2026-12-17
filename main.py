#!/usr/bin/env python3
"""Deny Everything: a cat caught on the keyboard, drawn with PIL.

One frame, thumbnail-first: a glowing monitor full of gibberish (already
SENT), a huge orange cat sitting on the keyboard, one paw still planted
on the keys, the other raised in a 'wasn't me' wave, halo tilted, eyes
wide and innocent, tail pressing ENTER.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3  # supersampling factor; drawn at 3072, downscaled to 1024
W = 1024


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ]
    for path in names:
        if os.path.exists(path):
            return ImageFont.truetype(path, size * S)
    try:
        return ImageFont.load_default(size=size * S)
    except TypeError:
        return ImageFont.load_default()


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


INK = (43, 30, 32)
ORANGE = (245, 158, 66)
ORANGE_D = (217, 119, 6)
CREAM = (255, 241, 214)
PINK = (244, 114, 182)


def thick_line(d, pts, fill, width):
    d.line([P(x, y) for x, y in pts], fill=fill, width=width * S, joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def curve_pts(p0, p1, p2, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def draw_room(d, img):
    # vertical gradient wall
    top, bot = (29, 53, 87), (13, 27, 46)
    grad = Image.new("RGB", (1, W * S))
    for y in range(W * S):
        t = y / (W * S)
        grad.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t)
                                     for i in range(3)))
    img.paste(grad.resize((W * S, W * S)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # desk surface
    d.polygon([P(0, 830), P(1024, 830), P(1024, 1024), P(0, 1024)],
              fill=(74, 47, 63))
    d.line([P(0, 830), P(1024, 830)], fill=(110, 72, 92), width=6 * S)
    # soft pool of screen light on the desk
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(120, 700, 904, 1030), fill=(255, 224, 150, 70))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(60 * S // 3))).convert("RGB"), (0, 0))
    return ImageDraw.Draw(img, "RGBA")


def draw_monitor(d, img):
    # halo glow behind the monitor
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle(box(70, 35, 954, 485), radius=36 * S,
                         fill=(255, 214, 120, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(35 * S))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # bezel + screen
    d.rounded_rectangle(box(88, 52, 936, 472), radius=30 * S,
                        fill=(24, 26, 38), outline=(8, 10, 18), width=5 * S)
    d.rounded_rectangle(box(118, 82, 906, 442), radius=18 * S,
                        fill=(255, 247, 214))
    # title bar
    d.rounded_rectangle(box(118, 82, 906, 140), radius=18 * S, fill=(37, 99, 235))
    d.rectangle(box(118, 112, 906, 140), fill=(37, 99, 235))
    for i, c in enumerate([(248, 113, 113), (251, 191, 36), (74, 222, 128)]):
        cx = 152 + i * 40
        d.ellipse(box(cx - 13, 98, cx + 13, 124), fill=c)
    d.text(P(292, 92), "New message to:  BOSS", font=font(34),
           fill=(255, 255, 255))
    # the gibberish, huge so it reads at thumbnail size
    lines = ["asdfghjkl;;;;", "qwertyuiop[]]]", "zxcvbnm,,,,,,"]
    for i, line in enumerate(lines):
        d.text(P(150, 152 + i * 72), line, font=font(58),
               fill=(30, 41, 59) if i < 2 else (190, 24, 93))
    return d


def draw_sent_stamp(img):
    stamp = Image.new("RGBA", (350 * S, 132 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([8 * S, 8 * S, 342 * S, 124 * S], radius=20 * S,
                         outline=(220, 38, 38, 235), width=10 * S)
    sd.text((175 * S, 67 * S), "SENT!", font=font(74), anchor="mm",
            fill=(220, 38, 38, 235))
    stamp = stamp.rotate(12, expand=True, resample=Image.BICUBIC)
    img.paste(stamp, (int(548 * S), int(150 * S)), stamp)


def key_quad(row_t, col_t0, col_t1, rows=4):
    """Perspective keyboard: interpolate between back and front edges."""
    def pt(ct, rt):
        back = (150 + ct * 724, 782)
        front = (52 + ct * 920, 1024)
        return (back[0] + (front[0] - back[0]) * rt,
                back[1] + (front[1] - back[1]) * rt)
    r0, r1 = row_t, row_t + 1 / rows
    gap = 0.012
    return [pt(col_t0 + gap, r0 + 0.02), pt(col_t1 - gap, r0 + 0.02),
            pt(col_t1 - gap, r1 - 0.02), pt(col_t0 + gap, r1 - 0.02)]


def draw_keyboard(d):
    # base slab
    d.polygon([P(140, 772), P(884, 772), P(982, 1024), P(42, 1024)],
              fill=(43, 45, 66), outline=(16, 17, 30), width=5 * S)
    labels = ["1234567890", "QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    accents = {(1, 0): (244, 114, 182), (2, 0): (45, 212, 191),
               (2, 9): (251, 191, 36), (3, 6): (248, 113, 113)}
    for r in range(4):
        for c in range(10):
            quad = key_quad(r / 4, c / 10, (c + 1) / 10)
            fill = accents.get((r, c), (232, 234, 246))
            d.polygon([P(x, y) for x, y in quad], fill=fill,
                      outline=(90, 95, 130), width=3 * S)
            cx = sum(q[0] for q in quad) / 4
            cy = sum(q[1] for q in quad) / 4
            d.text(P(cx, cy), labels[r][c], font=font(30 - r * 2),
                   anchor="mm", fill=(51, 55, 85))
    # big red ENTER key, front right, where the tail lands
    quad = key_quad(3 / 4, 0.80, 1.0)
    d.polygon([P(x, y) for x, y in quad], fill=(220, 38, 38),
              outline=(120, 10, 10), width=4 * S)
    cx = sum(q[0] for q in quad) / 4
    cy = sum(q[1] for q in quad) / 4
    d.text(P(cx, cy), "ENTER", font=font(34), anchor="mm",
           fill=(255, 255, 255))


def draw_cat_body(d):
    # tail curling round the right side onto ENTER (drawn first)
    tail = curve_pts((700, 900), (950, 920), (905, 955))
    thick_line(d, tail, ORANGE, 46)
    for t in (0.55, 0.75, 0.92):
        i = int(t * (len(tail) - 1))
        x, y = tail[i]
        d.line([P(x - 8, y - 22), P(x + 8, y + 22)], fill=ORANGE_D,
               width=10 * S)
    # haunches + body, sitting squarely on the keys
    d.ellipse(box(268, 640, 756, 1010), fill=ORANGE, outline=INK, width=6 * S)
    d.ellipse(box(392, 720, 632, 1006), fill=CREAM)
    # one side foot poking out over the keyboard (right side is the paw)
    for cx in (300,):
        d.ellipse(box(cx - 78, 920, cx + 78, 1006), fill=ORANGE,
                  outline=INK, width=6 * S)
        for dx in (-38, 0, 38):
            d.line([P(cx + dx, 952), P(cx + dx, 992)], fill=INK, width=5 * S)
    # chest stripes
    for i, y in enumerate((700, 742)):
        thick_line(d, curve_pts((452, y), (512, y + 26), (572, y)), ORANGE_D, 13)


def draw_raised_paw(d):
    # left arm up beside the head: the universal 'wasn't me' wave
    thick_line(d, curve_pts((352, 740), (238, 690), (212, 560)), ORANGE, 74)
    thick_line(d, curve_pts((352, 740), (238, 690), (212, 560)), INK, 0) \
        if False else None
    # paw facing the viewer, toe beans out
    d.ellipse(box(142, 452, 282, 602), fill=ORANGE, outline=INK, width=6 * S)
    d.ellipse(box(176, 522, 248, 578), fill=PINK)
    for cx, cy in ((168, 492), (212, 476), (256, 492)):
        d.ellipse(box(cx - 17, cy - 22, cx + 17, cy + 22), fill=PINK,
                  outline=INK, width=4 * S)
    # no-no motion arcs
    for r in (104, 138):
        d.arc(box(212 - r, 527 - r, 212 + r, 527 + r), start=200, end=320,
              fill=(255, 255, 255), width=9 * S)


def draw_planted_paw(d):
    # right arm reaching down, paw still planted on the keys
    thick_line(d, curve_pts((668, 740), (760, 800), (742, 892)), ORANGE, 78)
    # depressed keys glow under the paw
    for cx, cy in ((668, 930), (742, 946), (812, 930)):
        d.ellipse(box(cx - 58, cy - 30, cx + 58, cy + 30),
                  fill=(253, 224, 71), outline=(217, 119, 6), width=5 * S)
    d.ellipse(box(648, 862, 836, 972), fill=ORANGE, outline=INK, width=6 * S)
    for dx in (-52, 0, 52):
        d.line([P(742 + dx, 884), P(742 + dx, 936)], fill=INK, width=6 * S)
    # keycaps popping off from the crime scene
    for (x, y, ch, ang) in ((600, 900, "A", -18), (876, 824, "S", 14),
                            (812, 738, "D", 24)):
        cap = Image.new("RGBA", (84 * S, 84 * S), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle([4 * S, 4 * S, 80 * S, 80 * S], radius=14 * S,
                             fill=(255, 255, 255), outline=INK, width=5 * S)
        cd.text((42 * S, 44 * S), ch, font=font(46), anchor="mm", fill=INK)
        cap = cap.rotate(ang, expand=True, resample=Image.BICUBIC)
        yield cap, x, y


def draw_head(d, img):
    # ears
    for pts, inner in (
            ([(348, 470), (330, 286), (486, 386)], [(366, 430), (360, 336), (446, 392)]),
            ([(676, 470), (694, 286), (538, 386)], [(658, 430), (664, 336), (578, 392)])):
        d.polygon([P(x, y) for x, y in pts], fill=ORANGE, outline=INK,
                  width=6 * S)
        d.polygon([P(x, y) for x, y in inner], fill=PINK)
    # tilted halo of innocence
    halo = Image.new("RGBA", (380 * S, 130 * S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([16 * S, 30 * S, 364 * S, 100 * S],
               outline=(251, 191, 36, 255), width=17 * S)
    halo = halo.rotate(-11, expand=True, resample=Image.BICUBIC)
    img.paste(halo, (int(322 * S), int(196 * S)), halo)
    d = ImageDraw.Draw(img, "RGBA")
    # head
    d.ellipse(box(300, 352, 724, 742), fill=ORANGE, outline=INK, width=7 * S)
    # forehead stripes
    for x in (452, 512, 572):
        thick_line(d, [(x, 372), (x, 424)], ORANGE_D, 15)
    # cheek stripes
    for sx, ex in ((318, 386), (706, 638)):
        thick_line(d, [(sx, 560), (ex, 578)], ORANGE_D, 12)
        thick_line(d, [(sx, 612), (ex, 612)], ORANGE_D, 12)
    # muzzle
    d.ellipse(box(404, 596, 620, 728), fill=CREAM)
    # raised innocent brows
    for cx in (428, 596):
        d.arc(box(cx - 66, 452, cx + 66, 540), start=195, end=345,
              fill=INK, width=11 * S)
    # huge wide eyes, pupils slid up-left: 'who, me?'
    for cx in (428, 596):
        d.ellipse(box(cx - 62, 492, cx + 62, 624), fill=(255, 255, 255),
                  outline=INK, width=6 * S)
        d.ellipse(box(cx - 58, 492, cx + 6, 576), fill=(30, 41, 59))
        d.ellipse(box(cx - 44, 502, cx - 18, 528), fill=(255, 255, 255))
        d.ellipse(box(cx - 16, 544, cx - 2, 558), fill=(255, 255, 255))
    # nose + tiny whistling 'o' mouth, off to one side
    d.polygon([P(488, 626), P(536, 626), P(512, 654)], fill=(219, 39, 119),
              outline=INK, width=4 * S)
    d.ellipse(box(530, 664, 566, 700), fill=(120, 53, 15), outline=INK,
              width=5 * S)
    d.arc(box(452, 636, 530, 700), start=20, end=130, fill=INK, width=6 * S)
    # blush
    for cx in (372, 652):
        d.ellipse(box(cx - 42, 616, cx + 42, 656), fill=(244, 114, 182, 120))
    # whiskers
    for (x0, y0, x1, y1) in ((400, 640, 272, 612), (400, 668, 278, 676),
                             (624, 640, 752, 612), (624, 668, 746, 676)):
        d.line([P(x0, y0), P(x1, y1)], fill=(255, 255, 255), width=6 * S)
    # one guilty sweat drop
    drop = [(724, 420), (756, 486), (692, 486)]
    d.polygon([P(x, y) for x, y in drop], fill=(56, 189, 248), outline=INK,
              width=4 * S)
    d.ellipse(box(694, 462, 754, 516), fill=(56, 189, 248), outline=INK,
              width=4 * S)
    return d


def main():
    img = Image.new("RGB", (W * S, W * S), (13, 27, 46))
    d = draw_room(ImageDraw.Draw(img, "RGBA"), img)
    d = draw_monitor(d, img)
    draw_sent_stamp(img)
    d = ImageDraw.Draw(img, "RGBA")
    draw_keyboard(d)
    draw_cat_body(d)
    draw_raised_paw(d)
    caps = list(draw_planted_paw(d))
    d = draw_head(d, img)
    for cap, x, y in caps:
        img.paste(cap, (int((x - 42) * S), int((y - 42) * S)), cap)
    out = img.resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png", out.size,
          os.path.getsize("/output/entry.png"), "bytes")


if __name__ == "__main__":
    main()
