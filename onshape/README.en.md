# EasyCad for Onshape

🌐 [Português](README.md) · **English** · [Español](README.es.md) · [Back to the EasyCad page](../README.en.md)

EasyCad runs inside Onshape, in the browser. It works on Windows, Mac, Linux and Chromebook, and you install nothing on the computer: copy some code and paste it into a document of yours.

**You need:** an [Onshape](https://www.onshape.com) account. No programming required. The dialogs are in **Portuguese** only; the tool table below gives the English meaning.

## 1. Copy the code

1. Open the **[EasyCad code](https://github.com/WinTechLib/EasyCad/raw/main/onshape/EasyCad-Onshape.fs)**. A plain text page appears.
2. Press `Ctrl + A` to select everything and `Ctrl + C` to copy. On a Mac, use `Cmd`.

## 2. Paste it into Onshape

1. In Onshape, click **Create → Document** and name it **EasyCad**.
2. In the bottom left corner, click **+** and choose **Create Feature Studio**.
3. Click inside the code area, press `Ctrl + A` and then `Ctrl + V`. The pasted code must **replace everything** that was there.
4. Click **Commit** at the top.

## 3. Use it

1. Open the **Part Studio 1** tab at the bottom of the screen.
2. At the end of the toolbar, click the **`{}`** icon with a small arrow. The 9 EasyCad tools are listed there.
3. Choose **Engrenagem Cilindrica (EasyCad)**, keep the values already filled in and confirm with **✓**.

✅ **It worked if** the gear appeared at the center of the screen.

> **Dimensions in inches?** Change the document units to **millimeter** in the document menu, under **Workspace units**.

To change a part later, double-click it in the feature list on the left. Change the teeth or the bore and it rebuilds.

## 4. Use it in other documents

1. In the EasyCad document, click **Create version** and give it a name, such as `EasyCad 1.0`.
2. In the other document, open the Part Studio and click the **add custom features** button at the end of the toolbar.
3. Under **Other documents**, find your **EasyCad** document and click the tools. They stay on the toolbar.

## Tools

| Tool | What it is for |
| --- | --- |
| Engrenagem Cilindrica | Spur gear: module 0.75 (REV), 0.8 (goBILDA and REV), 1, 20DP or custom |
| Engrenagem Espinha de Peixe | Herringbone gear. For a pair, create one normal and one mirrored (**Espelhada**) |
| Engrenagem Conica 90 | 90° bevel pair, already meshed, with separate bores |
| Engrenagem Sem-fim | Worm and wheel, for a large reduction |
| Polia Sincronizadora | GT2, HTD or XL timing pulley with optional flanges |
| Gerador de Correias | Belt around two pulleys. Shows the distance and marks both centers |
| Correia Personalizada TPU | Round belt for TPU printing |
| Distancia entre Centros | Center distance for gears, belts or chain, with REV and goBILDA parts |
| Trelica de Alivio | Cuts a flat face to make it lighter, with 14 patterns |

**Belt with pulleys:** create the **Gerador de Correias** first. Then create each **Polia Sincronizadora** with the same profile and teeth, and in the **Centro** field click one of the points marked by the belt. The teeth come out aligned.

**Bores and clearance:** the same as in Fusion. See the [bore table](../README.en.md#which-bore-to-choose).

## Common problems

| What happens | How to fix it |
| --- | --- |
| The `{}` icon is missing | Check that you clicked **Commit**. If the window is narrow, widen it, because the icon is at the end of the toolbar |
| The code shows an error after pasting | Delete everything and paste again. The first line must be `FeatureScript 3149;` and it may appear only once |
| The tools do not show up in another document | The list only shows what is in a saved **version**. Do step 4 |
| "O furo não cabe" (the bore does not fit) | Use a smaller bore or more teeth |

Still stuck? [Open an issue](https://github.com/WinTechLib/EasyCad/issues) with a screenshot of the whole screen.

## Update

Copy the new code, paste it over the old code in the same Feature Studio and click **Commit**. For the change to reach other documents, create another version and update the reference in them.

## What was tested

The geometry was tested in Onshape: dimensions compared with the Fusion version, meshed pairs with no overlap, and the 14 lattice patterns. The dialogs of the spur gear, pulley and belt generator were used on screen; those of the other tools have not been yet. Check the part and print a test before manufacturing.

Compared with Fusion, the lattice has no DXF/SVG export, lightening percentage or presets.
