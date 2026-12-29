"""Check the mod against a local CK3 game directory without running CK3."""

import argparse
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOW = Path("gui/window_character.gui")
RANKS = ["barony", "county", "duchy", "kingdom", "empire", "hegemony"]


def read(path):
    return path.read_text(encoding="utf-8-sig")


def check(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected!r}, found {actual!r}")


def character_window(source):
    # Only accept an empty expand_button immediately after the Parents header.
    pattern = re.compile(
        rb'^[ \t]*blockoverride[ \t]+"header_text"\s*\{\s*text\s*=\s*"PARENTS"\s*\}'
        rb'[ \t]*(?P<nl>\r?\n)\s*?^(?P<indent>[ \t]*)blockoverride[ \t]+"expand_button"[ \t]*'
        rb'(?P<slot>\{[ \t]*\})[ \t]*\r?$',
        re.MULTILINE,
    )
    matches = list(pattern.finditer(source))
    check("Inspect PARENTS / expand_button in the base window (matches)", len(matches), 1)
    match = matches[0]
    insertion = (match["nl"] + match["indent"]).join([
        b"{",
        b"\tancestors_tree_open_button = {",
        b"\t\tparentanchor = right",
        b"\t}",
        b"}",
    ])
    start, end = match.span("slot")
    return source[:start] + insertion + source[end:]


def check_ranks(game, gui):
    tiers = read(game / "common/script_values/00_title_tiers_values.txt")
    values = re.findall(r"^tier_(\w+)\s*=\s*(\d+)\b", tiers, re.M)
    check("CK3 title tiers", sorted(values, key=lambda pair: int(pair[1])),
          [(name, str(i)) for i, name in enumerate(["unlanded"] + RANKS)])

    effects = read(ROOT / "common/scripted_effects/ancestors_tree_effects.txt")
    flags = re.findall(r"name\s*=\s*ancestors_tree_title_tiers\s+target\s*=\s*flag:(\w+)", effects)
    check("Dropdown flags", flags, RANKS)
    options = re.findall(
        r'blockoverride "rank"\s*\{\s*text = "(\w+)"\s+onclick = "\[GetScriptedGui\('
        r"'ancestors_tree_select_tier_(\w+)'", gui)
    check("Dropdown labels and actions", options, [(r, r) for r in RANKS])

    actions = read(ROOT / "common/scripted_guis/ancestors_tree_guis.txt")
    handlers = re.findall(
        r"^ancestors_tree_select_tier_(\w+)\s*=\s*\{[^{}]*effect\s*=\s*\{\s*"
        r"ancestors_tree_set_minimum_title_tier_effect\s*=\s*\{\s*TIER\s*=\s*tier_(\w+)",
        actions, re.M)
    check("Rank handlers", sorted(handlers), sorted(options))
    macros = read(ROOT / "data_binding/ancestors_tree_macros.txt")
    thresholds = re.findall(r"LessThan_CFixedPoint\( TIER, '\(CFixedPoint\)(\d+)'", macros)
    check("Stroke thresholds", thresholds, [str(RANKS.index(r) + 1)
                                            for r in ("county", "kingdom", "empire")])


def check_layout(gui):
    # Evaluate only the simple arithmetic used by this mod's layout values.
    script = read(ROOT / "common/script_values/ancestors_tree_layout.txt")
    values = {}
    for name, expr in re.findall(r"^ancestors_tree_(\w+)\s*=\s*(\d+|\{[^}]*\})", script, re.M):
        if expr.isdigit():
            values[name] = int(expr)
            continue
        total = 0
        for line in expr[1:-1].strip().splitlines():
            op, _, operand = line.split()
            n = int(operand) if operand.isdigit() else values[operand.removeprefix("ancestors_tree_")]
            if op == "value":
                total = n
            elif op == "add":
                total += n
            elif op == "divide":
                total /= n
            else:
                raise ValueError(f"Unsupported layout operation: {op}")
        values[name] = total

    width, height = values["card_width"], values["card_height"]
    check("Column spacing", values["column_step"], width + values["column_gap"])
    check("Row spacing", values["row_step"], height + values["row_gap"])
    card, link = gui.split("type ancestors_tree_link =", 1)
    size = re.findall(r"size\s*=\s*\{\s*(\d+)\s+(\d+)\s*\}\s*widgetanchor\s*=\s*top\|hcenter", card)
    check("Top-centered card size", size, [(str(width), str(height))])
    link = link.split("type ancestors_tree_title_tier_option =", 1)[0]
    bounds, upper, elbow, lower = link.split("using = AncestorsTreeStroke")

    def numbers(section, field):
        lines = re.findall(rf'^\s*{field}\s*=\s*"(.+)"', section, re.M)
        check(f"Number of {field} bindings per link component", len(lines), 1)
        return [float(v) for v in re.findall(r"'\((?:CFixedPoint|float)\)([\d.-]+)'", lines[0])]

    pad, half = values["link_padding"], values["link_half"]
    inset, = numbers(upper, "position")
    middle = inset + values["row_gap"] / 2
    check("Vertical stroke overlap", half, values["row_gap"] / 2 + 1)
    check("Link bounds", numbers(bounds, "size"), [2 * pad, middle - 1 + inset])
    check("Link origin", numbers(bounds, "position"), [height - inset])
    check("Upper stroke length", numbers(upper, "size"), [half])
    check("Elbow center", numbers(elbow, "position"), [pad, 2, middle])
    check("Lower stroke start", numbers(lower, "position"), [middle - 1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, default=os.getenv("CK3_GAME"),
                        help="CK3 game directory (defaults to CK3_GAME)")
    parser.add_argument("--write-window", action="store_true",
                        help="replace the mod's character window from the installed game")
    args = parser.parse_args()
    if not args.game:
        parser.error("provide --game or set CK3_GAME")
    try:
        gui = read(ROOT / "gui/ancestors_tree_window.gui")
        check_ranks(args.game, gui)
        check_layout(gui)
        expected = character_window((args.game / WINDOW).read_bytes())
        target = ROOT / WINDOW
        if args.write_window:
            target.write_bytes(expected)
        if target.read_bytes() != expected:
            raise ValueError(f"{WINDOW} differs from the patched base file. Review the game version "
                             "and local edits before using --write-window.")
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print("OK: title tiers, layout and character window")


if __name__ == "__main__":
    main()
