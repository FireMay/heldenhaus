"""Zeichnet die Landkarte des Hauses und schreibt app/src/main/assets/karte.js.

Aufruf: python3 tools/karte_haus.py game-icons/icons.json (braucht Pillow, numpy und OpenCV; nur nötig, wenn sich die Karte ändert)
"""
import base64, json, math, pathlib, random, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
from bau import BAUTEN
from lexikon import BRAUCHT, LAND

V = dict(A=(390,92),C1=(500,203),C2=(498,120),C3=(556,120),C4=(558,262),L1=(112,372),Lb=(170,386),R1=(668,372),Rb=(610,386),M1=(322,380),M2=(470,376),
 L2=(166,590),N1=(318,584),N2=(470,592),R2=(614,588),L3=(164,800),P1=(312,806),P2=(464,798),R3=(616,804),L5=(166,1010),P3=(314,1016),P4=(462,1008),R5=(612,1012),
 L6=(192,1210),Q=(470,1222),R6=(590,1204),W1=(165,850),W2=(615,856),G1=(20,878),G2=(26,1020),X1=(758,882),X2=(752,1020),
 F1=(132,344),F2=(648,344),S1=(500,340),S2=(500,286),S3=(556,286),S4=(556,340))
fertig = {}

def linie(a, b):
    """Gezackte Grenze zwischen zwei Punkten; Nachbarn teilen sich dieselbe Linie."""
    if (b, a) in fertig: return fertig[(b, a)][::-1]
    if (a, b) not in fertig:
        r = random.Random(a + b + "7")
        def teile(p, q, n):
            d = math.dist(p, q)
            if n == 0 or d < 7: return [p]
            o = r.gauss(0, .085) * d
            m = ((p[0]+q[0])/2 - (q[1]-p[1])/d*o, (p[1]+q[1])/2 + (q[0]-p[0])/d*o)
            return teile(p, m, n-1) + teile(m, q, n-1)
        fertig[(a, b)] = teile(V[a], V[b], 6) + [V[b]]
    return fertig[(a, b)]

def weg(s):
    s = s.split(); return [p for a, b in zip(s, s[1:] + s[:1]) for p in linie(a, b)[:-1]]

def insel(cx, cy, rx, ry, s):
    r = random.Random(s); ph = [r.random()*6.28 for _ in range(6)]
    f = lambda w: 1 + sum(.13/(k+1)*math.sin((k+2)*w + ph[k]) for k in range(6))
    return [(cx + rx*f(w)*math.cos(w), cy + ry*f(w)*math.sin(w)) for w in (i*6.283/90 for i in range(90))]

FORM = dict(
 filterhexe=(weg("A C1 C2 C3 C4 R1 Rb M2 M1 Lb L1"), (386,262)),
 abflussnixe=(weg("Lb M1 N1 L2"), (242,470)), schnarchula=(weg("M1 M2 N2 N1"), (394,470)), kuddelmuddel=(weg("M2 Rb R2 N2"), (540,470)),
 stapelius=(weg("L2 N1 P1 L3"), (240,684)), kalkulus=(weg("N1 N2 P2 P1"), (392,684)), sockenhydra=(weg("N2 R2 R3 P2"), (540,684)),
 fettfleck=(weg("L3 P1 P3 L5 W1"), (240,894)), nadelgeist=(weg("P1 P2 P4 P3"), (390,894)), latschone=(weg("P2 R3 W2 R5 P4"), (540,894)),
 muellionaer=(weg("G1 W1 L5 G2"), (93,942)), schlierenstein=(weg("W2 X1 X2 R5"), (687,936)),
 staubdrache=(weg("L5 P3 P4 Q L6"), (322,1096)), unordnung=(weg("P4 R5 R6 Q"), (534,1096)), laubhart=(insel(94,192,76,72,"l"), (94,178)),
 giersch=(insel(688,204,74,72,"gg"), (690,190)), pollenkoenigin=(insel(92,1146,76,68,"po"), (92,1134)))
# Andere Form, wenn ein Raum fehlt: Der Nachbar bekommt den Platz, und ohne Keller wird aus dem Fragezeichen eine Insel
ANDERS = dict(
 schnarchula={"kind": (weg("M1 M2 Rb R2 N2 N1"), (468,470)), "bad2": (weg("Lb M1 M2 N2 N1 L2"), (318,470)), "bad2+kind": (weg("Lb M1 M2 Rb R2 N2 N1 L2"), (392,470))},
 kalkulus={"buero": (weg("L2 N1 N2 P2 P1 L3"), (318,684))}, unordnung={"keller": (insel(390,1138,92,70,"u"), (390,1126))})
FLACHDACH = weg("F1 S1 S2 S3 S4 F2 Rb M2 M1 Lb")
WAPPEN = dict(filterhexe="castle", sockenhydra="clothesline", fettfleck="cooking-pot", muellionaer="city-car", staubdrache="stone-tower", laubhart="oak", giersch="shiny-apple", kalkulus="castle", pollenkoenigin="bee", nadelgeist="house", schnarchula="pillow", kuddelmuddel="sand-castle", schlierenstein="window", latschone="slippers", stapelius="desk", abflussnixe="bathtub", unordnung="crown")
STEMPEL = ("pine-tree", "oak", "dead-wood", "peaks")

def deko(n, form, mitte):
    im = Image.new("L", (780, 1300)); ImageDraw.Draw(im).polygon(form, fill=255)
    g, da, (cx, cy) = random.Random(n + 3), [], mitte
    for _ in range(1200):
        x, y = g.uniform(40, 740), g.uniform(100, 1230)
        if all(0 <= x+a < 780 and im.getpixel((int(x+a), int(y+b))) for a, b in ((-21,-18),(21,-18),(-21,18),(21,18))) and not (abs(x-cx) < 90 and -62 < y-cy < 80) and all(math.dist((x, y), d) > 34 for d in da): da.append((x, y))
    # [x, y, Größe, befreit, besetzt]
    return [[round(x), round(y), round(g.uniform(26, 34)), g.choice((0, 1, 0)), g.choice((2, 3, 3))] for x, y in sorted(da, key=lambda d: d[1])]

def relief():
    """Felsige Oberfläche als halbdurchsichtige Kachel: Schatten schwarz, Licht weiß."""
    r, b, h = np.random.default_rng(4), 390, 645
    n = sum(cv2.resize(r.random((h//z+2, b//z+2)).astype("float32"), (b, h), interpolation=cv2.INTER_CUBIC) * z for z in (26, 13, 7, 4))
    gx, gy = cv2.Sobel(n, cv2.CV_32F, 1, 0), cv2.Sobel(n, cv2.CV_32F, 0, 1)
    l = (gx + gy); l = np.clip(l / (3 * l.std()), -1, 1)
    bild = np.zeros((h, b, 4), "uint8"); bild[..., :3] = np.where(l[..., None] > 0, 255, 0); bild[..., 3] = np.where(l > 0, l * 62, -l * 125)
    bild[..., 3] = bild[..., 3] // 10 * 10  # wenige Stufen halten die Datei klein
    ok, d = cv2.imencode(".webp", bild, [cv2.IMWRITE_WEBP_QUALITY, 35]); return "data:image/webp;base64," + base64.b64encode(d).decode()

if __name__ == "__main__":
    icons = json.load(open(sys.argv[1]))["icons"]; assert set(FORM) == set(LAND) == set(WAPPEN)
    pfad = lambda f: "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in f) + "Z"
    klein = ("laubhart", "giersch", "pollenkoenigin", "muellionaer", "schlierenstein")
    laender = []
    for n, (k, (f, m)) in enumerate(FORM.items()):
        land = dict(id=k, name=LAND[k][0].replace("|", ""), raum=LAND[k][1], bereich=LAND[k][2], zimmer=BRAUCHT.get(k), x=m[0], y=m[1], w=WAPPEN[k], k=int(k in klein), b=list(BAUTEN[k][:2]) if k in BAUTEN else None, p=pfad(f), d=[] if k == "unordnung" else deko(n, f, m))
        if "|" in LAND[k][0]: land["zeilen"] = [LAND[k][0].split("|")[0] + "-", LAND[k][0].split("|")[1]]
        if k in ANDERS: land["anders"] = {fehlt: dict(p=pfad(f2), x=m2[0], y=m2[1], d=[] if k == "unordnung" else deko(n, f2, m2)) for fehlt, (f2, m2) in ANDERS[k].items()}
        laender.append(land)
    aus = dict(laender=laender, flach=pfad(FLACHDACH), stempel=[icons[s]["body"] for s in STEMPEL], relief=relief())
    ziel = pathlib.Path(__file__).parent.parent / "app/src/main/assets/karte.js"
    ziel.write_text("/* Erzeugt von tools/karte_haus.py */\nconst KARTE=" + json.dumps(aus, ensure_ascii=False, separators=(",", ":")) + ";\n"); print(ziel.stat().st_size // 1024, "KB")
