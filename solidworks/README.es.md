# EasyCad para SolidWorks

🌐 [Português](README.md) · [English](README.en.md) · **Español** · [Volver a la página de EasyCad](../README.es.md)

> ⚠️ **Versión 1.0 experimental.** Aún **no se probó dentro de SolidWorks**, y el instalador no se probó en Windows. Los cálculos, los sólidos y los comandos se probaron fuera de él, con un simulador. Si la prueba, [cuéntenos cómo le fue](https://github.com/WinTechLib/EasyCad/issues).

**Necesita:** SolidWorks 2019 o más nuevo, de escritorio (xDesign, del navegador, no sirve), Windows 10 u 11 y permiso de administrador para instalar. Las ventanas están solo en **portugués**.

## Instalar

1. **[⬇️ Descargue EasyCad-SolidWorks-1.0.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-SolidWorks-1.0.zip)**.
2. Cierre SolidWorks.
3. Clic derecho en el ZIP → **Extraer todo**.
4. En la carpeta extraída, haga doble clic en **`instalar.bat`** y acepte el pedido de administrador.
5. Abra SolidWorks y una pieza nueva. La pestaña **EasyCad** aparece arriba.

Si la pestaña no aparece, vaya a **Herramientas → Complementos** y marque **EasyCad** en las dos columnas.

> Windows puede avisar "Windows protegió su PC", porque el archivo no tiene firma digital de pago. El código fuente está en esta carpeta, por si quiere revisarlo antes. Para continuar, haga clic en **Más información → Ejecutar de todas formas**.

## Herramientas

Engranajes cilíndrico, espina de pescado y cónico 90°, polea sincronizadora, generador de correas, correa TPU, celosía de aligeramiento (14 patrones) y distancia entre centros. Esta versión no tiene sinfín.

- **Crear en la pieza abierta:** seleccione antes una cara plana o un plano y, si quiere, un punto para el centro. La espina de pescado, el cónico y la polea con rebordes solo se crean en una pieza nueva.
- **Celosía:** seleccione la cara plana **antes** de hacer clic en el botón.
- **Cambiar después:** para cambiar los dientes, cree la pieza de nuevo. La ventana recuerda los últimos valores.

## Si algo sale mal

[Abra una issue](https://github.com/WinTechLib/EasyCad/issues) con el mensaje que apareció, su versión de SolidWorks y el archivo `easycad.log`. Para encontrarlo, escriba `%APPDATA%\EasyCad` en la barra del Explorador de archivos.

## Actualizar o quitar

Para actualizar, cierre SolidWorks y ejecute el `instalar.bat` de la versión nueva. Para quitarlo, ejecute `desinstalar.bat`.

## Para quien programa

El código es C# (.NET Framework 4.8). Vea [`COMPILAR.txt`](COMPILAR.txt) (en portugués). No hace falta SolidWorks para compilar. Las licencias están en [`pacote/licencas`](pacote/licencas).
