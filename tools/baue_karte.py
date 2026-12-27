import json, pathlib, sys
r = pathlib.Path(__file__).parent.parent
src = (r / "karte/zuhause-heldenhaus.src.js").read_text()
sym = json.loads((r / "app/src/main/assets/symbole.js").read_text().split("window.SYMBOLE=")[1].rstrip(";\n"))
out = src.replace("__DRACHE__", json.dumps(sym["spiked-dragon-head"]))
(r / "karte/zuhause-heldenhaus.js").write_text(out); print(len(out))
