"""
One-off: turns a photo into portrait.txt, a grid of brightness levels 0-9 (space = background).
build.py turns those levels into pink ASCII. Needs opencv-python + numpy; run only when the photo changes:

    python make_portrait.py photo.png [rows] [--debug]
"""
import sys
import cv2
import numpy as np

ROWS = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 62
A_CW, A_LH = 5.1, 11.3              # portrait glyph width / line height, must match build.py
PAD_TOP = 0.03                      # space above the hair, as a fraction of the crop height

# Cutout seeds per photo, in source-photo pixels. Pick one with --preset=<name>.
#   crop:  (x0, x1, y1)  horizontal crop and bottom edge (top follows the hair)
#   face:  ellipse (centre, half-axes) that is certainly you
#   body:  rectangles that are certainly you
#   bg:    rectangles that are certainly not you;  bg_poly: polygons that are certainly not you
#   lips:  (mouth-line centre, influence half-axes, how much thinner: 0 = unchanged)
PRESETS = {
    "balcony": dict(   # 1600x1200, scarf + maroon sweater
        crop=(310, 1330, 1200),
        face=((780, 380), (240, 310)),
        body=[(330, 830, 1300, 1200), (380, 480, 520, 880), (1030, 560, 1180, 960)],
        bg=[(0, 0, 1600, 22), (0, 0, 440, 280), (0, 0, 290, 980), (1090, 0, 1600, 400),
            (1215, 420, 1420, 720), (1440, 0, 1600, 1200)],
        bg_poly=[[(790, 30), (848, 88), (892, 112), (912, 136), (928, 160), (952, 184), (980, 208),
                  (1012, 232), (1032, 256), (1090, 256), (1090, 30)]],
        lips=((870, 478), (125, 80), 0.30),
    ),
    "arm": dict(       # 1496x1496, arm raised over the head
        crop=(380, 1440, 1330),
        face=((820, 500), (280, 380)),
        body=[(380, 1100, 1230, 1496), (1270, 300, 1440, 950), (800, 30, 1300, 170), (490, 380, 600, 950),
              (470, 150, 640, 380)],
        bg=[(0, 0, 295, 1050), (1140, 240, 1265, 700), (1258, 1060, 1496, 1496)],
        bg_poly=[],
        lips=((950, 580), (115, 85), 0.30),
    ),
    "white-shirt": dict(  # 746x1600 phone screenshot (black bars), white shirt in the garden; upper half only
        crop=(195, 625, 990),
        face=((370, 600), (80, 120)),
        body=[(220, 790, 560, 1000), (205, 640, 250, 760), (430, 690, 490, 900),
              (300, 450, 430, 500), (270, 495, 450, 540)],   # crown incl. the parting
        bg=[(0, 0, 746, 415), (0, 1320, 746, 1600), (0, 415, 185, 770), (585, 415, 746, 740),
            (455, 455, 520, 528)],
        bg_poly=[[(487, 560), (500, 650), (512, 710), (525, 770), (532, 800), (572, 830), (578, 870),
                  (597, 900), (617, 930), (614, 962), (600, 990), (746, 990), (746, 560)]],   # sleeve + garden right of the hair
        lips=((376, 655), (58, 30), 0.38, 0.16),   # thinner by 38%, narrower by 16%
        soften=[((336, 652), (11, 15), (300, 318, 640, 668), 0.55),   # smile-crease shadow left of the mouth
                ((376, 655), (40, 20), (300, 318, 640, 668), 0.35)], # lips: a little lighter
        scale=1.0,        # small photo: run the cutout at full size
    ),
    "black-top": dict(    # 746x1600 phone screenshot (black bars), curls + black top indoors; upper half only
        crop=(110, 660, 980),
        face=((360, 580), (115, 165)),
        body=[(300, 880, 520, 1000), (190, 420, 250, 880), (465, 460, 530, 880), (290, 330, 460, 400)],
        bg=[(0, 0, 746, 268), (0, 1335, 746, 1600), (0, 0, 72, 1600), (676, 0, 746, 1600),
            (72, 268, 235, 318), (505, 268, 676, 345), (72, 268, 140, 580), (615, 345, 676, 600),
            (72, 580, 138, 775), (480, 318, 676, 375), (546, 450, 676, 830)],
        bg_poly=[],
        lips=((345, 692), (75, 40), 0.30),
        scale=1.0,
    ),
}
preset = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--preset=")), "white-shirt")
P = PRESETS[preset]
X0, X1, Y1 = P["crop"]
FACE, BODY, BACKGROUND, LIPS = P["face"], P["body"], P["bg"], P["lips"]

img = cv2.imread(sys.argv[1])
h, w = img.shape[:2]
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def thinner_lips(g):
    """Pull the lips toward the mouth line: inside a soft ellipse each pixel samples from further
    out vertically, so the lip band gets narrower and the skin around it closes in smoothly."""
    (cx, cy), (rx, ry), amount, *rest = LIPS
    amount_x = rest[0] if rest else 0.0                         # optional: also make the mouth narrower
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    weight = np.clip(1 - d, 0, 1) ** 1.5                        # 1 at the centre, 0 at the edge
    map_y = cy + (yy - cy) * (1 + amount * weight)
    map_x = cx + (xx - cx) * (1 + amount_x * weight)
    return cv2.remap(g, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


gray = thinner_lips(gray)


def soften_shadows(g):
    """Blend small shadows (e.g. a smile crease) into the nearby skin tone so they don't read as lip."""
    yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]].astype(np.float32)
    g = g.astype(np.float32)
    for (cx, cy), (rx, ry), (sx0, sx1, sy0, sy1), amount in P.get("soften", []):
        skin = float(np.median(g[sy0:sy1, sx0:sx1]))
        wgt = amount * np.clip(1 - ((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2, 0, 1) ** 0.5
        g = np.where(g < skin, g + (skin - g) * wgt, g)
    return np.clip(g, 0, 255).astype(np.uint8)


gray = soften_shadows(gray)

# ── cut the person out (GrabCut at half size for speed, then upscale the mask) ──
s = P.get("scale", 0.5)
small =cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
mask = np.full(small.shape[:2], cv2.GC_PR_BGD, np.uint8)
mask[int(30 * s):, int(X0 * s):int(X1 * s)] = cv2.GC_PR_FGD
for x0, y0, x1, y1 in BACKGROUND:
    mask[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)] = cv2.GC_BGD
(cx, cy), (ax, ay) = FACE
cv2.ellipse(mask, (int(cx * s), int(cy * s)), (int(ax * s), int(ay * s)), 0, 0, 360, cv2.GC_FGD, -1)
for poly in P['bg_poly']:
    cv2.fillPoly(mask, [(np.array(poly) * s).astype(np.int32)], cv2.GC_BGD)
for bx0, by0, bx1, by1 in BODY:
    mask[int(by0 * s):int(by1 * s), int(bx0 * s):int(bx1 * s)] = cv2.GC_FGD
bgm, fgm = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(small, mask, None, bgm, fgm, 8, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
m = np.where(cv2.GaussianBlur(m, (9, 9), 0) > 127, 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
if "--debug" in sys.argv:
    cv2.imwrite("mask_debug.png", m)

# ── crop: from just above the hair to the bottom of the photo; COLS follows from the aspect ratio ──
crop_w = X1 - X0
hair_top = int(np.where(m[:, X0:X1].max(1) > 0)[0].min())
air = int((h - hair_top) * PAD_TOP)
top = max(0, hair_top - air)
crop_h = min(Y1, h) - top
COLS = round(crop_w * ROWS * A_LH / (crop_h * A_CW))
g, mm = gray[top:top + crop_h, X0:X1], m[top:top + crop_h, X0:X1]
mm = mm.copy()
for r in range(hair_top - top, hair_top - top + 40):     # smooth dome: no notch at the parting
    xs = np.where(mm[r] > 0)[0]
    if len(xs):
        mm[r, xs.min():xs.max() + 1] = 255

# ── tone: even out the lighting, keep glasses / eyes / lips crisp ──
g = cv2.createCLAHE(2.2, (8, 8)).apply(g)
edges = cv2.Canny(cv2.GaussianBlur(g, (5, 5), 0), 50, 130)
edges = cv2.dilate(edges, np.ones((3, 3), np.uint8))
sm = cv2.resize(g, (COLS, ROWS), interpolation=cv2.INTER_AREA) / 255.0
es = cv2.resize(edges, (COLS, ROWS), interpolation=cv2.INTER_AREA) / 255.0
ms = cv2.resize(mm, (COLS, ROWS), interpolation=cv2.INTER_AREA) / 255.0

# smooth outline: average each row's left/right edge with its neighbours, then refill between them
rows_in = [r for r in range(ROWS) if (ms[r] > 0.5).any()]
L = np.array([np.where(ms[r] > 0.5)[0].min() for r in rows_in], float)
R = np.array([np.where(ms[r] > 0.5)[0].max() for r in rows_in], float)
k = np.exp(-0.5 * (np.arange(-4, 5) / 2.0) ** 2); k /= k.sum()
smooth = lambda e: np.convolve(np.pad(e, 4, mode="edge"), k, mode="valid")
ms = np.zeros_like(ms)
for r, l, rr in zip(rows_in, smooth(L), smooth(R)):
    ms[r, int(round(l)):int(round(rr)) + 1] = 1.0
v = np.clip(sm - es * 0.5, 0, 1)
inside = ms > 0.5
lo, hi = np.percentile(v[inside], 2), np.percentile(v[inside], 98)
v = np.clip((v - lo) / (hi - lo + 1e-6), 0, 1)

lines = ["".join(str(min(9, int(v[r, c] * 10))) if ms[r, c] > 0.5 else " " for c in range(COLS)).rstrip()
         for r in range(ROWS)]
open("portrait.txt", "w").write("\n".join(lines) + "\n")
print(f"wrote portrait.txt {ROWS} rows x {COLS} cols (crop y {top}..{top + crop_h}, hair top {hair_top})")
