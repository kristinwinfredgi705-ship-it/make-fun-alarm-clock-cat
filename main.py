#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Draws one caption-free funny picture with Pillow only: a frantic red
twin-bell alarm clock leaning in with a megaphone, bells clanging and
sweat flying, while a huge orange cat sleeps blissfully on its back,
one big paw clamped over its ear, tongue out, dreaming of a fish.
A tipped-over water bucket and a dropped feather on the floor say the
clock has already tried everything else.  No text, letters or numerals
anywhere in the image.

Everything is drawn from shapes in this file at twice the final size
and downscaled, so the output is a smooth, deterministic 1024x1024 PNG.
"""

import math
import os

from PIL import Image, ImageDraw

S = 2                      # supersampling factor
W = H = 1024               # final size required by the gate
INK = (43, 35, 64)         # soft near-black outline used everywhere


def sc(v):
    return v * S


def box(cx, cy, rx, ry):
    return [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)]


def ellipse(d, cx, cy, rx, ry, fill, outline=INK, width=7):
    d.ellipse(box(cx, cy, rx, ry), fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def circle(d, cx, cy, r, fill, outline=INK, width=7):
    ellipse(d, cx, cy, r, r, fill, outline, width)


def thick_line(d, pts, fill, width=10):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=sc(width), joint="curve")
    for x, y in (pts[0], pts[-1]):          # round caps
        r = width / 2
        d.ellipse(box(x, y, r, r), fill=fill)


def poly(d, pts, fill, outline=INK, width=7):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")


def arc(d, cx, cy, rx, ry, start, end, fill, width=8):
    d.arc(box(cx, cy, rx, ry), start, end, fill=fill, width=sc(width))


def rotated_ellipse(img, cx, cy, rx, ry, angle, fill, outline=INK, width=7):
    """An ellipse tilted by `angle` degrees, pasted centred at (cx, cy)."""
    pad = sc(width + 4)
    layer = Image.new("RGBA", (sc(rx * 2) + pad * 2, sc(ry * 2) + pad * 2),
                      (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([pad, pad, pad + sc(rx * 2), pad + sc(ry * 2)], fill=fill,
               outline=outline, width=sc(width) if outline else 1)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (int(sc(cx) - layer.width / 2),
                                int(sc(cy) - layer.height / 2)))


def droplet(d, cx, cy, size, tilt, fill=(140, 205, 245)):
    """A sweat / water drop leaning `tilt` degrees from vertical."""
    a = math.radians(tilt)
    tip = (cx + size * 1.7 * math.sin(a), cy - size * 1.7 * math.cos(a))
    left = (cx - size * math.cos(a), cy - size * math.sin(a))
    right = (cx + size * math.cos(a), cy + size * math.sin(a))
    poly(d, [tip, left, right], fill, outline=None)
    circle(d, cx, cy, size * 0.92, fill, outline=None)


def background(img, d):
    # Night-blue wall fading lighter toward the floor.
    top, bottom = (35, 40, 92), (74, 72, 138)
    for y in range(H * S):
        t = y / (H * S)
        d.line([(0, y), (W * S, y)],
               fill=tuple(int(top[i] + (bottom[i] - top[i]) * t)
                          for i in range(3)))
    # Floor boards.
    d.rectangle([0, sc(858), sc(W), sc(H)], fill=(96, 70, 96))
    d.line([(0, sc(858)), (sc(W), sc(858))], fill=INK, width=sc(6))
    for x in range(90, W, 170):
        d.line([(sc(x), sc(880)), (sc(x - 46), sc(H))],
               fill=(78, 56, 80), width=sc(5))

    # Round window, top right: the sun is already up.  The cat is not.
    # A warm halo of morning light spills around the window.
    wx, wy, wr = 806, 196, 128
    circle(d, wx, wy, wr + 58, (66, 62, 118), outline=None)
    circle(d, wx, wy, wr + 34, (84, 76, 132), outline=None)
    circle(d, wx, wy, wr + 16, (58, 48, 96))
    circle(d, wx, wy, wr, (255, 205, 130))
    circle(d, wx + 34, wy + 30, 58, (255, 176, 92), outline=None)  # sun
    for ang in range(0, 360, 45):                                    # rays
        a = math.radians(ang)
        thick_line(d, [(wx + 34 + 70 * math.cos(a), wy + 30 + 70 * math.sin(a)),
                       (wx + 34 + 92 * math.cos(a), wy + 30 + 92 * math.sin(a))],
                   (255, 176, 92), width=9)
    ellipse(d, wx - 62, wy - 44, 52, 22, (255, 232, 190), outline=None)
    ellipse(d, wx - 30, wy - 58, 40, 20, (255, 232, 190), outline=None)
    d.line([(sc(wx - wr), sc(wy)), (sc(wx + wr), sc(wy))],
           fill=(58, 48, 96), width=sc(10))
    d.line([(sc(wx), sc(wy - wr)), (sc(wx), sc(wy + wr))],
           fill=(58, 48, 96), width=sc(10))
    circle(d, wx, wy, wr, None, width=12)

    # A few sleepy stars on the left wall.
    for sx, sy, sr in [(96, 120, 13), (196, 76, 9), (330, 140, 11),
                        (70, 262, 8), (430, 84, 9)]:
        pts = []
        for i in range(8):
            a = math.radians(i * 45 - 90)
            r = sr if i % 2 == 0 else sr * 0.38
            pts.append((sx + r * math.cos(a), sy + r * math.sin(a)))
        poly(d, pts, (255, 226, 150), outline=None)


def bed_and_cat(img, d):
    # Rug, then a low teal bed the cat has completely taken over.
    ellipse(d, 648, 884, 372, 62, (122, 84, 140))
    ellipse(d, 648, 884, 300, 44, (140, 102, 156), outline=None)
    d.rounded_rectangle([sc(356), sc(742), sc(986), sc(884)], radius=sc(46),
                        fill=(52, 150, 150), outline=INK, width=sc(7))
    d.rounded_rectangle([sc(356), sc(742), sc(986), sc(806)], radius=sc(32),
                        fill=(72, 172, 168), outline=None)
    for x in (430, 560, 690, 820, 930):            # blanket stitching dots
        circle(d, x, 848, 7, (38, 118, 120), outline=None)
    # Pillow under the cat's head, squashed flat.
    rotated_ellipse(img, 548, 724, 128, 52, 6, (245, 238, 220))

    orange, deep, cream = (244, 145, 52), (214, 104, 30), (255, 226, 182)

    # Tail curling up at the far end, tip twitching in a dream.
    thick_line(d, [(930, 700), (986, 596), (968, 482), (906, 438)],
               orange, width=46)
    thick_line(d, [(930, 700), (986, 596), (968, 482), (906, 438)],
               orange, width=34)
    for tx, ty in [(982, 562), (962, 492)]:
        thick_line(d, [(tx - 16, ty + 12), (tx + 18, ty - 14)], deep, width=11)
    circle(d, 906, 438, 24, cream)

    # Big belly-up body.
    rotated_ellipse(img, 700, 668, 272, 168, 7, orange)
    rotated_ellipse(img, 716, 692, 186, 112, 7, cream, outline=None)
    d = ImageDraw.Draw(img)
    # Slow breathing curves across the great cream belly.
    for bx, by, brx in [(716, 648, 118), (724, 700, 142), (730, 752, 118)]:
        arc(d, bx, by, brx, 44, 18, 162, (238, 196, 150), width=8)
    for sx, sy, a in [(612, 540, -18), (700, 518, -6), (792, 532, 8),
                      (862, 580, 24)]:             # back stripes
        thick_line(d, [(sx, sy), (sx + 26 * math.sin(math.radians(a)),
                                   sy + 44)], deep, width=13)

    # Hind legs kicked up in the air, pink beans on show.
    for lx, ly, ang in [(806, 486, -24), (896, 540, 18)]:
        rotated_ellipse(img, lx, ly, 52, 96, ang, orange)
        px = lx + (30 if ang > 0 else -34)
        py = ly - 78
        ellipse(d, px, py, 34, 42, cream)
        ellipse(d, px, py + 12, 17, 14, (245, 140, 160), outline=None)
        for dx, dy in [(-20, -16), (0, -24), (20, -16)]:
            circle(d, px + dx, py + dy, 8, (245, 140, 160), outline=None)

    # Head, sunk into the pillow, facing the noise and ignoring it.
    hx, hy, hr = 566, 596, 138
    poly(d, [(hx - 104, hy - 78), (hx - 122, hy - 176), (hx - 34, hy - 122)],
         orange)                                    # far ear
    poly(d, [(hx - 96, hy - 96), (hx - 106, hy - 152), (hx - 52, hy - 116)],
         (250, 178, 168), outline=None)
    poly(d, [(hx + 40, hy - 124), (hx + 96, hy - 188), (hx + 122, hy - 84)],
         orange)                                    # near ear
    poly(d, [(hx + 58, hy - 118), (hx + 92, hy - 160), (hx + 106, hy - 96)],
         (250, 178, 168), outline=None)
    circle(d, hx, hy, hr, orange)
    ellipse(d, hx + 6, hy + 62, 86, 62, cream, outline=None)   # muzzle
    for dx in (-46, 0, 46):                        # forehead stripes
        thick_line(d, [(hx + dx, hy - 128), (hx + dx, hy - 92)], deep,
                   width=12)
    # Blissfully shut eyes: two deep downward curves.
    arc(d, hx - 58, hy - 26, 34, 26, 15, 165, INK, width=10)
    arc(d, hx + 62, hy - 26, 34, 26, 15, 165, INK, width=10)
    poly(d, [(hx - 16, hy + 26), (hx + 20, hy + 26), (hx + 2, hy + 48)],
         (238, 110, 130))                           # nose
    arc(d, hx - 22, hy + 44, 26, 20, 0, 150, INK, width=7)     # tiny smile
    arc(d, hx + 28, hy + 44, 26, 20, 30, 180, INK, width=7)
    # Tongue lolling out, one drool drop about to fall: deeply asleep.
    ellipse(d, hx + 4, hy + 82, 17, 24, (245, 130, 155))
    thick_line(d, [(hx + 4, hy + 66), (hx + 4, hy + 94)],
               (220, 96, 128), width=5)
    droplet(d, hx + 34, hy + 116, 9, 18)
    ellipse(d, hx - 96, hy + 34, 26, 15, (250, 160, 140), outline=None)
    ellipse(d, hx + 104, hy + 34, 26, 15, (250, 160, 140), outline=None)
    for side in (-1, 1):                           # whiskers, drooping
        for i, dy in enumerate((-6, 16, 38)):
            thick_line(d, [(hx + side * 74, hy + 34 + dy),
                           (hx + side * 168, hy + 22 + dy + i * 12)],
                       (255, 240, 220), width=6)

    # One front paw clamped firmly over the ear nearest the clock:
    # big, cream, and unmistakably plugging the noise out.
    rotated_ellipse(img, hx - 104, hy - 58, 50, 96, -30, orange)
    d = ImageDraw.Draw(img)
    ellipse(d, hx - 104, hy - 118, 46, 38, cream)
    ellipse(d, hx - 104, hy - 106, 20, 15, (245, 140, 160), outline=None)
    for dx in (-26, 0, 26):
        thick_line(d, [(hx - 104 + dx, hy - 146), (hx - 104 + dx, hy - 124)],
                   deep, width=7)
    # The other front paw curled on the belly, rising and falling.
    rotated_ellipse(img, 724, 716, 40, 78, 38, orange)
    ellipse(d, 682, 664, 34, 28, cream)
    for dx in (-16, 0, 16):
        thick_line(d, [(682 + dx, 644), (682 + dx, 662)], deep, width=6)

    # Dream bubbles drifting up from the nose, clear of the bells.
    # In the biggest one the cat is dreaming of a fish: bliss, not alarm.
    for bx, by, br in [(600, 430, 14), (622, 368, 22), (648, 292, 37)]:
        circle(d, bx, by, br, (206, 228, 252), width=6)
        circle(d, bx - br * 0.38, by - br * 0.42, br * 0.26,
               (255, 255, 255), outline=None)
    fx, fy = 642, 294
    poly(d, [(fx + 14, fy), (fx + 34, fy - 15), (fx + 34, fy + 15)],
         (52, 150, 150))                            # fish tail
    ellipse(d, fx, fy, 24, 14, (72, 172, 168))      # fish body
    circle(d, fx - 12, fy - 3, 3.5, INK, outline=None)
    arc(d, fx + 2, fy, 10, 11, -70, 70, (38, 118, 120), width=4)


def alarm_clock(img):
    """The clock, drawn on its own layer so it can lean into the shout."""
    layer = Image.new("RGBA", (sc(560), sc(640)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = 270, 300, 152
    red, dark_red, cream = (226, 62, 62), (178, 38, 48), (255, 244, 214)

    # Legs mid-scramble: one planted, one kicked back.
    thick_line(d, [(cx - 62, cy + 128), (cx - 96, cy + 216)], INK, width=17)
    thick_line(d, [(cx + 58, cy + 128), (cx + 128, cy + 196)], INK, width=17)
    ellipse(d, cx - 112, cy + 228, 46, 20, dark_red)        # shoes
    ellipse(d, cx + 150, cy + 204, 46, 20, dark_red)

    # Bells, hammer between them, all rattling.
    thick_line(d, [(cx - 84, cy - 118), (cx - 128, cy - 176)], INK, width=15)
    thick_line(d, [(cx + 84, cy - 118), (cx + 128, cy - 176)], INK, width=15)
    for bx, flip in [(cx - 150, -1), (cx + 150, 1)]:
        # Pale ghost bells offset either way: they are rattling that hard.
        for gx in (bx - 20, bx + 20):
            d.pieslice(box(gx, cy - 174, 70, 58), 180, 360,
                       fill=(255, 226, 150))
        d.pieslice(box(bx, cy - 168, 74, 62), 180, 360,
                   fill=(255, 196, 64), outline=INK, width=sc(7))
        ellipse(d, bx, cy - 168, 74, 18, (240, 168, 44))
        # Steam puffs: the bells are overheating from effort.
        for px, py, pr in [(bx - 30, cy - 248, 15), (bx + 8, cy - 268, 19),
                           (bx + 42, cy - 244, 13)]:
            circle(d, px, py, pr, (245, 240, 230), width=5)
    # A crack zigzagging down the nearer bell.  It has been at this a while.
    thick_line(d, [(cx + 138, cy - 226), (cx + 156, cy - 204),
                   (cx + 140, cy - 188), (cx + 158, cy - 170)],
               INK, width=6)
    thick_line(d, [(cx, cy - 138), (cx + 30, cy - 216)], INK, width=13)
    circle(d, cx + 36, cy - 224, 21, red)
    for rr in (52, 84):                                    # clang arcs
        arc(d, cx - 150, cy - 196, rr, rr * 0.8, 150, 245,
            (255, 226, 150), width=9)
        arc(d, cx + 150, cy - 196, rr, rr * 0.8, 295, 30,
            (255, 226, 150), width=9)

    # Body and face.
    circle(d, cx, cy, r, red)
    circle(d, cx, cy, r - 30, cream)
    for i in range(12):                                    # tick dots only
        a = math.radians(i * 30)
        big = i % 3 == 0
        circle(d, cx + (r - 52) * math.sin(a), cy - (r - 52) * math.cos(a),
               9 if big else 5, INK, outline=None)
    # Hands stuck at seven-ish: time to get up, allegedly.
    thick_line(d, [(cx, cy - 6), (cx - 44, cy + 52)], INK, width=15)
    thick_line(d, [(cx, cy - 6), (cx + 6, cy - 86)], INK, width=11)
    circle(d, cx, cy - 6, 13, red)

    # Screwed-shut eyes, straining brows, wide-open shouting mouth.
    thick_line(d, [(cx - 84, cy - 58), (cx - 44, cy - 40), (cx - 84, cy - 20)],
               INK, width=11)
    thick_line(d, [(cx + 84, cy - 58), (cx + 44, cy - 40), (cx + 84, cy - 20)],
               INK, width=11)
    thick_line(d, [(cx - 92, cy - 84), (cx - 40, cy - 66)], INK, width=12)
    thick_line(d, [(cx + 92, cy - 84), (cx + 40, cy - 66)], INK, width=12)
    ellipse(d, cx, cy + 58, 44, 52, (122, 30, 44))
    ellipse(d, cx, cy + 86, 30, 20, (244, 120, 140), outline=None)
    ellipse(d, cx - 96, cy + 30, 24, 14, (250, 150, 130), outline=None)
    ellipse(d, cx + 96, cy + 30, 24, 14, (250, 150, 130), outline=None)

    # Left arm windmilling behind; right arm thrusts the megaphone out.
    thick_line(d, [(cx - 138, cy + 36), (cx - 216, cy - 44)], INK, width=17)
    circle(d, cx - 222, cy - 56, 24, cream)
    thick_line(d, [(cx + 132, cy + 44), (cx + 196, cy + 76)], INK, width=17)

    layer = layer.rotate(-7, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (sc(-38), sc(246)))

    # Megaphone, aimed point-blank at the cat's covered ear.
    d = ImageDraw.Draw(img)
    poly(d, [(384, 646), (496, 584), (496, 736), (384, 698)],
         (255, 196, 64))
    ellipse(d, 496, 660, 26, 78, (240, 168, 44))
    ellipse(d, 496, 660, 14, 52, (196, 120, 36), outline=None)
    d.rounded_rectangle([sc(354), sc(638), sc(392), sc(706)], radius=sc(12),
                        fill=dark_red, outline=INK, width=sc(6))
    circle(d, 408, 718, 25, cream)                 # hand gripping it
    # Bold orange sound waves slamming into the cat's cheek, so the
    # blast reads at a glance even against the cream muzzle.
    for rr in (32, 60, 88):
        arc(d, 514, 660, rr, rr * 1.18, -54, 54, (255, 112, 48), width=15)

    # Sweat flying off in every direction.  It is trying SO hard.
    for sx, sy, size, tilt in [(128, 330, 15, -48), (92, 440, 12, -70),
                               (196, 268, 13, -24), (392, 300, 13, 34),
                               (436, 416, 11, 58), (104, 560, 11, -82)]:
        droplet(d, sx, sy, size, tilt)
    # Rattle lines around the whole clock.
    for x1, y1, x2, y2 in [(64, 640, 34, 676), (84, 742, 56, 786),
                           (392, 742, 420, 786)]:
        thick_line(d, [(x1, y1), (x2, y2)], (255, 226, 150), width=9)


def failed_attempts(img, d):
    """Props of earlier, equally useless plans, abandoned on the floor."""
    # Tipped bucket on its side and its puddle: cold water did nothing.
    ellipse(d, 336, 922, 100, 20, (120, 190, 235))
    ellipse(d, 300, 916, 42, 12, (160, 212, 245), outline=None)
    poly(d, [(208, 862), (208, 938), (282, 926), (282, 874)], (150, 160, 190))
    ellipse(d, 208, 900, 16, 38, (196, 206, 228))
    ellipse(d, 208, 900, 8, 26, (110, 122, 156), outline=None)
    droplet(d, 314, 898, 9, 62)
    droplet(d, 352, 910, 7, 80)
    # Dropped feather: tickling did nothing either.  Barbs along the
    # shaft so it reads as a feather, not a leaf.
    rotated_ellipse(img, 540, 934, 74, 26, 14, (245, 238, 220))
    d = ImageDraw.Draw(img)
    thick_line(d, [(462, 954), (612, 916)], (196, 178, 150), width=6)
    for t in (0.18, 0.34, 0.5, 0.66, 0.82):
        bx = 462 + 150 * t
        by = 954 - 38 * t
        thick_line(d, [(bx, by), (bx + 16, by - 20)], (214, 196, 168), width=5)
        thick_line(d, [(bx, by), (bx + 18, by + 14)], (214, 196, 168), width=5)


def main():
    img = Image.new("RGBA", (W * S, H * S), (35, 40, 92, 255))
    d = ImageDraw.Draw(img)
    background(img, d)
    ellipse(d, 262, 856, 196, 30, (52, 44, 96), outline=None)  # clock shadow
    bed_and_cat(img, d)
    d = ImageDraw.Draw(img)
    alarm_clock(img)
    d = ImageDraw.Draw(img)
    failed_attempts(img, d)

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    targets = ["/output/entry.png",
               os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "entry.png")]
    written = []
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            out.save(path, "PNG", optimize=True)
            written.append(path)
        except OSError:
            continue
    if not written:
        raise SystemExit("could not write entry.png anywhere")
    for path in written:
        print("wrote", path, out.size)


if __name__ == "__main__":
    main()
