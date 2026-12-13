"""Paint the STATIC character cards for 'Bridge Ticklers' with the kit's own brush (cards/_kit = kit2/vec.py + rick10.py).
Characters do not animate in this short (user rule): each is ONE flat card that always faces the camera; only the camera moves.
Run:  python3 cards/paint_cards.py        -> cards/png/<name>.png (RGBA, transparent) + cards/contact_sheet.png
Head-unit drawing: head centre = (0,0), R = 150 px, y grows downward.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "_kit"))
import numpy as np
from PIL import Image
from vec import Canvas, ellipse, INK, mix
import rick10 as r

R = 150
W, H = 640, 1180
OX, OY = W // 2, 210
OUT = os.path.join(HERE, "png")
os.makedirs(OUT, exist_ok=True)


def barrel(pn, col, shade, y0=0.95, y1=3.15, hw=1.0, clip_details=None):
    pts = [(-hw * .86, y0), (-hw * 1.02, y0 + .8), (-hw * .92, y0 + 1.7), (-hw * .55, y1), (hw * .55, y1 + .02),
           (hw * 1.0, y0 + 1.7), (hw * 1.1, y0 + .8), (hw * .9, y0)]
    m = pn.shape(pts, col, lw=0.06, n=22)
    pn.eblob(.55, y0 + 1.2, .75, 1.3, shade, clip=m, opacity=.55, blur=.25)
    return m


def legs(pn, spread=.42, y0=3.05, y1=4.75, boots="#1b1622", pants=None):
    for sx, dx in ((-1, -.06), (1, .06)):
        x0, x1 = sx * spread * .8, sx * spread + dx
        if pants:
            pn.line([(x0, y0), (x1, y1 - .2)], .17, pants, n=0)
        r.noodle(pn, [(x0, y0), ((x0 + x1) / 2 + sx * .04, (y0 + y1) / 2), (x1, y1)], .095)
        r.foot(pn, x1, y1 + .02, sx)


def arm(pn, sh, el, ha, lw=.085):
    r.noodle(pn, [sh, el, ha], lw)
    r.hand(pn, ha[0], ha[1], .11)


def face(pn, hm, kind, brows=(0.0, 0.0)):
    ex = .39
    if kind == "laugh":
        for s in (-1, 1):
            r.eye(pn, s * ex, -.06, .12, .16, s * -.05, clip=hm, cut=.62)
        r.brow(pn, -.62, -.42, -.15, -.5, th=.07, clip=hm); r.brow(pn, .15, -.5, .62, -.42, th=.07, clip=hm)
        r.mouth_laugh(pn, 0.0, .40, .46, .42)
    elif kind == "grin":
        for s in (-1, 1):
            r.eye(pn, s * ex, -.05, .1, .16, s * .06, clip=hm, cut=.3)
        r.brow(pn, -.62, -.38, -.15, -.45, clip=hm); r.brow(pn, .15, -.45, .62, -.38, clip=hm)
        pn.line([(-.46, .38), (-.2, .62), (.12, .66), (.46, .36)], .06, n=18)
        pn.line([(.5, .34), (.44, .4)], .05, n=0)
    elif kind == "shout":
        for s in (-1, 1):
            r.eye(pn, s * ex, -.04, .1, .15, s * .12, clip=hm, cut=.45)
        r.brow(pn, -.66, -.28, -.12, -.48, th=.1, clip=hm); r.brow(pn, .12, -.48, .66, -.28, th=.1, clip=hm)
        pn.ell(0, .52, .3, .36, "#5e1820", lw=.055)
        pn.eblob(.04, .66, .17, .1, "#e0707a", opacity=.9)
    elif kind == "worry":
        for s in (-1, 1):
            r.eye(pn, s * ex, -.02, .12, .2, 0, clip=hm, cut=.05)
        r.brow(pn, -.66, -.34, -.14, -.52, th=.07, clip=hm); r.brow(pn, .14, -.52, .66, -.34, th=.07, clip=hm)
        pn.line([(-.3, .6), (-.1, .53), (.1, .62), (.3, .54)], .055, n=14)
    elif kind == "squint":
        for s in (-1, 1):
            r.eye(pn, s * ex, -.04, .12, .15, s * -.08, clip=hm, cut=.58)
        r.brow(pn, -.64, -.36, -.12, -.4, th=.1, clip=hm); r.brow(pn, .12, -.4, .64, -.36, th=.1, clip=hm)
        pn.line([(-.26, .56), (0, .6), (.3, .5)], .06, n=14)
    elif kind == "smirk":
        for s in (-1, 1):
            r.eye(pn, s * ex, -.05, .1, .15, s * .03, clip=hm, cut=.4)
        r.brow(pn, -.62, -.4, -.14, -.36, clip=hm); r.brow(pn, .14, -.5, .62, -.46, clip=hm)
        pn.line([(-.34, .5), (-.05, .58), (.3, .44), (.42, .34)], .06, n=14)
    # nose
    pn.line([(.04, .12), (.14, .26), (.04, .3)], .045, n=10)


def stache(pn, col="#3a2a22", y=.38, w=.44):
    pn.shape([(-w, y + .02), (-w * .5, y - .08), (0, y - .02), (w * .5, y - .08), (w, y + .02), (w * .7, y + .17), (0, y + .08), (-w * .7, y + .17)],
             col, lw=.04, n=18)


# ----- hats (head top at y = -1.04) -----
def hat_flatcap(pn, col="#4a5a6a", band="#2a3440"):
    m = pn.shape([(-.98, -.35), (-.95, -.8), (-.45, -1.2), (.3, -1.3), (.85, -1.0), (1.0, -.5), (.95, -.3), (0, -.55)], col, lw=.06, n=20)
    pn.eblob(.35, -.95, .6, .3, mix(col, "#ffffff", .25), clip=m, opacity=.5, blur=.15)
    pn.shape([(-1.0, -.38), (-.2, -.52), (.6, -.5), (1.12, -.34), (1.0, -.22), (.1, -.36), (-.7, -.24)], band, lw=.05, n=16)
    pn.eblob(0, -.97, .08, .08, "#c9b16a")


def hat_top(pn, col="#201c26"):
    pn.ell(0, -.78, 1.2, .26, col, lw=.06)
    m = pn.shape([(-.72, -.8), (-.76, -2.0), (-.55, -2.28), (.55, -2.3), (.78, -2.0), (.74, -.8)], col, lw=.06, n=18)
    pn.shape([(-.74, -1.0), (.76, -1.02), (.75, -1.28), (-.75, -1.26)], "#8a2530", lw=.04, n=10, clip=None)
    pn.eblob(-.35, -1.7, .12, .45, "#6a6476", clip=m, opacity=.45, blur=.1)


def hat_bonnet(pn, col="#d9c27a", ribbon="#b13a52"):
    pn.shape([(-1.1, .25), (-1.18, -.5), (-.8, -1.2), (0, -1.5), (.8, -1.2), (1.18, -.5), (1.1, .25), (.84, .1), (.78, -.55), (0, -.8), (-.78, -.55), (-.84, .1)], col, lw=.06, n=24)
    pn.shape([(-1.0, -.62), (-.3, -.5), (.3, -.5), (1.0, -.62), (.98, -.4), (.3, -.28), (-.3, -.28), (-.98, -.4)], ribbon, lw=.045, n=14)
    pn.shape([(.5, -1.1), (1.1, -1.9), (1.3, -1.5), (.9, -1.0)], "#e8e2d0", lw=.045, n=14)   # feather


def hat_derby(pn, col="#5a3a2a"):
    pn.ell(0, -.7, 1.18, .25, col, lw=.06)
    m = pn.shape([(-.85, -.72), (-.86, -1.25), (-.45, -1.62), (.4, -1.62), (.84, -1.25), (.85, -.72)], col, lw=.06, n=18)
    pn.shape([(-.86, -.9), (.86, -.92), (.85, -1.08), (-.86, -1.06)], "#241c1c", lw=.035, n=10)
    pn.eblob(.3, -1.35, .3, .2, mix(col, "#ffffff", .25), clip=m, opacity=.5, blur=.1)


def hat_earflap(pn, col="#6a4a30", fur="#e6dccb"):
    for s in (-1, 1):   # flaps hang past the ears
        pn.shape([(s * .82, -.5), (s * 1.12, -.2), (s * 1.12, .55), (s * .86, .7), (s * .72, .35)], col, lw=.055, n=16)
        pn.shape([(s * .84, .35), (s * 1.1, .46), (s * .9, .74), (s * .72, .52)], fur, lw=.04, n=10)
    m = pn.shape([(-.95, -.3), (-.95, -.9), (-.5, -1.3), (.45, -1.32), (.92, -.9), (.95, -.3), (0, -.5)], col, lw=.06, n=20)
    pn.shape([(-1.0, -.38), (0, -.62), (1.0, -.38), (.95, -.18), (0, -.38), (-.95, -.18)], fur, lw=.045, n=16)
    pn.eblob(.3, -1.0, .5, .25, mix(col, "#ffffff", .25), clip=m, opacity=.5, blur=.12)


def hat_railcap(pn, col="#232a44"):
    m = pn.shape([(-1.0, -.38), (-.96, -.95), (-.5, -1.22), (.5, -1.22), (.96, -.95), (1.0, -.38), (0, -.52)], col, lw=.06, n=20)
    pn.eblob(.3, -.95, .5, .25, mix(col, "#ffffff", .22), clip=m, opacity=.5, blur=.12)
    pn.shape([(-1.02, -.4), (0, -.56), (1.02, -.4), (1.1, -.18), (0, -.3), (-1.1, -.18)], "#14161f", lw=.05, n=14)
    pn.ell(0, -.74, .16, .13, "#d9a93a", lw=.035)


def hat_bandana(pn, col="#a8322a"):
    m = pn.shape([(-.98, -.2), (-.95, -.8), (-.5, -1.16), (.5, -1.16), (.95, -.8), (.98, -.2), (0, -.55)], col, lw=.06, n=20)
    for i in range(7):
        pn.eblob(-.7 + i * .23, -.82 + (i % 2) * .2, .045, .045, "#f2e8d8", clip=m)
    pn.shape([(.9, -.45), (1.35, -.55), (1.25, -.2), (1.4, .05), (.95, -.05)], col, lw=.045, n=12)


HATS = dict(flatcap=hat_flatcap, top=hat_top, bonnet=hat_bonnet, derby=hat_derby, earflap=hat_earflap, railcap=hat_railcap,
            bandana=hat_bandana)


def character(name, body, shade, hat, hatcol, kind, arms, pants="#2a2a3a", hair=None, mus=None, extras=None, hw=1.0, bodyh=(.95, 3.15)):
    cv = Canvas(W, H)
    pn = r.Pen(cv, OX, OY, R)
    legs(pn, pants=pants)
    bm = barrel(pn, body, shade, y0=bodyh[0], y1=bodyh[1], hw=hw)
    if extras:
        extras(pn, bm)
    for a in arms:
        arm(pn, *a)
    if hair:
        for s in (-1, 1):
            pn.shape([(s * .92, -.25), (s * 1.06, .05), (s * .88, .4), (s * .78, .0)], hair, lw=.05, n=12)
    hm = r.head(pn)
    face(pn, hm, kind)
    if mus:
        stache(pn, mus)
    HATS[hat](pn, hatcol) if hatcol else HATS[hat](pn)
    return cv.out()


# ---------------- the cast ----------------
def ex_overalls(pn, m):
    pn.shape([(-.78, 1.0), (-.72, 3.0), (.8, 3.05), (.74, 1.0), (.3, 1.5), (-.3, 1.5)], "#3f5f9e", lw=.05, clip=m, n=10)
    for s in (-1, 1):
        pn.line([(s * .45, .95), (s * .3, 1.7)], .12, "#3f5f9e", clip=m, n=0)
        pn.ell(s * .3, 1.75, .06, .06, "#d9a93a", lw=.025)
    pn.line([(-.35, 1.9), (.35, 1.9)], .02, INK, clip=m, n=0)


def ex_coat(pn, m):
    pn.line([(.05, 1.0), (.0, 3.1)], .05, INK, clip=m, n=0)
    for i in range(4):
        pn.ell(.2, 1.55 + i * .42, .055, .055, "#d9c27a", lw=.025)
    pn.shape([(-.6, .95), (0, 1.5), (.7, .95), (.5, 1.25), (0, 1.8), (-.4, 1.25)], "#cfc4b0", lw=.05, clip=m, n=10)   # fur collar
    pn.line([(-.95, 2.55), (.98, 2.5)], .12, "#2a2430", clip=m, n=0)   # belt
    pn.eblob(0, 2.52, .11, .09, "#d9a93a")


def ex_vest(pn, m):
    pn.shape([(-.55, 1.0), (-.5, 3.0), (.5, 3.0), (.55, 1.0), (.15, 1.5), (-.15, 1.5)], "#7a2f3c", lw=.045, clip=m, n=10)
    pn.line([(-.45, 2.2), (.5, 2.2)], .03, "#d9c27a", clip=m, n=0)
    pn.shape([(-.12, 1.0), (.12, 1.0), (.18, 1.35), (0, 1.9), (-.18, 1.35)], "#efe7d6", lw=.03, clip=m, n=8)


def ex_dress(pn, m):
    pn.shape([(-.5, 2.2), (0, 2.45), (.5, 2.2), (.95, 3.1), (-.95, 3.1)], "#7a2f55", lw=.05, clip=m, n=10)
    for i in range(5):
        pn.line([(-.8 + i * .4, 2.7), (-.75 + i * .4, 3.05)], .03, mix("#7a2f55", "#ffffff", .35), clip=m, n=0)
    pn.line([(-1.0, 2.2), (1.0, 2.2)], .1, "#d9c27a", clip=m, n=0)


def ex_lantern_coat(pn, m):
    pn.line([(.0, 1.0), (.0, 3.1)], .045, INK, clip=m, n=0)
    pn.line([(-1.0, 2.45), (1.05, 2.42)], .1, "#241f2a", clip=m, n=0)
    pn.shape([(-.45, .95), (0, 1.35), (.45, .95), (.3, 1.1), (0, 1.5), (-.3, 1.1)], "#8c8a98", lw=.04, clip=m, n=8)


def lantern(pn, x, y):
    pn.line([(x, y - .45), (x, y - .22)], .04, INK, n=0)
    pn.shape([(x - .18, y - .22), (x + .18, y - .22), (x + .22, y + .26), (x - .22, y + .26)], "#ffcf5a", lw=.05, n=8)
    pn.eblob(x, y + .02, .3, .34, "#ffe9a0", opacity=.45, blur=.18)
    pn.shape([(x - .24, y - .26), (x + .24, y - .26), (x + .15, y - .4), (x - .15, y - .4)], "#2a2430", lw=.04, n=8)
    pn.line([(x - .1, y - .15), (x - .1, y + .2)], .02, INK, n=0); pn.line([(x + .1, y - .15), (x + .1, y + .2)], .02, INK, n=0)


SPECS = {}


def build_all():
    sheets = {}
    # arms: (shoulder, elbow, hand) in head units
    sheets["worker_a"] = character("worker_a", "#c8b48a", "#8a744c", "flatcap", "#4a5a6a", "grin",
        [((-.85, 1.45), (-1.25, 1.2), (-1.35, .55)), ((.85, 1.45), (1.2, 1.25), (1.4, .7))], extras=ex_overalls, pants="#3f5f9e")
    sheets["worker_b"] = character("worker_b", "#a88a68", "#6a4e34", "bandana", "#a8322a", "smirk",
        [((-.85, 1.45), (-1.2, 2.0), (-1.1, 2.6)), ((.85, 1.45), (1.15, 1.9), (1.0, 2.55))], extras=ex_overalls, pants="#6a4e34", mus="#4a3426")
    sheets["passenger_m"] = character("passenger_m", "#34405a", "#1c2438", "top", "#201c26", "laugh",
        [((-.85, 1.5), (-1.15, 2.1), (-.5, 2.3)), ((.85, 1.5), (1.15, 2.1), (.5, 2.3))], extras=ex_vest, pants="#262634", mus="#2a2220")
    sheets["passenger_f"] = character("passenger_f", "#7a3a60", "#4a2038", "bonnet", None, "laugh",
        [((-.85, 1.5), (-1.3, 1.1), (-.75, .5)), ((.85, 1.5), (1.1, 2.0), (.4, 2.0))], extras=ex_dress, pants="#7a2f55", hw=1.12)
    sheets["passenger_k"] = character("passenger_k", "#5a6a4a", "#34402c", "derby", "#5a3a2a", "laugh",
        [((-.85, 1.5), (-1.4, 1.4), (-1.75, 1.0)), ((.85, 1.5), (1.15, 2.1), (.5, 2.2))], extras=ex_vest, pants="#3a3a2a", mus="#6a5a48")
    sheets["brakeman_crank"] = character("brakeman_crank", "#6a4a34", "#3a281c", "earflap", "#6a4a30", "shout",
        [((-.85, 1.45), (-1.3, 1.0), (-.95, .35)), ((.85, 1.45), (1.2, 1.0), (.8, .4))], extras=ex_coat, pants="#34303c", hw=1.08)
    sheets["brakeman_stand"] = character("brakeman_stand", "#6a4a34", "#3a281c", "earflap", "#6a4a30", "worry",
        [((-.85, 1.45), (-1.15, 2.0), (-1.1, 2.7)), ((.85, 1.45), (1.15, 2.0), (1.1, 2.7))], extras=ex_coat, pants="#34303c", hw=1.08)
    sheets["crewman_a"] = character("crewman_a", "#3a4452", "#222a36", "railcap", "#232a44", "squint",
        [((-.85, 1.45), (-1.25, 2.0), (-1.2, 2.7)), ((.85, 1.45), (1.3, 1.5), (1.45, .9))], extras=ex_lantern_coat, pants="#2a2a34")
    sheets["crewman_b"] = character("crewman_b", "#58503e", "#34301f", "flatcap", "#7a6a4a", "worry",
        [((-.85, 1.45), (-1.2, 1.9), (-1.3, 2.6)), ((.85, 1.45), (1.2, 1.9), (1.25, 2.6))], extras=ex_overalls, pants="#4a4636", mus="#6a5a48")
    return sheets


def add_lantern(im, x, y):
    cv = Canvas(W, H)
    pn = r.Pen(cv, OX, OY, R)
    lantern(pn, x, y)
    return Image.alpha_composite(im, cv.out())


if __name__ == "__main__":
    S = build_all()
    # crewman_a holds a lantern in its raised hand
    S["crewman_a"] = add_lantern(S["crewman_a"], 1.45, .9 + .55)
    # lying brakeman for the payoff: the standing card turned 90 degrees (still ONE flat card facing the camera)
    S["brakeman_flat"] = S["brakeman_stand"].rotate(-90, expand=True, resample=Image.BICUBIC)
    for k, im in S.items():
        bb = im.getbbox()
        im = im.crop(bb)
        im.save(os.path.join(OUT, k + ".png"))
        S[k] = im
        print(k, im.size)
    # contact sheet
    names = list(S)
    sheet = Image.new("RGBA", (W * 5 // 2, H * 2 // 2 + 40), (150, 190, 215, 255))
    x = 10
    row = 0
    xs = [0, 0]
    for k in names:
        im = S[k].copy(); im.thumbnail((W // 2 - 10, H // 2 - 10))
        rr = 0 if xs[0] < sheet.width - im.width else 1
        row = 0 if xs[0] + im.width < sheet.width else 1
        sheet.alpha_composite(im, (xs[row] + 5, row * (H // 2) + 10)); xs[row] += im.width + 10
    sheet.convert("RGB").save(os.path.join(HERE, "contact_sheet.png"))
