# EasyCad (English version)

Single Autodesk Fusion add-in with the CAD tools of Robotech FTC 26914. It adds an **EasyCad** button (with the team logo) to the **Solid** tab. Click it and a window lists the tools; choose one and it opens directly. **Windows only.**

## Install

1. Close Fusion.
2. Copy this whole **EasyCad** folder to `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\` (the result must be `...\AddIns\EasyCad\EasyCad.py`).
3. Open Fusion and a design. **Utilities → Scripts and Add-Ins** (`Shift+S`) → **Add-Ins** tab → select **EasyCad** → **Run** (tick **Run on Startup** to always load it).
4. On the **Solid** tab, click **EasyCad** and choose the tool.

Do not rename the folder or the `EasyCad.py` and `EasyCad.manifest` files. Install only one language version at a time. Full guide: https://github.com/robotechftc-dotcom/EasyCad

## Duplicate panels

If you installed the separate FusionKit tools before, stop each one under **Add-Ins** and untick **Run on Startup**. Only EasyCad should stay active.

## Quick test (first install)

This add-in was assembled and simulated outside Fusion, but not yet opened in a real Fusion session. Check each button:

- [ ] Spur Gear: generate a 20-tooth gear with thickness and bore.
- [ ] Herringbone Gear: generate a normal and a mirrored gear.
- [ ] Bevel Gear: generate the default pair (15 and 30 teeth).
- [ ] Worm Gear: generate "Wheel Only" and then "Assembly".
- [ ] Timing Pulley: generate a 5GT pulley with 20 teeth.
- [ ] Lightening Lattice: select a flat face and generate "Closed Sketch Only".

If a button fails to load, Fusion shows a warning with the reason and the other tools keep working.

## Change the logo

Put the logo file (PNG with transparent background) in the folder and run, with Python 3 and Pillow installed: `python make_icons.py my_logo.png`. Then restart the add-in in Fusion.

Note: the README files inside `tools/worm` and `tools/pulley` are in Portuguese.
