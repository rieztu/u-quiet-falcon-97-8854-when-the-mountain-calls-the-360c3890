"""Entry for u-quiet-falcon-97-8854-when-the-mountain-calls-the-360c3890 (make.fun program/v1).

When the Mountain Calls — an original ASCII roguelike in game/index.html
(one self-contained file, no network, no dependencies).

Running this program hands the entry in: it copies game/ and screenshots/
to the output directory ($OUTPUT_DIR or /output) and writes entry.txt
with a summary plus a seeded ASCII board of the nine regions, then prints
that same text. Deterministic: no network, no clock; the board is derived
from a fixed seed by the same hash the game uses.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = "falcon97"

REGIONS = [
    "Trailhead Pines", "Goat Steps", "Mist Hollow",
    "Frozen Tarn", "Windscar Ridge", "Ember Scree",
    "The Dark Gallery", "Howling Col", "Summit Shrine",
]
QUESTS = ["Recover the Sun Relic", "Break the summit curse", "Drive off the Beast"]


def hash_seed(text):
    """FNV-1a, identical to hashSeed() in game/index.html."""
    h = 2166136261
    for ch in text:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def rng(seed_text):
    """mulberry32, identical to rngFrom() in game/index.html."""
    a = hash_seed(seed_text) or 1

    def nxt():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    return nxt


def seed_board(seed):
    """The nine-region map for a seed, exactly as the game deals it."""
    r = rng(seed)
    quest = QUESTS[int(r() * len(QUESTS))]
    target = [5, 7, 8, 8][int(r() * 4)]
    lines = [
        "WHEN THE MOUNTAIN CALLS — an ASCII roguelike",
        f"seed {seed!r} · quest: {quest}, then return to the trailhead shrine",
        "",
        "        /\\",
        "       /  \\      /\\",
        "      / /\\ \\    /  \\    /\\",
        "     / /  \\ \\  / /\\ \\  /  \\",
        "    /_/    \\_\\/_/  \\_\\/____\\",
        "",
        "  the nine regions (@ start, ◆ quest, > trails between regions):",
        "",
    ]
    for row in range(3):
        cells = []
        for col in range(3):
            idx = row * 3 + col
            mark = "@" if idx == 0 else ("◆" if idx == target else "·")
            cells.append(f"{mark} {idx + 1}. {REGIONS[idx]:<17}")
        lines.append("  " + " > ".join(cells))
        if row < 2:
            lines.append("        v                     v                     v")
    lines += [
        "",
        "  Play: open game/index.html in a desktop browser.",
        "  Move with arrow keys / WASD / hjkl, bump enemies to fight,",
        "  read cairns (!) — their clues never lie. Carry at most 4",
        "  pieces of gear; each opens a hazard and costs something.",
        "  The trail changes behind you. Death ends the run.",
        f"  Same mountain every time: game/index.html?seed={seed}",
    ]
    return "\n".join(lines) + "\n"


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in ("game", "screenshots"):
        src = os.path.join(HERE, name)
        if os.path.isdir(src):
            dst = os.path.join(out_dir, name)
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
    text = seed_board(SEED)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text, end="")


if __name__ == "__main__":
    main()
