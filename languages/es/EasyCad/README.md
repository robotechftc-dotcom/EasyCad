# EasyCad (versión en español)

Add-in único de Autodesk Fusion con las herramientas CAD de Robotech FTC 26914. Añade un botón **EasyCad** (con el logo del equipo) en la pestaña **Sólido**. Al hacer clic se abre una ventana con las herramientas; elija una y se abre directamente. **Solo Windows.**

## Instalar

1. Cierre Fusion.
2. Copie esta carpeta **EasyCad** completa a `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\` (el resultado debe ser `...\AddIns\EasyCad\EasyCad.py`).
3. Abra Fusion y un diseño. **Utilidades → Scripts y Add-Ins** (`Shift+S`) → pestaña **Add-Ins** → seleccione **EasyCad** → **Ejecutar** (marque **Ejecutar al iniciar** para cargarlo siempre).
4. En la pestaña **Sólido**, haga clic en **EasyCad** y elija la herramienta.

No cambie el nombre de la carpeta ni de los archivos `EasyCad.py` y `EasyCad.manifest`. Instale solo una versión de idioma a la vez. Guía completa: https://github.com/robotechftc-dotcom/EasyCad

## Paneles duplicados

Si antes instaló las herramientas separadas de FusionKit, deténgalas en **Add-Ins** y desmarque **Ejecutar al iniciar**. Solo EasyCad debe quedar activo.

## Prueba rápida (primera instalación)

Este add-in se montó y simuló fuera de Fusion, pero aún no se ha abierto en una sesión real de Fusion. Compruebe cada botón:

- [ ] Engranaje Cilíndrico: genere un engranaje de 20 dientes con espesor y agujero.
- [ ] Engranaje Espina de Pescado: genere uno normal y otro espejado.
- [ ] Engranaje Cónico: genere el par por defecto (15 y 30 dientes).
- [ ] Engranaje Sinfín: genere "Solo Corona" y después "Conjunto".
- [ ] Polea Sincronizadora: genere una polea 5GT con 20 dientes.
- [ ] Celosía de Aligeramiento: seleccione una cara plana y genere "Solo Boceto Cerrado".

Si algún botón no carga, Fusion muestra un aviso con el motivo y las demás herramientas siguen funcionando.

## Cambiar el logo

Ponga el archivo del logo (PNG con fondo transparente) en la carpeta y ejecute, con Python 3 y Pillow instalados: `python make_icons.py mi_logo.png`. Después reinicie el add-in en Fusion.

Nota: los README dentro de `tools/worm` y `tools/pulley` están en portugués.
