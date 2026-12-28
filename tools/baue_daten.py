"""Erzeugt startpaket.json (Integration) und symbole.json (App)."""
import json, pathlib, sys
root = pathlib.Path(__file__).parent.parent
icons = json.load(open(sys.argv[1]))["icons"]
items = []
for line in (root / "tools/startpaket.txt").read_text().splitlines():
    if not line or line.startswith("#"):
        continue
    f = line.split("|")
    f += [""] * (14 - len(f))
    assert len(f) == 14, (len(f), line)
    items.append({"id": f[0], "area": f[1], "name": f[2], "icon": f[3], "points": int(f[4]), "mode": f[5],
                  "every": int(f[6]), "weekday": int(f[7]) if f[7] else None, "jokes": f[8:11], "cheer": f[11], "zimmer": f[12] or None, "team": f[13] == "team"})
assert len(items) == len({i["id"] for i in items}) == 57, len(items)
extra = """spiked-dragon-head black-knight-helm elf-helmet visored-helm viking-head barbarian witch-face warlock-hood cowled
tied-scroll open-book cog crown two-coins sleepy night-sleep crossed-swords checked-shield padlock plain-circle
broom scroll-quill hammer-nails key screwdriver paint-brush dog-bowl cat baby-bottle toolbox gardening-shears light-bulb smartphone
sparkles laurels flame stopwatch person-in-bed backward-time cancel check-mark house""".split()
sys.path.insert(0, str(root / "tools"))
import handbuch
import lexikon
extra += """ogre minotaur cyclops goblin octopus beast-eye rock-golem troll imp gargoyle slime shambling-mound paint-roller brick-wall ladder bat ghost vampire-dracula sea-serpent spider-alt carnivorous-plant envelope locked-chest book-cover open-treasure-chest""".split()
extra += ["spoon", "splash", "shaking-hands", "window", "bee", "pillow", "desk", "bathtub", "slippers", "sand-castle", "coins-pile", "brick-pile", *(b[1] for b in __import__("bau").BAUTEN.values()), *(i for a in __import__("bau").ANGRIFFE.values() for i in a[1])]
extra += [k[2] for k in handbuch.K] + ["magic-broom", "compass", "sea-serpent", "sailboat", "flying-flag", "stone-tower", "clothesline", "cooking-pot", "city-car", "oak", "shiny-apple", "castle", "house", "person-in-bed", "crown"]
extra += ["life-buoy", "price-tag", "radar-sweep", "ring", *lexikon.main()]
missing = [n for n in {*(i["icon"] for i in items), *extra} if n not in icons]
assert not missing, missing
(root / "custom_components/heldenhaus/startpaket.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
app = root / "app/src/main/assets"
app.mkdir(parents=True, exist_ok=True)
names = sorted({*(i["icon"] for i in items), *extra} - set(missing))
(app / "symbole.js").write_text("// Symbole: game-icons.net, CC BY 3.0\nwindow.SYMBOLE=" + json.dumps({n: icons[n]["body"] for n in names}) + ";\n")
handbuch.main(json.loads((root / "app/src/main/assets/symbole.js").read_text().split("window.SYMBOLE=")[1].rstrip(";\n")))
