# EasyCad User Guide

🌐 [Português](guia-de-uso.md) · **English** · [Español](guia-de-uso.es.md)

> This guide covers the **Fusion** version. For the others, see [Onshape](../onshape/README.en.md) and [SolidWorks](../solidworks/README.en.md).

All lengths are in **mm**. Parts are created at the **origin, on the XY plane**; then use **Move** to position them. Every dialog has a **Radii (mm)** box that updates while you type.

## How to open a tool

1. **Solid** tab → **EasyCad** button (a gear).
2. In the window on the right, click the picture of the tool.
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
| Center Bore | See the **Bores** section (with **Bore Clearance**) |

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

## Bores

| Bore | Size |
| --- | --- |
| Round | The diameter you type |
| Hexagonal 5 mm, 7 mm, 3/8", 1/2" | **Across flats**, pointing up, Ø0.8 mm circle on each corner |
| REX 8 mm | 7 mm hex across flats with corners on an 8 mm circle |
| Hub goBILDA | 14 mm center + four 4.15 mm holes on a 16 mm square |

The bore must fit inside the root of the part; the dialog warns you if it is too large.

### Bore Clearance

- Positive makes the bore looser; negative makes it tighter. Limit: -2 to +2 mm.
- It applies to the whole diameter (or across flats), **not** per side.
- **Thread:** on the Hub pattern, -0.85 mm makes the four holes 3.3 mm so an M4 screw cuts its own thread. The 14 mm center does not shrink. The thread is not modeled.
- Every printer differs: print a test part first.

## Belt generator

Creates the belt in the shape it takes when mounted on two pulleys.

| Field | What it is for |
| --- | --- |
| Profile | GT2 2 mm, GT2 3 mm, HTD 3M, HTD 5M or XL |
| Pulley 1 and 2 teeth | 10 to 200 |
| Belt teeth | Up to 400. If too short for the pulleys, the dialog shows the minimum |
| Belt width | Default 9 mm; minimum 2 mm. 0 creates only the sketch |

The dialog shows the **center distance** while you type.

## Custom belt (TPU)

Round toothed ring for TPU printing.

| Field | What it is for |
| --- | --- |
| Profile | Same as the generator |
| Belt teeth | 20 to 400 |
| Width | Default 9 mm; minimum 2 mm |
| Tooth clearance | Thins the teeth to fit the pulley (default 0.15 mm) |

## Center distance

Choose the system, drive type, part and teeth. Whole numbers from 8 to 500.

| System | Gear | Belt | Chain |
| --- | --- | --- | --- |
| REV (FTC) | MOD 0.75 (plastic) and 0.8 (metal) | GT2 3 mm | #25 |
| REV (FRC) | 20DP | HTD 5M, GT2 3 mm, RT25 (0.25 in) | #25 and #35 |
| goBILDA | MOD 0.8 | HTD 5M, HTD 3M, GT2 2 mm | 8 mm |
| Custom | | XL (5.08 mm) | |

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
