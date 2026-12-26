<p align="center"><img src="docs/logo.png" alt="Robotech FTC 26914" width="140"></p>

<h1 align="center">EasyCad</h1>

<p align="center">Gears, pulleys, belts and lightening patterns in <b>Autodesk Fusion</b>, <b>Onshape</b> and <b>SolidWorks</b>, without drawing every tooth.<br>Free, made by team <b>Robotech FTC 26914</b> for FTC and FRC teams.</p>

<p align="center">🌐 <a href="README.md">Português</a> · <b>English</b> · <a href="README.es.md">Español</a></p>

---

## Choose your CAD

| CAD | How to install | Status |
| --- | --- | --- |
| **Autodesk Fusion** (Windows) | [⬇️ Download in English](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-en.zip) and follow [the steps below](#1-download) | Version 1.1. The Portuguese version has created parts in Fusion |
| **Onshape** (in the browser: Windows, Mac, Linux and Chromebook) | [Onshape install guide](onshape/README.en.md). Nothing to install on the computer | Version 1.0. Geometry tested in Onshape |
| **SolidWorks** 2019 or newer (Windows) | [SolidWorks install guide](solidworks/README.en.md) | Version 1.0, **experimental**: not tested inside SolidWorks yet |

All three have the same tools, with one exception: the SolidWorks version has no **worm gear**. In Onshape and SolidWorks the dialogs are in Portuguese only.

---

## What it is

EasyCad is an **add-in**: a small program that puts new tools inside your CAD. Click the part you want, type the numbers (teeth, bore, thickness) and it appears as a finished 3D part.

<p align="center">
<img src="docs/imagens/janela-en.png" width="240" alt="EasyCad window with the tools">
&nbsp;&nbsp;
<img src="docs/imagens/calculadora-en.png" width="240" alt="Center distance calculator">
</p>
<p align="center"><i>In Fusion. Left: the window where you choose a tool. Right: the center distance calculator.</i></p>

## Install in Fusion

Using Onshape or SolidWorks? Follow the [Onshape](onshape/README.en.md) or [SolidWorks](solidworks/README.en.md) guide.

**You need:** a **Windows** computer with **Autodesk Fusion** installed (personal, educational or commercial). No programming required.

### 1. Download

Click your language. The download starts right away:

| Language | Download |
| --- | --- |
| 🇧🇷 Português | [⬇️ EasyCad-pt-BR.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-pt-BR.zip) |
| 🇺🇸 **English** | [⬇️ EasyCad-en.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-en.zip) |
| 🇪🇸 Español | [⬇️ EasyCad-es.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-es.zip) |

Download **only one**: it is the same program in different languages. Do not use GitHub's green "Code" button, which downloads the whole project.

### 2. Install

1. **Extract the ZIP.** Right-click the downloaded file → **Extract All**. You will get a folder named **`EasyCad`**.
2. **Keep the `EasyCad` folder** somewhere permanent, such as *Documents*. If you move or delete it later, the add-in stops loading. Avoid OneDrive folders.
3. **Open Fusion** and go to **Utilities → Scripts and Add-Ins** (or press `Shift + S`).
4. Click **+** and choose **Script or add-in from device**. Select the **`EasyCad`** folder, the one with `EasyCad.py` inside.
5. Find **EasyCad** in the list, **run** it and turn on **Run on Startup** so it always opens with Fusion.

✅ **It worked if** the **EasyCad** button (a gear) appeared on the **Solid** tab.

> Button names vary slightly between Fusion versions. If yours has no **+**, copy the `EasyCad` folder to `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`, restart Fusion and continue from step 5.

### 3. Create your first part

1. Open a new design in Fusion.
2. On the **Solid** tab, click **EasyCad**. The window opens on the right.
3. Click the picture of the **spur gear**.
4. Keep the values already filled in and click **OK**.

The gear appears at the center of the design. Use Fusion's **Move** command to reposition it.

> **Remember:** two gears only mesh if they have the **same module**. All dimensions are in millimeters.

## Tools

| | Tool | What it is for |
| :---: | --- | --- |
| <img src="docs/imagens/icone-spur.png" width="90" alt=""> | **Spur Gear** | The common gear with straight teeth |
| <img src="docs/imagens/icone-herringbone.png" width="90" alt=""> | **Herringbone Gear** | V-shaped teeth. For a pair, create one normal and one **Mirrored** |
| <img src="docs/imagens/icone-bevel.png" width="90" alt=""> | **Bevel Gear (90°)** | A pair that turns motion by 90° |
| <img src="docs/imagens/icone-worm.png" width="90" alt=""> | **Worm Gear** | Worm and wheel, for a large reduction in little space |
| <img src="docs/imagens/icone-pulley.png" width="90" alt=""> | **Timing Pulley** | GT, HTD or XL toothed pulley with optional flange |
| <img src="docs/imagens/icone-belt.png" width="90" alt=""> | **Belt generator** | The belt mounted around two pulleys, and the distance between them |
| <img src="docs/imagens/icone-belt_tpu.png" width="90" alt=""> | **Custom belt (TPU)** | Round belt for TPU printing |
| <img src="docs/imagens/icone-lattice.png" width="90" alt=""> | **Lightening Lattice** | Cuts a pattern in a flat face to make the part lighter |
| <img src="docs/imagens/icone-calc.png" width="90" alt=""> | **Center distance** | Calculates how far apart the shafts go, with REV and goBILDA parts. Creates no part |

In Fusion, each part comes out as its own **component** with a grouped timeline, so your design stays tidy.

Every field is explained in the **[full user guide](docs/user-guide.en.md)**.

## Which bore to choose

| Bore | When to use it |
| --- | --- |
| Round | Round shaft or screw: you type the diameter |
| Hexagonal 5 mm | 5 mm hex shaft (REV FTC) |
| Hexagonal 7 mm | 7 mm hex |
| Hexagonal 3/8" or 1/2" | Inch hex shafts, common in FRC |
| REX 8 mm | goBILDA 8 mm REX shaft |
| Hub goBILDA | 14 mm center and 4 holes on a 16 mm square, to bolt on goBILDA parts |

**Too tight or too loose off the 3D printer?** Use the **Bore Clearance** field: `0.2` is looser and `-0.2` is tighter. Print a test part first. To let a screw cut its own thread, see [the guide](docs/user-guide.en.md#bore-clearance).

## Common problems in Fusion

| What happens | How to fix it |
| --- | --- |
| EasyCad is not in the list | Check that you extracted the ZIP and chose the folder with `EasyCad.py` inside |
| It is in the list but there is no button | Run EasyCad in Scripts and Add-Ins, then look at the **Solid** tab with a design open |
| It disappeared after closing Fusion | Turn on **Run on Startup** |
| It suddenly stopped working | The `EasyCad` folder was moved or deleted. Add it again |
| The bore is too large | Use a smaller bore or more teeth |
| Belt teeth do not fit | Use at least the number of teeth shown in the window |
| Only a sketch was created | The thickness or width is set to 0 |

Still stuck? [Open an issue](../../issues) with the tool you used, what you typed and a screenshot of the error.

## Update or remove in Fusion

- **Update or switch language:** stop EasyCad in Scripts and Add-Ins. Close Fusion, replace the old `EasyCad` folder with the new one and open Fusion again.
- **Remove:** stop EasyCad, turn off **Run on Startup** and delete the folder.

See what changed in each version in the [changelog](CHANGELOG.en.md).

## Before you manufacture

- Check the part in your CAD before printing or machining.
- Belt and XL profile dimensions are nominal. Print a test piece and compare it with your belt.
- In Fusion, the English and Spanish versions share the same code but have not been tested inside Fusion yet. Some internal technical messages may appear in another language.

## For developers

The Fusion source is in `EasyCad/` (Portuguese), `languages/en/EasyCad/` and `languages/es/EasyCad/`. The ZIPs in `downloads/` are copies of those folders. Any change must be made in all three.

- **Onshape:** `onshape/EasyCad-Onshape.fs`, written in FeatureScript, in a single file.
- **SolidWorks:** `solidworks/`, written in C#. To build it, see [`COMPILAR.txt`](solidworks/COMPILAR.txt).

## License, credits and terms of use

EasyCad started from [FusionKit](https://github.com/000ZJM000/FusionKit) by Jeremy (MIT). The code is licensed under **MIT** (see [`LICENSE`](LICENSE) and the [`EasyCad/licenses`](EasyCad/licenses) folder). Each third-party component keeps its own license.

### Credits

| Component | Source | License |
| --- | --- | --- |
| Add-in base (spur and bevel gears, worm gear, pulley, lattice) | [FusionKit](https://github.com/000ZJM000/FusionKit), by Jeremy | MIT |
| Bevel gear generator | Credit to R. Marchese (as noted in the original FusionKit) | as in FusionKit |
| Lightening Lattice: pyclipper 1.4.0 library | Ratajc, Treyer, Chalton | MIT |
| Lightening Lattice: Clipper 6.4.2 library (inside pyclipper) | Angus Johnson | Boost Software License 1.0 |
| Translation, EasyCad integration, hex bore, herringbone gear, flange, XL pulley, new bores and bore fit, belts, calculator and new window | Robotech FTC 26914 | MIT |
| Lattice in SolidWorks: Clipper2 library | Angus Johnson | Boost Software License 1.0 |
| Onshape and SolidWorks versions | Robotech FTC 26914 | MIT |

Full texts are in `EasyCad/licenses/` and in `EasyCad/tools/lattice/_vendor/THIRD_PARTY_NOTICES.txt`.

### Terms of use

We ask anyone who uses, copies or adapts EasyCad to:

1. **Keep the credits and the license.** When redistributing, include `LICENSE`, the `licenses/` folder and the copyright notices, as the MIT license requires.
2. **Cite the source.** If you publish your own version, say it is based on Robotech FTC 26914's EasyCad and on FusionKit, with a link to this repository.
3. **Say what changed.** Describe your changes in your own `CHANGELOG`, so nobody confuses your version with the original.
4. **Use another name and logo for modified versions.** The name "EasyCad" and the Robotech FTC 26914 logo identify the team's original version.
5. **No warranty.** The add-in is provided "as is". Always check parts in your CAD before printing or machining.

For partnerships, questions or permission requests, open an [issue](../../issues) in this repository.
