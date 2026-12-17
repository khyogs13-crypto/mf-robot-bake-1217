#!/usr/bin/env python3
"""PISALOAF: a tiny flour-dusted kitchen robot proudly presents a sourdough
loaf that leans like the Tower of Pisa. Fully procedural PIL illustration,
supersampled 3x and downscaled; deterministic bytes on every run."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersample factor
W = 1024 * S
OUT = os.environ.get("OUTPUT_PATH", "/output/entry.png")

INK = (74, 44, 32, 255)    # warm brown outline


def sc(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def bez(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))
    return out


def blob(cx, cy, rx, ry, wobble, seed, rot=0.0):
    """Organic closed blob outline (in 1024-space)."""
    rnd = random.Random(seed)
    harm = [(rnd.uniform(0.4, 1.0), rnd.uniform(0, 6.28)) for _ in range(3)]
    out = []
    for i in range(90):
        a = 2 * math.pi * i / 90
        r = 1 + sum(wobble * amp * math.sin((k + 2) * a + ph)
                    for k, (amp, ph) in enumerate(harm)) / 2.2
        x, y = math.cos(a) * rx * r, math.sin(a) * ry * r
        xr = x * math.cos(rot) - y * math.sin(rot)
        yr = x * math.sin(rot) + y * math.cos(rot)
        out.append((cx + xr, cy + yr))
    return out


def gradient(top, bottom):
    img = Image.new("RGB", (1, W))
    for y in range(W):
        t = y / W
        img.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t)
                                   for i in range(3)))
    return img.resize((W, W)).convert("RGBA")


def soft_shadow(base, box, alpha=90, blur=18):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
              fill=(90, 45, 20, alpha))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(blur))))


def rrect(d, box, rad, fill, outline=None, width=0):
    d.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                        radius=sc(rad), fill=fill, outline=outline,
                        width=int(sc(width)) if width else 1)


def ell(d, box, fill, outline=None, width=0):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], fill=fill,
              outline=outline, width=int(sc(width)) if width else 1)


def poly(d, seq, fill, outline=None, width=0):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=int(sc(width)),
               joint="curve")


def line(d, seq, fill, width, joint="curve"):
    d.line(pts(seq), fill=fill, width=int(sc(width)), joint=joint)
    for x, y in (seq[0], seq[-1]):          # round caps
        r = width / 2
        ell(d, (x - r, y - r, x + r, y + r), fill)


def handprint(d, cx, cy, size, rot, alpha=235):
    """Flour handprint: palm + four fingers + thumb, rotated."""
    col = (255, 252, 244, alpha)
    def place(x, y):
        xr = x * math.cos(rot) - y * math.sin(rot)
        yr = x * math.sin(rot) + y * math.cos(rot)
        return cx + xr * size, cy + yr * size
    px, py = place(0, 0.15)
    ell(d, (px - 0.34 * size, py - 0.4 * size, px + 0.34 * size,
            py + 0.42 * size), col)
    for fx, fy, fr in ((-0.32, -0.58, 0.16), (-0.11, -0.72, 0.17),
                       (0.11, -0.70, 0.17), (0.32, -0.54, 0.15),
                       (0.50, -0.02, 0.15)):
        x, y = place(fx, fy)
        ell(d, (x - fr * size, y - fr * 1.5 * size, x + fr * size,
                y + fr * 1.5 * size), col)


def flour_puff(d, cx, cy, r, seed, alpha=220):
    poly(d, blob(cx, cy, r, r * 0.72, 0.16, seed),
         (255, 252, 244, alpha))


def sparkle(d, cx, cy, r, col=(255, 196, 64, 255)):
    seq = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        seq.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(d, seq, col)


def steam(d, cx, cy, h, seed):
    rnd = random.Random(seed)
    seq = []
    for i in range(25):
        t = i / 24
        seq.append((cx + math.sin(t * 5.2 + seed) * 16 * (0.4 + t),
                    cy - t * h))
    line(d, seq, (255, 255, 255, 150), 9)
    line(d, seq, (255, 255, 255, 70), 17)


def draw():
    img = gradient((255, 214, 165), (255, 243, 219))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm kitchen backdrop: arched window glow -----------------------
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle([sc(215), sc(70), sc(825), sc(800)], radius=sc(300),
                         fill=(255, 236, 190, 255))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(sc(6))))
    d = ImageDraw.Draw(img, "RGBA")
    rrect(d, (245, 95, 795, 790), 275, (255, 240, 200, 255),
          (232, 178, 120, 255), 7)
    # window panes (soft)
    for x in (395, 520, 645):
        line(d, [(x, 150), (x, 770)], (240, 196, 140, 160), 9)
    line(d, [(262, 430), (778, 430)], (240, 196, 140, 160), 9)
    # sun disc + hills through the window
    ell(d, (285, 150, 385, 250), (255, 205, 105, 220))
    poly(d, blob(430, 800, 330, 120, 0.05, 7), (255, 222, 168, 200))
    poly(d, blob(660, 815, 300, 105, 0.05, 9), (250, 208, 150, 200))

    # bunting / string lights across the top
    for i in range(9):
        x = 70 + i * 110
        y = 58 + 34 * math.sin(i / 8 * math.pi)
        line(d, [(x - 55, y - 26), (x, y), (x + 55, y - 26)],
             (160, 105, 70, 200), 4)
        ell(d, (x - 13, y - 4, x + 13, y + 30),
            [(255, 170, 90, 255), (255, 120, 110, 255),
             (140, 210, 190, 255)][i % 3], INK, 3)

    # side shelves with jars (kept quiet, low contrast)
    for sx, flip in ((28, 1),):
        rrect(d, (min(sx, sx + flip * 150), 330, max(sx, sx + flip * 150), 348),
              8, (196, 138, 92, 255), INK, 4)
        for j, (jw, jh, jc) in enumerate([(38, 62, (240, 190, 130, 255)),
                                          (32, 48, (200, 225, 205, 255)),
                                          (42, 72, (245, 205, 180, 255))]):
            jx = sx + flip * (18 + j * 46)
            rrect(d, (min(jx, jx + flip * jw), 330 - jh,
                      max(jx, jx + flip * jw), 330), 9, jc, INK, 4)
            rrect(d, (min(jx, jx + flip * jw) + 4, 330 - jh - 12,
                      max(jx, jx + flip * jw) - 4, 330 - jh + 2), 5,
                  (170, 110, 70, 255), INK, 3)

    # ---- counter ----------------------------------------------------------
    poly(d, [(0, 838), (1024, 838), (1024, 1024), (0, 1024)],
         (176, 112, 70, 255))
    poly(d, [(0, 812), (1024, 812), (1024, 856), (0, 856)],
         (214, 152, 96, 255), INK, 5)
    for i, y in enumerate((892, 940, 988)):
        line(d, [(0, y), (1024, y)], (150, 92, 55, 160), 5)
    for x in (150, 470, 800):
        line(d, [(x, 862), (x - 30, 1024)], (150, 92, 55, 120), 5)
    soft_shadow(img, (210, 828, 760, 892), 110, 14)
    d = ImageDraw.Draw(img, "RGBA")

    # flour sack (left) + rolling pin
    poly(d, blob(128, 762, 74, 66, 0.07, 21), (246, 232, 205, 255), INK, 6)
    rrect(d, (72, 692, 186, 730), 16, (232, 210, 175, 255), INK, 5)
    flour_puff(d, 128, 700, 44, 22)
    for k in range(5):  # wheat stalk mark
        yy = 748 + k * 13
        line(d, [(128, yy + 16), (128, yy)], (196, 150, 84, 255), 5)
        ell(d, (108, yy - 6, 126, yy + 10), (222, 178, 102, 255))
        ell(d, (130, yy - 6, 148, yy + 10), (222, 178, 102, 255))
    line(d, [(196, 822), (330, 800)], (232, 190, 140, 255), 30)
    line(d, [(196, 822), (330, 800)], INK, 34) if False else None
    ell(d, (182, 806, 214, 838), (200, 150, 100, 255), INK, 4)
    ell(d, (316, 784, 348, 816), (200, 150, 100, 255), INK, 4)

    # ============================ THE ROBOT ================================
    # legs / feet: one planted, one kicked up with pride
    line(d, [(415, 800), (405, 858)], (120, 165, 160, 255), 34)
    ell(d, (352, 848, 452, 888), (240, 120, 95, 255), INK, 6)
    line(d, [(540, 800), (612, 838)], (120, 165, 160, 255), 34)
    ell(d, (592, 812, 700, 856), (240, 120, 95, 255), INK, 6)
    flour_puff(d, 392, 862, 20, 31, 190)
    flour_puff(d, 622, 836, 18, 32, 190)

    # body: rounded mint kettle-belly
    body = (bez((330, 600), (322, 730), (350, 812), (420, 828)) +
            bez((420, 828), (500, 842), (560, 838), (600, 800)) +
            bez((600, 800), (632, 740), (628, 650), (606, 592)) +
            bez((606, 592), (520, 556), (410, 558), (330, 600)))
    poly(d, body, (168, 216, 205, 255), INK, 7)
    # belly shading + highlight
    poly(d, blob(585, 720, 52, 108, 0.04, 41), (140, 192, 184, 160))
    poly(d, blob(372, 660, 30, 78, 0.04, 42), (205, 240, 230, 170))

    # apron with pocket, flour handprints
    apron = (bez((392, 620), (384, 720), (398, 796), (452, 806)) +
             bez((452, 806), (520, 812), (556, 800), (564, 760)) +
             bez((564, 760), (570, 700), (562, 648), (548, 618)) +
             bez((548, 618), (500, 600), (436, 602), (392, 620)))
    poly(d, apron, (255, 250, 238, 255), INK, 6)
    line(d, [(398, 628), (352, 586)], (255, 250, 238, 255), 20)
    line(d, [(542, 626), (592, 588)], (255, 250, 238, 255), 20)
    rrect(d, (438, 726, 522, 792), 14, (250, 240, 220, 255), INK, 5)
    handprint(d, 360, 706, 46, -0.35)
    handprint(d, 592, 736, 42, 0.5, 225)
    flour_puff(d, 486, 640, 34, 43, 190)
    # heart badge on apron
    heart = (bez((480, 664), (462, 640), (430, 648), (436, 672)) +
             bez((436, 672), (442, 696), (468, 706), (480, 720)) +
             bez((480, 720), (492, 706), (518, 696), (524, 672)) +
             bez((524, 672), (530, 648), (498, 640), (480, 664)))
    poly(d, heart, (244, 114, 102, 255), INK, 4)

    # arms raised, holding the tray up to the right
    line(d, [(600, 640), (680, 612), (738, 596)], (120, 165, 160, 255), 36)
    line(d, [(352, 652), (300, 700), (286, 762)], (120, 165, 160, 255), 36)
    # waving left mitten
    ell(d, (248, 742, 326, 822), (255, 214, 170, 255), INK, 6)
    ell(d, (312, 764, 352, 806), (255, 214, 170, 255), INK, 5)  # thumb
    flour_puff(d, 288, 786, 26, 51, 210)

    # neck + head dome
    rrect(d, (440, 540, 522, 600), 14, (120, 165, 160, 255), INK, 5)
    head = (bez((318, 470), (318, 350), (392, 278), (482, 278)) +
            bez((482, 278), (574, 278), (646, 352), (646, 470)) +
            bez((646, 470), (646, 540), (580, 572), (482, 572)) +
            bez((482, 572), (384, 572), (318, 540), (318, 470)))
    poly(d, head, (240, 248, 244, 255), INK, 7)
    poly(d, blob(612, 430, 40, 110, 0.04, 61), (205, 228, 222, 170))
    poly(d, blob(362, 392, 26, 66, 0.04, 62), (255, 255, 255, 200))
    # ear knobs
    ell(d, (288, 428, 336, 494), (244, 160, 92, 255), INK, 6)
    ell(d, (628, 428, 676, 494), (244, 160, 92, 255), INK, 6)
    ell(d, (302, 448, 322, 476), (255, 205, 140, 255))
    ell(d, (642, 448, 662, 476), (255, 205, 140, 255))

    # face screen
    face = (bez((356, 452), (356, 362), (412, 322), (482, 322)) +
            bez((482, 322), (554, 322), (608, 364), (608, 452)) +
            bez((608, 452), (608, 516), (552, 540), (482, 540)) +
            bez((482, 540), (412, 540), (356, 516), (356, 452)))
    poly(d, face, (38, 74, 82, 255), INK, 6)

    # huge earnest eyes, gazing up-right at the loaf
    for cx in (430, 536):
        ell(d, (cx - 42, 384, cx + 42, 478), (255, 255, 255, 255), INK, 5)
        ell(d, (cx - 2, 390, cx + 42, 444), (52, 40, 36, 255))
        ell(d, (cx + 16, 398, cx + 34, 418), (255, 255, 255, 255))
        ell(d, (cx - 2, 432, cx + 12, 446), (255, 255, 255, 220))
    # raised proud brows
    line(d, bez((392, 372), (416, 352), (448, 350), (468, 364)),
         (255, 214, 150, 255), 11)
    line(d, bez((498, 364), (520, 348), (552, 348), (574, 364)),
         (255, 214, 150, 255), 11)
    # open delighted smile with tongue
    mouth = (bez((438, 492), (458, 524), (506, 524), (528, 492)) +
             bez((528, 492), (506, 506), (460, 506), (438, 492)))
    poly(d, mouth, (120, 52, 48, 255), INK, 5)
    poly(d, blob(483, 512, 26, 11, 0.05, 64), (248, 140, 140, 255))
    # rosy cheeks (on the screen edge)
    ell(d, (362, 470, 414, 504), (255, 150, 140, 190))
    ell(d, (552, 470, 604, 504), (255, 150, 140, 190))

    # chef hat, tilted, flour-dusted
    hat = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    for (hx, hy, hr) in ((408, 268, 66), (482, 228, 82), (556, 268, 66),
                         (446, 252, 70), (520, 252, 70)):
        ell(hd, (hx - hr, hy - hr * 0.82, hx + hr, hy + hr * 0.82),
            (255, 253, 248, 255), INK, 6)
    rrect(hd, (392, 268, 574, 330), 22, (255, 250, 240, 255), INK, 6)
    line(hd, [(420, 282), (420, 318)], (226, 214, 196, 255), 8)
    line(hd, [(482, 282), (482, 318)], (226, 214, 196, 255), 8)
    line(hd, [(544, 282), (544, 318)], (226, 214, 196, 255), 8)
    hat = hat.rotate(7, resample=Image.BICUBIC, center=(sc(482), sc(300)))
    img.alpha_composite(hat)
    d = ImageDraw.Draw(img, "RGBA")
    flour_puff(d, 430, 232, 34, 71, 215)
    flour_puff(d, 548, 214, 26, 72, 200)
    flour_puff(d, 352, 512, 30, 73, 205)   # flour on cheek-side of head
    flour_puff(d, 606, 540, 24, 74, 195)
    handprint(d, 612, 452, 34, 0.7, 215)   # floury print on the head shell

    # ===================== THE LOPSIDED LOAF ===============================
    # tray held high
    soft_shadow(img, (640, 640, 960, 700), 70, 12)
    d = ImageDraw.Draw(img, "RGBA")
    tray = (bez((620, 612), (720, 650), (884, 650), (976, 606)) +
            bez((976, 606), (950, 662), (652, 668), (620, 612)))
    poly(d, tray, (196, 210, 216, 255), INK, 6)
    poly(d, blob(800, 626, 150, 15, 0.03, 81), (232, 242, 246, 200))
    # right mitten gripping tray edge
    ell(d, (692, 600, 764, 668), (255, 214, 170, 255), INK, 6)
    flour_puff(d, 728, 634, 22, 82, 215)

    # loaf drawn on its own layer, clipped to its silhouette, then rotated
    # 17 degrees clockwise around its base: the Pisa lean is the joke
    loaf_layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ld = ImageDraw.Draw(loaf_layer, "RGBA")
    loaf = (bez((690, 622), (676, 520), (706, 438), (782, 396)) +
            bez((782, 396), (852, 360), (924, 372), (950, 436)) +
            bez((950, 436), (972, 510), (930, 596), (858, 624)) +
            bez((858, 624), (788, 640), (706, 638), (690, 622)))
    poly(ld, loaf, (222, 152, 74, 255))
    poly(ld, blob(922, 500, 44, 98, 0.05, 91), (196, 118, 52, 175))
    poly(ld, blob(728, 500, 34, 90, 0.06, 92), (246, 196, 128, 175))
    poly(ld, blob(852, 404, 84, 38, 0.05, 93), (248, 205, 140, 195))
    for (x0, y0, x1, y1) in ((744, 466, 852, 424), (748, 534, 868, 490),
                             (774, 594, 880, 552)):
        line(ld, bez((x0, y0), ((x0 + x1) / 2, y0 - 30),
                     ((x0 + x1) / 2, y1 - 10), (x1, y1)),
             (252, 232, 196, 255), 16)
        line(ld, bez((x0, y0), ((x0 + x1) / 2, y0 - 30),
                     ((x0 + x1) / 2, y1 - 10), (x1, y1)),
             (206, 140, 74, 255), 5)
    flour_puff(ld, 792, 442, 28, 96, 100)
    flour_puff(ld, 884, 560, 24, 97, 90)
    flour_puff(ld, 726, 580, 20, 98, 95)
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(pts(loaf), fill=255)
    clipped = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    clipped.paste(loaf_layer, (0, 0), mask)
    ld = ImageDraw.Draw(clipped, "RGBA")
    ld.line(pts(loaf + [loaf[0]]), fill=INK, width=int(sc(8)), joint="curve")
    clipped = clipped.rotate(-17, resample=Image.BICUBIC,
                             center=(sc(795), sc(628)))
    img.alpha_composite(clipped)
    d = ImageDraw.Draw(img, "RGBA")
    # mitten in front, gripping the tray rim under the leaning loaf
    ell(d, (700, 612, 772, 678), (255, 214, 170, 255), INK, 6)
    flour_puff(d, 736, 646, 20, 82, 210)

    # comic lean marks: dashed arc + motion ticks by the bulge
    for i in range(7):
        a0 = -1.25 + i * 0.21
        p = [(800 + 205 * math.cos(a0 + j * 0.05),
              520 + 205 * math.sin(a0 + j * 0.05)) for j in range(3)]
        line(d, p, (196, 120, 70, 200), 7)
    for (x0, y0, x1, y1) in ((962, 336, 988, 314), (934, 300, 950, 268),
                             (884, 282, 886, 246)):
        line(d, [(x0, y0), (x1, y1)], (240, 150, 70, 255), 11)

    # steam curls + sparkles of pride
    steam(d, 756, 356, 92, 3)
    steam(d, 856, 338, 78, 8)
    for (sx, sy, sr) in ((660, 300, 26), (958, 470, 22), (640, 540, 18),
                         (300, 330, 20), (700, 190, 16)):
        sparkle(d, sx, sy, sr)

    # flour footprints + puffs on the counter
    for (fx, fy, fr) in ((300, 872, 0.4), (356, 892, -0.3), (700, 884, 0.5),
                         (772, 866, -0.4)):
        handprint(d, fx, fy, 30, fr, 170)
    flour_puff(d, 880, 838, 52, 101, 190)
    flour_puff(d, 238, 846, 40, 102, 180)

    # gentle vignette
    vig = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-sc(260), -sc(200), sc(1284), sc(1180)],
               fill=(255, 255, 255, 0))
    vig = vig.filter(ImageFilter.GaussianBlur(sc(60)))
    dark = Image.new("RGBA", (W, W), (120, 60, 25, 46))
    img.alpha_composite(Image.composite(
        Image.new("RGBA", (W, W), (0, 0, 0, 0)), dark,
        vig.split()[3].point(lambda a: 255 - a)))

    final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    return final


def main():
    img = draw()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
