# EasyCad User Guide

🌐 [Português](guia-de-uso.md) · **English** · [Español](guia-de-uso.es.md)

All lengths are in **mm**. Parts are created at the **origin, on the XY plane**; then use **Move** to position them. Every dialog has a **Radii (mm)** box that updates while you type.

## How to open a tool

1. **Solid** tab → **EasyCad** button (Robotech logo).
2. Tick the tool in the list and click **Open**.
3. Fill in the fields and click **OK**.

## Spur Gear

| Field | What it is for |
| --- | --- |
| Module (m) | Tooth size. Two meshing gears need the same module |
| Teeth (z) | Number of teeth |
| Pressure Angle (α) | Default 20° |
| Profile Shift Coefficient (x) | Corrects small tooth counts (default 0) |
| Backlash (j) | Clearance so the gears mesh without jamming |
| Addendum Coef. (ha*) / Root Clearance (c*) | Tooth height above and below the pitch circle |
| Root Fillet (Rf) / Tip Fillet (Rt) | Roundings |
| Thickness | Gear width (0 creates only the sketch) |
| Center Bore | No bore, Round (free diameter), Hexagonal 5 mm or Hexagonal 7 mm |

**Center distance** of a pair: `m × (z1 + z2) / 2`.

## Herringbone Gear

Same fields as the spur gear, plus:

- **Helix Angle (β):** tooth inclination (default 20°).
- **Mirrored (opposite hand):** reverses the helix direction.

To form a pair: create one normal gear and one **mirrored** gear with the same data. Then rotate one of them until the teeth mesh.

## Bevel Gear (90°)

Creates a meshed pinion and gear, axes at 90°.

- **Module**, **Pinion Teeth (z1)** and **Gear Teeth (z2)**.
- **Face Width (b):** must be smaller than the cone distance (Re), shown in the Radii box.
- **Pinion Bore** and **Gear Bore:** chosen separately, with the same bore options.

## Timing Pulley

1. **Basic** tab: choose **Profile Family** (GT, HTD or XL), **Size** and **Teeth**.
2. Set **Thickness** (width of the toothed part), **Center Bore** and, if you want, tick **With flange on both sides**.
3. The **Groove**, **Output** and **Results** tabs have fine adjustments and a calculation summary.

Flange: 1.5 mm thick on each side, outer Ø of the pulley + 4 mm, with a 1.3 mm inner chamfer. The flange is added **outside** the thickness you enter.

**XL** profile: 5.08 mm pitch, trapezoidal groove. Dimensions are nominal reference values; check them against your belt's drawing.

## Hexagonal bore

Hexagon of 5 or 7 mm **across flats**, pointing up, with a Ø0.8 mm circle on each vertex. The bore must fit inside the root of the part: the window warns you if it is too large.

## Worm Gear

Creates a cylindrical worm and a conjugate wheel using the GB/T 10085-2018 geometry.

1. Choose **Assembly** (worm + wheel with revolute joints), **Worm Only** or **Wheel Only**.
2. Choose ZA or ZN, the helix hand and the loft quality (Fast 5, Standard 7, High 9, Ultra 11 sections).
3. Enter module, worm starts (1, 2, 4 or 6 recommended), wheel teeth (at least 17) and diameter factor q (greater than 2.4).
4. Set the profile shift x2 or a specified center distance a, then review **Design Checks and Drive Parameters** before generating.

Example: `m = 2 mm`, `z1 = 1`, `z2 = 50`, `q = 18`, specified `a = 70 mm` gives `x2 = +1.0`, with a clearance warning to review.

## Lightening Lattice

Select a flat face, choose the generation mode and pattern, define the exclusion zones, check the preview and generate. The output can be a closed sketch only, or a sketch plus a through or depth cut.

## Common problems

| Symptom | What to do |
| --- | --- |
| EasyCad button does not appear | Make sure the add-in is running (Shift+S → Add-Ins) |
| Duplicate panel appears | Stop the old FusionKit tools and untick **Run on Startup** |
| "Bore too large" | Reduce the bore or increase teeth/module |
| Herringbone helix has the wrong hand | Tick/untick **Mirrored** |
| Error while generating | Take a screenshot of the message and open an issue |
