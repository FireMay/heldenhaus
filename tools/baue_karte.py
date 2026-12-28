import json, pathlib, sys
r = pathlib.Path(__file__).parent.parent
src = (r / "karte/zuhause-heldenhaus.src.js").read_text()
sym = json.loads((r / "app/src/main/assets/symbole.js").read_text().split("window.SYMBOLE=")[1].rstrip(";\n"))
out = src.replace("__DRACHE__", json.dumps(sym["spiked-dragon-head"]))
(r / "karte/zuhause-heldenhaus.js").write_text(out); print(len(out))
# Landkarte: nimmt die Zeichenroutinen der App und liefert sie mit der Integration aus
land = (r / "app/src/main/assets/land.js").read_text()
land = land[land.index("/* Räume dieses Hauses."):land.index("function kartenblick")]
karte = (r / "app/src/main/assets/karte.js").read_text().split("\n", 1)[1].strip()
lex = json.loads((r / "custom_components/heldenhaus/lexikon.json").read_text())
laender = json.loads(karte[karte.index("=") + 1:].rstrip(";"))["laender"]
import re
fratzen = re.search(r"const FRATZEN=(\[.*?\])", (r / "app/src/main/assets/feudel.js").read_text())[1].replace("'", '"')
namen = {b["icon"] for b in lex["bosse"]} | {l["w"] for l in laender} | {l["b"][1] for l in laender if l["b"]} | {"spoon"} | set(json.loads(fratzen)) | {"flying-flag", "compass", "sea-serpent", "sailboat"}
out = (r / "karte/heldenhaus-landkarte.src.js").read_text()
for a, b in (("__SYMBOLE__", json.dumps({n: sym[n] for n in sorted(namen)})), ("__KARTE__", karte), ("__LAND__", land)):
    assert out.count(a) == 1, a
    out = out.replace(a, b)
ziel = r / "custom_components/heldenhaus/www/heldenhaus-landkarte.js"; ziel.parent.mkdir(exist_ok=True); ziel.write_text(out); print(len(out))
