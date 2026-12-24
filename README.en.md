<p align="center"><img src="docs/logo.png" alt="Robotech FTC 26914" width="160"></p>

# EasyCad

🌐 [Português](README.md) · **English** · [Español](README.es.md)

CAD tools from **Robotech FTC 26914** for **Autodesk Fusion**, bundled into a single add-in. Open Fusion, click the **EasyCad** button (with the team logo), pick the part, adjust the numbers and Fusion builds the finished solid.

Based on [FusionKit](https://github.com/000ZJM000/FusionKit) (MIT) by Jeremy. Interface translated and many new features added for our robotics routine.

> **Windows** only. Works with personal, educational and commercial Fusion.

## Tools

For **FTC** and **FRC** teams. The EasyCad window docks on the right with a picture for each tool: click the picture to open it.

### Gears

| Spur | Herringbone | Bevel (90°) | Worm |
| :---: | :---: | :---: | :---: |
| <img src="languages/en/EasyCad/resources/previews/spur.png" width="110" alt="Spur"> | <img src="languages/en/EasyCad/resources/previews/herringbone.png" width="110" alt="Herringbone"> | <img src="languages/en/EasyCad/resources/previews/bevel.png" width="110" alt="Bevel (90°)"> | <img src="languages/en/EasyCad/resources/previews/worm.png" width="110" alt="Worm"> |

| Tool | What it creates |
| --- | --- |
| Spur Gear | Straight involute gear as a solid, with thickness and bore |
| Herringbone Gear | V-shaped gear (two opposite helices), with a **mirrored** option to form a pair |
| Bevel Gear (90°) | Pinion + gear pair, axes at 90°, with a separate bore for each |
| Worm Gear | Worm and wheel, separate or as an assembly |

### Pulleys and belts

| Pulley | Belt generator | TPU belt |
| :---: | :---: | :---: |
| <img src="languages/en/EasyCad/resources/previews/pulley.png" width="110" alt="Pulley"> | <img src="languages/en/EasyCad/resources/previews/belt.png" width="110" alt="Belt generator"> | <img src="languages/en/EasyCad/resources/previews/belt_tpu.png" width="110" alt="TPU belt"> |

| Tool | What it creates |
| --- | --- |
| Timing Pulley | Toothed pulley as a solid (GT, HTD and XL), with bore and optional flange |
| Belt generator | 3D belt in its real working shape around two pulleys (GT2, HTD and XL) |
| Custom belt (TPU) | Round solid belt for TPU printing |

### Lightening and calculator

| Lattice | Center distance |
| :---: | :---: |
| <img src="languages/en/EasyCad/resources/previews/lattice.png" width="110" alt="Lattice"> | <img src="languages/en/EasyCad/resources/previews/calc.png" width="110" alt="Center distance"> |

| Tool | What it does |
| --- | --- |
| Lightening Lattice | Weight-reduction cutouts on flat faces |
| Center distance | Shaft distance for gears, pulley and belt or chain (REV and goBILDA). Creates no part |

Each generated part gets its own **component** and a **timeline group** with the same name. The Lattice edits an existing part and only groups what it did.

## Download

Pick the language of the add-in interface and download the ZIP (they are in the [`downloads/`](downloads) folder):

| Language | File |
| --- | --- |
| Português (Brasil) | [`downloads/EasyCad-pt-BR.zip`](downloads/EasyCad-pt-BR.zip) |
| **English** | [`downloads/EasyCad-en.zip`](downloads/EasyCad-en.zip) |
| Español | [`downloads/EasyCad-es.zip`](downloads/EasyCad-es.zip) |

Each ZIP contains a folder named **`EasyCad`**. That is the folder you install. The three versions are the same add-in in different languages, so install **only one** of them. The source folders are `EasyCad/` (Portuguese), `languages/en/EasyCad/` and `languages/es/EasyCad/`.

> If the repository is private, only people invited to it can download. To share the ZIPs with everyone, make the repository public or publish them in **Releases**.

## Install

1. Close Fusion.
2. Copy the whole **`EasyCad`** folder to:

   ```
   %APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\
   ```

   (paste that path into the File Explorer address bar). The result must be `...\AddIns\EasyCad\EasyCad.py`.
3. Open Fusion and a design. Go to **Utilities → Scripts and Add-Ins** (`Shift+S`) → **Add-Ins** tab.
4. Select **EasyCad** and click **Run**. Tick **Run on Startup** to always load it.
5. On the **Solid** tab the **EasyCad** button appears. Click it, click the picture of the tool.

Do not rename the folder or the `EasyCad.py` and `EasyCad.manifest` files.

### Update, switch language or remove

- **Update / switch language:** in Fusion, select **EasyCad** under Add-Ins and click **Stop**. Close Fusion, replace the `EasyCad` folder with the new one and open it again.
- **Remove:** stop the add-in, untick **Run on Startup** and delete the `EasyCad` folder.
- **Duplicate panels:** if you used the separate FusionKit tools before, stop each one under Add-Ins and untick **Run on Startup**. Only EasyCad should stay active.

## How to use

Parts are created **at the origin, on the XY plane**. Then use **Move** in Fusion to position them. All lengths are in **mm**.

The full field-by-field guide is in [`docs/user-guide.en.md`](docs/user-guide.en.md).

### Available bores

| Bore | Size |
| --- | --- |
| No bore / Round | Free diameter |
| Hexagonal 5 mm and 7 mm | Across flats, with Ø0.8 mm relief on the 6 corners |
| Hexagonal 3/8" and 1/2" | Across flats, with the same corner relief |
| REX 8 mm (goBILDA) | 7 mm hex across flats with corners on an 8 mm circle |
| Hub goBILDA | 14 mm center and four 4.15 mm holes on a 16 mm square |

The **bore fit** field accepts **-2 to +2 mm**: positive is looser, negative is tighter. Available on spur, herringbone, bevel and pulley.

## Important notes

- Belt teeth use nominal dimensions. The HTD belt-to-pulley fit was not simulated: print a test section before relying on it.
- The **XL** profile dimensions are nominal reference values. Check them against your belt manufacturer's drawing before producing.
- The herringbone gear is built by a twisted sweep plus a mirror about the mid plane. If the helix comes out with the wrong hand, use **Mirrored**.
- Always check the parts in Fusion before 3D printing or machining.
- The English and Spanish versions were translated for this release and have not been tested in a real Fusion session. Some internal technical messages of the pulley and lattice libraries remain in English. Report any wrong text in an issue.

## Problems and suggestions

Open an [issue](../../issues) with: tool name, Fusion version, steps to reproduce and the error text (screenshot of the message). See also the [changelog](CHANGELOG.en.md).

## License, credits and terms of use

The code is licensed under **MIT** (see [`LICENSE`](LICENSE) and the [`EasyCad/licenses`](EasyCad/licenses) folder). Each third-party component keeps its own license.

### Credits

| Component | Source | License |
| --- | --- | --- |
| Add-in base (spur and bevel gears, worm gear, pulley, lattice) | [FusionKit](https://github.com/000ZJM000/FusionKit), by Jeremy | MIT |
| Bevel gear generator | Credit to R. Marchese (as noted in the original FusionKit) | as in FusionKit |
| Lightening Lattice: pyclipper 1.4.0 library | Ratajc, Treyer, Chalton | MIT |
| Lightening Lattice: Clipper 6.4.2 library (inside pyclipper) | Angus Johnson | Boost Software License 1.0 |
| Translation, EasyCad integration, hex bore, herringbone gear, flange, XL pulley, new bores and bore fit, belts, calculator and new window | Robotech FTC 26914 | MIT |

Full texts are in `EasyCad/licenses/` and in `EasyCad/tools/lattice/_vendor/THIRD_PARTY_NOTICES.txt`.

### Terms of use

We ask anyone who uses, copies or adapts EasyCad to:

1. **Keep the credits and the license.** When redistributing, include `LICENSE`, the `licenses/` folder and the copyright notices, as the MIT license requires.
2. **Cite the source.** If you publish your own version, say it is based on Robotech FTC 26914's EasyCad and on FusionKit, with a link to this repository.
3. **Say what changed.** Describe your changes in your own `CHANGELOG`, so nobody confuses your version with the original.
4. **Use another name and logo for modified versions.** The name "EasyCad" and the Robotech FTC 26914 logo identify the team's original version.
5. **No warranty.** The add-in is provided "as is". Always check parts in Fusion before printing or machining.

For partnerships, questions or permission requests, open an [issue](../../issues) in this repository.
