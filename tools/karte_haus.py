"""Zeichnet die Landkarte des Hauses und schreibt app/src/main/assets/karte.js.

Aufruf: python3 tools/karte_haus.py game-icons/icons.json (braucht Pillow, numpy und OpenCV; nur nötig, wenn sich die Karte ändert)
"""
import base64, json, math, pathlib, random, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
from bau import BAUTEN
from lexikon import LAND

V = dict(A=(390,92),C1=(520,212),C2=(518,128),C3=(584,128),C4=(586,276),L1=(62,372),Lb=(124,386),R1=(718,372),Rb=(656,386),M1=(300,380),M2=(484,376),
 L2=(120,590),N1=(330,584),N2=(476,592),R2=(664,588),L3=(116,800),P1=(282,806),P2=(530,800),R3=(668,804),L4=(150,1000),Q=(500,1012),R4=(636,994))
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
 filterhexe=(weg("A C1 C2 C3 C4 R1 Rb M2 M1 Lb L1"), (386,262), ""), kalkulus=(weg("Lb M1 N1 L2"), (216,470), "castle"),
 pollenkoenigin=(weg("M1 M2 N2 N1"), (402,470), "flower-pot"), sockenhydra=(weg("M2 Rb R2 N2"), (570,470), ""),
 fettfleck=(weg("L2 N1 P1 L3"), (208,684), ""), nadelgeist=(weg("N1 N2 P2 P1"), (396,684), "house"),
 muellionaer=(weg("N2 R2 R3 P2"), (590,684), ""), staubdrache=(weg("L3 P1 P2 Q L4"), (318,886), "stone-tower"),
 unordnung=(weg("P2 R3 R4 Q"), (584,890), "crown"), laubhart=(insel(112,196,84,74,"l"), (112,180), ""), giersch=(insel(686,208,72,70,"gg"), (688,192), ""))
WAPPEN = dict(filterhexe="stone-tower", sockenhydra="clothesline", fettfleck="cooking-pot", muellionaer="city-car", staubdrache="stone-tower", laubhart="oak", giersch="shiny-apple", kalkulus="castle", pollenkoenigin="person-in-bed", nadelgeist="house", unordnung="crown")
STEMPEL = ("pine-tree", "oak", "dead-wood", "peaks")

def deko(n, form, mitte):
    im = Image.new("L", (780, 1080)); ImageDraw.Draw(im).polygon(form, fill=255)
    g, da, (cx, cy) = random.Random(n + 3), [], mitte
    for _ in range(900):
        x, y = g.uniform(40, 740), g.uniform(100, 1010)
        if all(0 <= x+a < 780 and im.getpixel((int(x+a), int(y+b))) for a, b in ((-21,-18),(21,-18),(-21,18),(21,18))) and not (abs(x-cx) < 90 and -62 < y-cy < 80) and all(math.dist((x, y), d) > 34 for d in da): da.append((x, y))
    # [x, y, Größe, befreit, besetzt]
    return [[round(x), round(y), round(g.uniform(26, 34)), g.choice((0, 1, 0)), g.choice((2, 3, 3))] for x, y in sorted(da, key=lambda d: d[1])]

def relief():
    """Felsige Oberfläche als halbdurchsichtige Kachel: Schatten schwarz, Licht weiß."""
    r, b, h = np.random.default_rng(4), 390, 540
    n = sum(cv2.resize(r.random((h//z+2, b//z+2)).astype("float32"), (b, h), interpolation=cv2.INTER_CUBIC) * z for z in (26, 13, 7, 4))
    gx, gy = cv2.Sobel(n, cv2.CV_32F, 1, 0), cv2.Sobel(n, cv2.CV_32F, 0, 1)
    l = (gx + gy); l = np.clip(l / (3 * l.std()), -1, 1)
    bild = np.zeros((h, b, 4), "uint8"); bild[..., :3] = np.where(l[..., None] > 0, 255, 0); bild[..., 3] = np.where(l > 0, l * 62, -l * 125)
    bild[..., 3] = bild[..., 3] // 10 * 10  # wenige Stufen halten die Datei klein
    ok, d = cv2.imencode(".webp", bild, [cv2.IMWRITE_WEBP_QUALITY, 35]); return "data:image/webp;base64," + base64.b64encode(d).decode()

if __name__ == "__main__":
    icons = json.load(open(sys.argv[1]))["icons"]; assert set(FORM) == set(LAND) == set(WAPPEN)
    laender = [dict(id=k, name=LAND[k][0], raum=LAND[k][1], bereich=LAND[k][2], x=m[0], y=m[1], w=WAPPEN[k], k=int(k in ("laubhart", "giersch")), b=list(BAUTEN[k][:2]) if k in BAUTEN else None, p="M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in f) + "Z", d=[] if k == "unordnung" else deko(n, f, m)) for n, (k, (f, m, _)) in enumerate(FORM.items())]
    aus = dict(laender=laender, stempel=[icons[s]["body"] for s in STEMPEL], relief=relief())
    ziel = pathlib.Path(__file__).parent.parent / "app/src/main/assets/karte.js"
    ziel.write_text("/* Erzeugt von tools/karte_haus.py */\nconst KARTE=" + json.dumps(aus, ensure_ascii=False, separators=(",", ":")) + ";\n"); print(ziel.stat().st_size // 1024, "KB")
