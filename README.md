# Ancestors Tree

[Subscribe on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3863926801)

## Description

How far back can you trace your ruler's family? Ancestors Tree adds an interactive family tree to Crusader Kings III. Open it from the Parents section of any character's Family tab to follow both sides of their ancestry, from their parents and grandparents to the oldest ancestors the game knows about.

## Features

- Open an upward ancestor tree for any character from Family → Parents.
- Start with up to three generations and reveal one more at a time.
- Drag to pan, scroll to zoom, use Recenter to return to the starting character, or click a portrait to open that character.
- Use Refresh to update titles and links without resetting the camera or losing generations. Reopen the tree to pick up changes in parentage.
- Loading a save restores an open tree. Switching characters closes the previous player’s tree.
- Mark repeated ancestors, expand their parents at the first occurrence only, and optionally hide the repeats.
- Filter by current titles for living ancestors and titles at death for deceased ancestors.
- Keep the selected character and connections through hidden ancestors visible when filtering.
- Set a minimum rank from barony through hegemony.
- Highlight links within the selected character's dynasty in amber and house in orange. Links involving lowborn characters are gray.
- Thicken the path from a titled ancestor to the selected character based on the highest rank visible in that branch.

## Compatibility

The mod replaces the character window file. Mods that also replace this file may cause conflicts.

## Languages

English, French, German, Japanese, Korean, Polish, Russian, Simplified Chinese, and Spanish.

## Checking a game update

Run the checks from the repository root with Python 3.9 or newer. Point `CK3_GAME` at the installed game's `game` directory, or pass that path with `--game`.

```sh
export CK3_GAME="/path/to/Crusader Kings III/game"
python3 tools/check_mod.py
```

The check compares the shipped character window with the base window plus the Parents button. It also checks the rank menu, scripted actions, stroke thresholds and GUI dimensions against the layout values in `common/script_values/ancestors_tree_layout.txt`.

After a game update, review any local window edits first. The following command replaces the mod's entire window file. It stops if the base window has no unique empty button slot directly after the Parents header.

```sh
python3 tools/check_mod.py --write-window
git diff -- gui/window_character.gui
```
