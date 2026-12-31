"""Version, design standard and real builds of every model. This is the only place where these facts are written down.
The covers read them from here. After a change: run `python3 versions.py` to write MODELS.md, then run the script of the model."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STANDARDS = {
    1: "First models, made before there were rules.",
    2: "Printed paper only, plus string, toothpicks or clay if needed. One type of paper, with one clear weight. Every part drawn as often as it is needed. Pages well filled.",
    3: "The lessons from the first real builds: moving joints that lock instead of caps glued on the ends of tubes, wings and fins fixed inside the body, a drawn place for every part, no tape.",
    4: "A neutral name, and an \"inspired by\" line if the model is based on something real.",
}
# folder: (name, version, standard, version that was really built (0 = none), what is missing for the newest standard)
MODELS = {
    "for-children/moving-robot": ("Pip the Robot", 2, 4, 1, ""),
    "for-children/little-helicopter": ("Zip the Helicopter", 1, 4, 0, ""),
    "for-children/fire-engine": ("Fire Engine", 2, 4, 1, ""),
    "for-children/little-red-bus": ("Little Red Bus", 1, 4, 0, ""),
    "for-children/police-car": ("Police Car", 2, 4, 0, ""),
    "for-children/ambulance": ("Ambulance", 2, 4, 0, ""),
    "for-children/rolling-car": ("Minty Roller (car)", 2, 4, 0, ""),
    "for-children/fighter-jet": ("Orange Comet Jet", 2, 4, 0, ""),
    "for-children/sailing-boat": ("Sunny Gull (sailing boat)", 2, 4, 0, ""),
    "for-children/santa-sledge": ("Santa's Starlight Sledge", 3, 4, 2, ""),
    "for-children/christmas-plane": ("Santa's Red-Nose Plane", 2, 4, 0, ""),
    "for-children/snow-cube": ("Snowy Star Cube", 2, 4, 0, ""),
    "for-children/winter-castle": ("Frostberry Castle", 2, 4, 0, ""),
    "for-children/ice-palace": ("Moonglow Crystal Palace", 2, 4, 0, ""),
    "for-children/ice-palace-blue": ("Blue Moon Ice Palace", 2, 4, 0, ""),
    "for-children/little-iron-tower": ("Little Iron Tower", 1, 4, 0, ""),
    "for-children/little-triumphal-arch": ("Little Triumphal Arch", 1, 4, 0, ""),
    "for-children/masks/butterfly-mask": ("Pink Butterfly Mask", 1, 4, 0, ""),
    "for-children/masks/robot-mask": ("Beep the Robot Mask", 1, 4, 0, ""),
    "for-adults/iron-tower": ("Great Iron Tower", 1, 4, 0, ""),
    "for-adults/triumphal-arch": ("Grand Triumphal Arch", 1, 4, 0, ""),
    "for-adults/earth-and-moon": ("Earth and Moon", 1, 4, 0, ""),
    "for-adults/big-earth-and-moon": ("Big Earth and Moon", 1, 4, 0, ""),
    "for-adults/road-bike": ("Road Bike", 1, 4, 0, ""),
    "for-adults/triathlon-bike": ("Triathlon Bike", 1, 4, 0, ""),
    "for-adults/classic-double-decker": ("Classic Double-Decker", 1, 4, 0, ""),
    "for-adults/ladder-truck": ("Ladder Truck", 2, 4, 0, ""),
    "for-adults/electric-crossover": ("Electric Crossover", 3, 4, 0, ""),
    "for-adults/christmas-crossover": ("Christmas Crossover", 1, 4, 0, ""),
    "for-adults/mining-truck": ("Giant Mining Truck", 2, 4, 0, ""),
    "for-adults/wedge-pickup": ("Wedge Pickup", 3, 4, 0, ""),
    "for-adults/red-supercar": ("Red Supercar", 2, 4, 0, ""),
    "for-adults/yellow-supercar": ("Yellow Supercar", 1, 2, 0, "axles, frames and mirrors are only glued on, without flaps that lock"),
    "for-adults/attack-helicopter": ("Attack Helicopter", 1, 4, 0, ""),
    "for-adults/deep-sea-robot": ("Nauta (deep-sea robot)", 1, 4, 0, ""),
    "for-adults/tricolour-robot": ("Tricolour Robot (not shared)", 1, 2, 0, "the caps are only glued on the ends of the pegs"),
    "for-adults/swing-wing-jet": ("Swing-Wing Jet", 1, 1, 0, "grey board inside; the last page must be printed 4 times; half-empty pages; fins only glued on the surface"),
    "for-adults/long-wing-glider": ("Long-Wing Glider", 3, 4, 1, ""),
    "for-adults/twin-tail-glider": ("Twin-Tail Glider", 1, 4, 0, ""),
    "for-adults/jumbo-glider": ("Jumbo Glider", 1, 4, 0, ""),
    "for-adults/double-deck-glider": ("Double-Deck Glider", 2, 4, 1, ""),
    "for-adults/santa-double-deck-glider": ("Santa's Double-Deck Glider", 2, 4, 0, ""),
}

def cover_line(folder):
    """the small line on the cover of the model in this folder"""
    _, version, standard, _, _ = MODELS[Path(folder).resolve().relative_to(ROOT).as_posix()]
    return f"Version {version}, design standard {standard}"

def write():
    new = max(STANDARDS)
    have = {p.parent.relative_to(ROOT).as_posix() for g in ("for-*/*/make_*.py", "for-*/masks/*/make_*.py") for p in ROOT.glob(g)}
    assert have <= set(MODELS), ("not in versions.py:", have-set(MODELS))
    for k, (name, v, s, built, missing) in MODELS.items():
        assert s in STANDARDS and 0 <= built <= v and bool(missing) == (s < new), (k, "check the numbers")
    L = ["# Models: versions and design standards", "", "This page is written by `versions.py`. Change the facts there, not here.", "",
         "- **Version**: goes up when the parts or the building steps of a model change.",
         "- **Design standard**: the highest number of which the model follows all the rules, including those of the lower numbers. Rules that don't fit a model, such as joints on a cube, don't count.",
         "- **Really built**: the version that someone has built on paper. A high standard is no proof that a model works; a real build is.", "",
         "## Design standards", "", "| Standard | What it adds |", "|---|---|"]
    L += [f"| {n} | {t} |" for n, t in STANDARDS.items()]
    for d, h in (("for-children", "For children"), ("for-adults", "For adults")):
        L += ["", f"## {h}", "", "| Model | Version | Standard | Really built | Missing for standard "+str(new)+" |", "|---|---|---|---|---|"]
        for k, (name, v, s, built, missing) in MODELS.items():
            if k.startswith(d+"/"): L.append(f"| {name} | {v} | {s} | {'no' if not built else 'yes' if built == v else f'only version {built}'} | {missing or '-'} |")
    (ROOT/"MODELS.md").write_text("\n".join(L)+"\n"); print(len(MODELS), "models written to MODELS.md")

if __name__ == "__main__": write()
