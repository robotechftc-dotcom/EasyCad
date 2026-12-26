# Changelog

## EasyCad for Onshape 1.0

- First version for Onshape, in a single file, with an [install guide](onshape/README.en.md).
- 9 tools: spur, herringbone, 90° bevel and worm gears, pulley, belt generator, TPU belt, center distance and lightening lattice with 14 patterns.
- Parts can be edited later: change the teeth and the part rebuilds.
- The belt generator marks the center of both pulleys, and a pulley can be created right on those points with its teeth aligned.
- Fix: gears above roughly 104 teeth were rejected by mistake.
- Not in the lattice: DXF/SVG export, choosing the lightening percentage and presets.

## EasyCad for SolidWorks 1.0 (experimental)

- First version for SolidWorks 2019 or newer, with an [install guide](solidworks/README.en.md).
- 8 tools, the same as Fusion except the worm gear.
- **Not tested inside SolidWorks yet.** Calculations, solids and commands were tested outside it, with a simulator.

## EasyCad 1.1

### New tools
- **Belt generator:** 3D belt around two pulleys (GT2 2/3 mm, HTD 3M/5M, XL), adjustable width (0 = sketch only), live center distance and the minimum tooth count when it does not fit.
- **Custom belt (TPU):** round solid belt for 3D printing, with width and tooth clearance.
- **Center distance:** calculator for gears, pulley and belt or chain for REV (FTC and FRC), goBILDA and a "Custom" system (XL). Includes REV FRC RT25 and goBILDA GT2 2 mm.

### Bores
- New: Hexagonal 3/8", Hexagonal 1/2", REX 8 mm and Hub goBILDA (only made if it fits).
- **Bore Clearance** from -2 to +2 mm: positive is looser, negative is tighter (so a screw can cut a thread).

### Organization in Fusion
- Each generation becomes its own component and timeline group with the same name. The Lattice creates no component: what it does is named and grouped.
- "Part" documents: the part is created without a component, with a warning.

### Interface
- New window docked on the right, with the groups Gears, Pulleys and belts, Lightening and Calculator.
- Each tool has an example picture; clicking it opens the tool.
- New (gear) logo on the button.

### Lightening Lattice
- Wall, border and round holes come out at the typed size (the milling-cutter limitation was removed).
- The junction of a loose hole starts at its center, straight (horizontal or vertical), to the nearest side.
- Settings saved under the old cutter rule return to the defaults.

### Fixes and notes
- Fix: the bevel gear failed when making the center bore.
- Note: since each pulley gets a new component, the replace-previous-sketch option no longer swaps an already created pulley.

## EasyCad 1.0
- Single add-in for Autodesk Fusion (Windows) with the Robotech button and a tool selection window.
- Interface available in Portuguese, English and Spanish (base: FusionKit by Jeremy).
- Spur Gear as a solid: thickness, bore (round, hexagonal 5 mm or 7 mm) and radii on screen.
- Herringbone Gear (opposite helices in a V), with a mirrored option.
- Bevel Gear with a separate bore for pinion and gear.
- Timing Pulley as a solid: thickness, bores, optional flange (1.5 mm, 1.3 mm inner chamfer) and XL belt.
- Parts created at the origin, on the XY plane (no point or plane selection).
