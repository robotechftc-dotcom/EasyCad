<p align="center"><img src="docs/logo.png" alt="Robotech FTC 26914" width="140"></p>

<h1 align="center">EasyCad</h1>

<p align="center">Engranajes, poleas, correas y aligeramiento en <b>Autodesk Fusion</b>, <b>Onshape</b> y <b>SolidWorks</b>, sin dibujar diente por diente.<br>Gratis, hecho por el equipo <b>Robotech FTC 26914</b> para equipos de FTC y FRC.</p>

<p align="center">🌐 <a href="README.md">Português</a> · <a href="README.en.md">English</a> · <b>Español</b></p>

---

## Elija su CAD

| CAD | Cómo instalar | Estado |
| --- | --- | --- |
| **Autodesk Fusion** (Windows) | [⬇️ Descargar en español](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-es.zip) y seguir [los pasos de abajo](#1-descargar) | Versión 1.1. La versión en portugués ya creó piezas en Fusion |
| **Onshape** (en el navegador: Windows, Mac, Linux y Chromebook) | [Guía de instalación de Onshape](onshape/README.es.md). No hay que instalar nada en la computadora | Versión 1.0. Geometría probada en Onshape |
| **SolidWorks** 2019 o más nuevo (Windows) | [Guía de instalación de SolidWorks](solidworks/README.es.md) | Versión 1.0 **experimental**: aún no se probó dentro de SolidWorks |

Las herramientas son las mismas en los tres, con una excepción: la versión de SolidWorks no tiene **sinfín**. En Onshape y SolidWorks, las ventanas están solo en portugués.

---

## Qué es

EasyCad es un **add-in**: un programa pequeño que agrega herramientas nuevas a su CAD. Haga clic en la pieza que quiere, escriba los números (dientes, agujero, espesor) y aparece lista en 3D.

<p align="center">
<img src="docs/imagens/janela-es.png" width="240" alt="Ventana de EasyCad con las herramientas">
&nbsp;&nbsp;
<img src="docs/imagens/calculadora-es.png" width="240" alt="Calculadora de distancia entre centros">
</p>
<p align="center"><i>En Fusion: a la izquierda, la ventana donde elige la herramienta; a la derecha, la calculadora de distancia entre centros.</i></p>

## Instalar en Fusion

¿Usa Onshape o SolidWorks? Siga la guía de [Onshape](onshape/README.es.md) o de [SolidWorks](solidworks/README.es.md).

**Necesita:** una computadora con **Windows** y **Autodesk Fusion** instalado (personal, educativo o comercial). No hace falta saber programar.

### 1. Descargar

Haga clic en su idioma. La descarga empieza enseguida:

| Idioma | Descarga |
| --- | --- |
| 🇧🇷 Português | [⬇️ EasyCad-pt-BR.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-pt-BR.zip) |
| 🇺🇸 English | [⬇️ EasyCad-en.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-en.zip) |
| 🇪🇸 **Español** | [⬇️ EasyCad-es.zip](https://github.com/WinTechLib/EasyCad/raw/main/downloads/EasyCad-es.zip) |

Descargue **solo uno**: es el mismo programa en distintos idiomas. No use el botón verde "Code" de GitHub, que descarga el proyecto entero.

### 2. Instalar

1. **Extraiga el ZIP.** Clic derecho en el archivo descargado → **Extraer todo**. Aparecerá una carpeta llamada **`EasyCad`**.
2. **Guarde la carpeta** `EasyCad` en un lugar fijo, como *Documentos*. Si la mueve o la borra después, el add-in deja de abrirse. Evite las carpetas de OneDrive.
3. **Abra Fusion** y vaya a **Utilidades → Scripts y Add-Ins** (o pulse `Shift + S`).
4. Haga clic en **+** y elija la opción de agregar un script o add-in **desde el dispositivo**. Seleccione la carpeta **`EasyCad`**, la que tiene `EasyCad.py` dentro.
5. Busque **EasyCad** en la lista, **ejecútelo** y active **Ejecutar al iniciar** para que se abra siempre con Fusion.

✅ **Funcionó si** el botón **EasyCad** (un engranaje) apareció en la pestaña **Sólido**.

> Los nombres de los botones cambian un poco según la versión y el idioma de Fusion. Si la suya no tiene el **+**, copie la carpeta `EasyCad` a `%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\`, reinicie Fusion y siga desde el paso 5.

### 3. Crear la primera pieza

1. Abra un diseño nuevo en Fusion.
2. En la pestaña **Sólido**, haga clic en **EasyCad**. La ventana se abre a la derecha.
3. Haga clic en la imagen del **engranaje cilíndrico**.
4. Deje los valores que ya vienen y haga clic en **OK**.

El engranaje aparece en el centro del diseño. Para cambiarlo de lugar, use el comando **Mover** de Fusion.

> **Recuerde:** dos engranajes solo encajan si tienen el **mismo módulo**. Todas las medidas están en milímetros.

## Herramientas

| | Herramienta | Para qué sirve |
| :---: | --- | --- |
| <img src="docs/imagens/icone-spur.png" width="90" alt=""> | **Engranaje Cilíndrico** | El engranaje común, de dientes rectos |
| <img src="docs/imagens/icone-herringbone.png" width="90" alt=""> | **Engranaje Espina de Pescado** | Dientes en V. Para una pareja, cree uno normal y otro **espejado** |
| <img src="docs/imagens/icone-bevel.png" width="90" alt=""> | **Engranaje Cónico (90°)** | Par para girar el movimiento 90° |
| <img src="docs/imagens/icone-worm.png" width="90" alt=""> | **Engranaje Sinfín** | Sinfín y corona, para mucha reducción en poco espacio |
| <img src="docs/imagens/icone-pulley.png" width="90" alt=""> | **Polea Sincronizadora** | Polea dentada GT, HTD o XL, con reborde opcional |
| <img src="docs/imagens/icone-belt.png" width="90" alt=""> | **Generador de correas** | La correa montada alrededor de dos poleas, y la distancia entre ellas |
| <img src="docs/imagens/icone-belt_tpu.png" width="90" alt=""> | **Correa personalizada (TPU)** | Correa redonda para imprimir en TPU |
| <img src="docs/imagens/icone-lattice.png" width="90" alt=""> | **Celosía de Aligeramiento** | Recorta una cara plana para que la pieza pese menos |
| <img src="docs/imagens/icone-calc.png" width="90" alt=""> | **Distancia entre centros** | Calcula a qué distancia van los ejes, con piezas REV y goBILDA. No crea pieza |

En Fusion, cada pieza sale como un **componente** propio y con el historial agrupado, para mantener el diseño ordenado.

Cada campo está explicado en la **[guía de uso completa](docs/guia-de-uso.es.md)**.

## Qué agujero elegir

| Agujero | Cuándo usarlo |
| --- | --- |
| Redondo | Eje redondo o tornillo: usted escribe el diámetro |
| Hexagonal 5 mm | Eje hexagonal de 5 mm (REV FTC) |
| Hexagonal 7 mm | Hexagonal de 7 mm |
| Hexagonal 3/8" o 1/2" | Ejes hexagonales en pulgadas, comunes en FRC |
| REX 8 mm | Eje REX de 8 mm de goBILDA |
| Hub goBILDA | Centro de 14 mm y 4 agujeros en un cuadrado de 16 mm, para atornillar piezas goBILDA |

**¿Quedó apretado o flojo al imprimir?** Use el campo **Holgura del agujero**: `0,2` lo deja más flojo y `-0,2` más apretado. Imprima antes una pieza de prueba. Para que el tornillo abra su propia rosca, vea [la guía](docs/guia-de-uso.es.md#holgura-del-agujero).

## Problemas comunes en Fusion

| Qué pasa | Cómo resolverlo |
| --- | --- |
| EasyCad no aparece en la lista | Compruebe que extrajo el ZIP y eligió la carpeta que tiene `EasyCad.py` dentro |
| Está en la lista, pero no hay botón | Ejecute EasyCad en Scripts y Add-Ins y mire la pestaña **Sólido** con un diseño abierto |
| Desapareció al cerrar Fusion | Active **Ejecutar al iniciar** |
| Dejó de funcionar de repente | La carpeta `EasyCad` se movió o se borró. Agréguela de nuevo |
| El agujero es demasiado grande | Reduzca el agujero o aumente los dientes |
| Los dientes de la correa no alcanzan | Use al menos los dientes que indica la ventana |
| Salió solo un dibujo | El espesor o el ancho está en 0 |

¿No se resolvió? [Abra una issue](../../issues) con la herramienta que usó, lo que escribió y una captura del error.

## Actualizar o quitar en Fusion

- **Actualizar o cambiar de idioma:** detenga EasyCad en Scripts y Add-Ins. Cierre Fusion, sustituya la carpeta `EasyCad` antigua por la nueva y ábralo de nuevo.
- **Quitar:** detenga EasyCad, desactive **Ejecutar al iniciar** y borre la carpeta.

Los cambios de cada versión están en el [historial de versiones](CHANGELOG.es.md).

## Antes de fabricar

- Revise la pieza en su CAD antes de imprimir o mecanizar.
- Las medidas de las correas y del perfil XL son nominales. Imprima un trozo de prueba y compárelo con su correa.
- En Fusion, las versiones en inglés y español tienen el mismo código, pero aún no se probaron dentro de Fusion. Algunos mensajes técnicos internos pueden aparecer en otro idioma.

## Para quien programa

El código de Fusion está en `EasyCad/` (portugués), `languages/en/EasyCad/` y `languages/es/EasyCad/`. Los ZIP de `downloads/` son copias de esas carpetas. Todo cambio debe hacerse en las tres.

- **Onshape:** `onshape/EasyCad-Onshape.fs`, en FeatureScript, en un solo archivo.
- **SolidWorks:** `solidworks/`, en C#. Para compilar, vea [`COMPILAR.txt`](solidworks/COMPILAR.txt).

## Licencia, créditos y condiciones de uso

EasyCad nació de [FusionKit](https://github.com/000ZJM000/FusionKit), de Jeremy (MIT). El código está bajo licencia **MIT** (vea [`LICENSE`](LICENSE) y la carpeta [`EasyCad/licenses`](EasyCad/licenses)). Cada componente de terceros mantiene su propia licencia.

### Créditos

| Componente | Origen | Licencia |
| --- | --- | --- |
| Base del add-in (engranajes cilíndrico y cónico, sinfín, polea, celosía) | [FusionKit](https://github.com/000ZJM000/FusionKit), de Jeremy | MIT |
| Generador de engranaje cónico | Crédito a R. Marchese (indicado en el FusionKit original) | según FusionKit |
| Celosía de Aligeramiento: biblioteca pyclipper 1.4.0 | Ratajc, Treyer, Chalton | MIT |
| Celosía de Aligeramiento: biblioteca Clipper 6.4.2 (dentro de pyclipper) | Angus Johnson | Boost Software License 1.0 |
| Traducción, integración EasyCad, agujero hexagonal, espina de pescado, brida, polea XL, agujeros nuevos y holgura, correas, calculadora y ventana nueva | Robotech FTC 26914 | MIT |
| Celosía en SolidWorks: biblioteca Clipper2 | Angus Johnson | Boost Software License 1.0 |
| Versiones para Onshape y SolidWorks | Robotech FTC 26914 | MIT |

Los textos completos están en `EasyCad/licenses/` y en `EasyCad/tools/lattice/_vendor/THIRD_PARTY_NOTICES.txt`.

### Condiciones de uso

Pedimos a quien use, copie o adapte EasyCad:

1. **Mantenga los créditos y la licencia.** Al redistribuir, incluya `LICENSE`, la carpeta `licenses/` y los avisos de derechos de autor, como exige la licencia MIT.
2. **Cite la fuente.** Si publica una versión propia, indique que se basa en el EasyCad de Robotech FTC 26914 y en FusionKit, con un enlace a este repositorio.
3. **Indique qué cambió.** Describa los cambios en su propio `CHANGELOG`, para que nadie confunda su versión con la original.
4. **Use otro nombre y otro logo en versiones modificadas.** El nombre "EasyCad" y el logo de Robotech FTC 26914 identifican la versión original del equipo.
5. **Sin garantía.** El add-in se ofrece "tal cual". Revise siempre las piezas en su CAD antes de imprimir o mecanizar.

Para alianzas, dudas o solicitudes de autorización, abra una [issue](../../issues) en este repositorio.
