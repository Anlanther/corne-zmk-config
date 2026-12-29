#!/usr/bin/env python3
"""Check README.md layer diagrams against config/eyelash_corne.keymap.

The README diagrams and the keymap are two renderings of the same 48-key map.
This script parses both and diffs them mechanically, so drift fails a build
instead of being caught by eye.

Usage: python3 scripts/check_layers.py
Exit status: 0 when everything matches, 1 when there is drift.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
KEYMAP = ROOT / "config" / "eyelash_corne.keymap"

# Keymap position of every cell, by diagram row (left half, right half).
# Stick keys (6, 19, 20, 21, 35) and blank cell 34 are not drawn in the grid.
ROW_POSITIONS = {
    0: ([0, 1, 2, 3, 4, 5], [7, 8, 9, 10, 11, 12]),
    1: ([13, 14, 15, 16, 17, 18], [22, 23, 24, 25, 26, 27]),
    2: ([28, 29, 30, 31, 32, 33], [36, 37, 38, 39, 40, 41]),
}

# Keycode -> the spelling the diagram uses. Compared case-insensitively.
SPELLING = {
    "TAB": "TAB",
    "CAPS": "Caps Lock",
    "GRAVE": "GRAVE",
    "SEMI": "SEMI",
    "SQT": "SQT",
    "COMMA": ",",
    "DOT": ".",
    "FSLH": "/",
    "SLASH": "/",
    "LSHFT": "Shift",
    "RSHFT": "Shift",
    "BSPC": "BKSP",
    "SPACE": "SPC",
    "RET": "ENT",
    "ESC": "ESC",
    "DEL": "DEL",
    "BSLH": "\\",
    "ENTER": "ENTER",
    "LPAR": "(",
    "RPAR": ")",
    "LBKT": "[",
    "RBKT": "]",
    "MINUS": "-",
    "EQUAL": "=",
    "UP": "UP",
    "DOWN": "DOWN",
    "LEFT": "LEFT",
    "RIGHT": "RIGHT",
    "F2": "F2",
    "F11": "Show Desktop",
    "MISSION_CONTROL": "Mission Control",
    "LAUNCHPAD": "Launchpad",
    "LG(SPACE)": "Spotlight",
    "LA(ESC)": "Opt+Esc",
    "LC(UP)": "Ctrl+Up",
    "C_PREV": "Prev",
    "C_PP": "Play",
    "C_NEXT": "Next",
    "LC(LG(LS(N4)))": "Cmd+Ctrl+Shift+4",
    "LG(LS(N3))": "Cmd+Shift+3",
    "LG(LS(N4))": "Cmd+Shift+4",
    "LG(LS(N5))": "Cmd+Shift+5",
    "N0": "0",
    "N1": "1",
    "N2": "2",
    "N3": "3",
    "N4": "4",
    "N5": "5",
    "N6": "6",
    "N7": "7",
    "N8": "8",
    "N9": "9",
    "OUT_USB": "USB",
    "OUT_BLE": "OBL",
    "BT_CLR": "BTC",
}
for _letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    SPELLING.setdefault(_letter, _letter)

# Modifier words that form the extra sub-row under the Base home row.
MODIFIER_WORDS = {"Shift", "Ctrl", "Alt", "Cmd"}


def parse_keymap(text):
    """Return {display-name: [binding tuple, ...]} in file order."""
    layers = {}
    for m in re.finditer(
        r'(\w+_layer)\s*\{\s*display-name = "(\w+)";(.*?)\};', text, re.S
    ):
        bindings = re.search(r"bindings = <(.*?)>;", m.group(3), re.S).group(1)
        tokens = bindings.split()
        out, current = [], None
        for token in tokens:
            if token.startswith("&"):
                if current is not None:
                    out.append(tuple(current))
                current = [token]
            else:
                current.append(token)
        if current is not None:
            out.append(tuple(current))
        layers[m.group(2)] = out
    return layers


def parse_diagram(body):
    """Return the grid rows as (left cells, right cells) for one layer."""
    block = re.search(r"```text\n(.*?)\n```", body, re.S).group(1)
    lines = block.split("\n")
    border = next(line for line in lines if line.startswith("+"))
    bounds = [i for i, ch in enumerate(border) if ch == "+"]
    left_cells = list(zip(bounds[:6], bounds[1:7]))
    right_cells = list(zip(bounds[7:], bounds[8:]))
    rows = []
    for line in lines:
        if not line.startswith("|"):
            continue
        left = [line[a + 1 : c].strip() for a, c in left_cells]
        right = [line[a + 1 : c].strip() for a, c in right_cells]
        rows.append((left, right))
    return rows


def strip_modifier_subrow(rows):
    """Drop the Base layer's hold-modifier sub-row, which is not a key row."""
    key_rows = []
    for left, right in rows:
        filled = [cell for cell in left + right if cell]
        is_modifier_row = (
            filled
            and all(cell in MODIFIER_WORDS for cell in filled)
            and key_rows
            and any(key_rows[-1][0] + key_rows[-1][1])
        )
        if is_modifier_row:
            continue
        key_rows.append((left, right))
    return key_rows


def spell(binding):
    """Render one keymap binding the way the diagram writes it."""
    behaviour = binding[0]
    if behaviour == "&trans":
        return ""
    if behaviour == "&none":
        return "(none)"
    if behaviour == "&kp":
        return SPELLING.get(binding[1], "??" + binding[1])
    if behaviour in ("&hm", "&hm_right"):
        return SPELLING.get(binding[2], "??" + binding[2])
    if behaviour in ("&thumb_lt", "&thumb_lt_own"):
        return SPELLING.get(binding[2], "??" + binding[2])
    if behaviour == "&out":
        return SPELLING.get(binding[1], "??" + binding[1])
    if behaviour == "&bt":
        if binding[1] == "BT_SEL":
            return "P" + str(int(binding[2]) + 1)
        return SPELLING.get(binding[1], "??" + binding[1])
    return "??" + str(binding)


def same(left, right):
    return left.lower() == right.lower()


def fit_right_row(cells, expected):
    """Align a right-half row of diagram cells with the 6 right-hand bindings.

    The right hand has 6 keys per row, but a diagram row can be drawn one cell
    wider (a phantom blank column). Drop the blank whose removal makes the row
    equal the bindings; return None when no removal does.
    """
    if len(cells) == len(expected):
        return cells
    if len(cells) == len(expected) + 1:
        for drop in range(len(cells)):
            if cells[drop] != "":
                continue
            candidate = cells[:drop] + cells[drop + 1 :]
            if all(same(c, e) for c, e in zip(candidate, expected)):
                return candidate
    return None


def report_problems(problems):
    for problem in problems:
        print("FAIL: " + problem)


def check_thumb_block(name, body, bindings):
    """Check the six thumb keys against the THUMB KEYS lines when one is drawn."""
    lines = [
        line
        for line in body.split("\n")
        if line.startswith("Left:") or line.startswith("Right:")
    ]
    if len(lines) != 2:
        return []
    problems = []
    for line, positions in zip(lines, ([42, 43, 44], [45, 46, 47])):
        cells = [cell.strip() for cell in line.split(":", 1)[1].split("|")]
        if len(cells) != 3:
            continue
        for position, cell in zip(positions, cells):
            tap = cell.split("(")[0].strip()
            got = spell(bindings[position])
            if not same(tap, got):
                problems.append(
                    f"{name} thumb position {position}: README={tap!r} keymap={got!r}"
                )
    return problems


def main():
    keymap_text = KEYMAP.read_text()
    readme_text = README.read_text()
    layers = parse_keymap(keymap_text)
    problems = []

    for display, bindings in layers.items():
        if len(bindings) != 48:
            problems.append(
                f"{display}: keymap has {len(bindings)} bindings, expected 48"
            )
        if not re.search(re.escape(display) + r"$", readme_text, re.M):
            problems.append(f"{display}: no matching README layer heading")

    blocks = re.findall(
        r"### Layer (\d+) — (\w+)\n(.*?)(?=\n### Layer |\n## |\Z)", readme_text, re.S
    )
    if not blocks:
        problems.append("README: no layer diagrams found")
    expected_names = list(layers)
    if [name for _, name, _ in blocks] != expected_names:
        problems.append(
            f"README layer order {[n for _, n, _ in blocks]} != keymap {expected_names}"
        )

    for index, name, body in blocks:
        if name not in layers:
            problems.append(f"README layer {name}: no matching keymap layer")
            continue
        if int(index) != expected_names.index(name):
            problems.append(f"README layer {name}: heading N={index} is out of order")
        bindings = layers[name]
        rows = strip_modifier_subrow(parse_diagram(body))
        if len(rows) != 3:
            problems.append(f"{name}: diagram has {len(rows)} key rows, expected 3")
            continue

        for row_index, (left, right) in enumerate(rows):
            left_positions, right_positions = ROW_POSITIONS[row_index]
            for position, cell in zip(left_positions, left):
                got = spell(bindings[position])
                if not same(cell, got):
                    problems.append(
                        f"{name} left position {position}: README={cell!r} keymap={got!r}"
                    )
            expected_right = [spell(bindings[p]) for p in right_positions]
            aligned = fit_right_row(right, expected_right)
            if aligned is None:
                problems.append(
                    f"{name} right row {row_index}: diagram cells {right} do not "
                    f"match keymap {expected_right}"
                )
                continue
            for position, cell in zip(right_positions, aligned):
                got = spell(bindings[position])
                if not same(cell, got):
                    problems.append(
                        f"{name} right position {position}: README={cell!r} keymap={got!r}"
                    )

        problems.extend(check_thumb_block(name, body, bindings))

    # Reachability: every non-default layer has a trigger, and every reference exists.
    known = set(range(len(expected_names)))
    reachable = set()
    for name, bindings in layers.items():
        for binding in bindings:
            if binding[0] in ("&thumb_lt", "&thumb_lt_own", "&mo", "&lt", "&tog"):
                if not re.fullmatch(r"\d+", binding[1] if len(binding) > 1 else ""):
                    continue
                target = int(binding[1])
                if target not in known:
                    problems.append(
                        f"{name}: binding {binding[0]} {target} targets a missing layer"
                    )
                else:
                    reachable.add(target)
    for target in sorted(known - {0}):
        if target not in reachable:
            problems.append(
                f"layer {target} ({expected_names[target]}): no binding reaches it"
            )

    print(f"layers: {', '.join(expected_names)}")
    for name, bindings in layers.items():
        print(f"  {name}: {len(bindings)}/48 bindings")
    if problems:
        report_problems(problems)
        print(f"FAILED: {len(problems)} problem(s)")
        return 1
    print("OK: README diagrams match config/eyelash_corne.keymap")
    return 0


if __name__ == "__main__":
    sys.exit(main())
