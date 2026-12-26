# EasyCad for SolidWorks

🌐 [Português](README.md) · **English** · [Español](README.es.md) · [Back to the EasyCad page](../README.en.md)

> ⚠️ **Version 1.0, experimental.** It has **not been tested inside SolidWorks yet**, and the installer has not been tested on Windows. Calculations, solids and commands were tested outside it, with a simulator. If you try it, [tell us how it went](https://github.com/WinTechLib/EasyCad/issues).

**You need:** desktop SolidWorks 2019 or newer (the browser-based xDesign does not work), Windows 10 or 11 and administrator permission to install. The dialogs are in **Portuguese** only.

## Install

1. **[⬇️ Download EasyCad-SolidWorks-1.0.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-SolidWorks-1.0.zip)**.
2. Close SolidWorks.
3. Right-click the ZIP → **Extract All**.
4. In the extracted folder, double-click **`instalar.bat`** and accept the administrator prompt.
5. Open SolidWorks and a new part. The **EasyCad** tab appears at the top.

If the tab is missing, go to **Tools → Add-Ins** and check **EasyCad** in both columns.

> Windows may show "Windows protected your PC" because the file has no paid digital signature. The source code is in this folder if you want to check it first. To continue, click **More info → Run anyway**.

## Tools

Spur, herringbone and 90° bevel gears, timing pulley, belt generator, TPU belt, lightening lattice (14 patterns) and center distance. This version has no worm gear.

- **Create in the open part:** first select a flat face or a plane and, if you want, a point for the center. Herringbone, bevel and flanged pulleys are only created in a new part.
- **Lattice:** select the flat face **before** clicking the button.
- **Changing it later:** to change the teeth, create the part again. The dialog remembers the last values.

## If something goes wrong

[Open an issue](https://github.com/WinTechLib/EasyCad/issues) with the message you saw, your SolidWorks version and the `easycad.log` file. To find it, type `%APPDATA%\EasyCad` in the File Explorer bar.

## Update or remove

To update, close SolidWorks and run `instalar.bat` from the new version. To remove, run `desinstalar.bat`.

## For developers

The code is C# (.NET Framework 4.8). See [`COMPILAR.txt`](COMPILAR.txt) (in Portuguese). You do not need SolidWorks to build it. Licenses are in [`pacote/licencas`](pacote/licencas).
