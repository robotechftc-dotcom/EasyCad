<p align="center"><img src="docs/logo.png" alt="Robotech FTC 26914" width="160"></p>

# EasyCad

🌐 [Português](README.md) · [English](README.en.md) · **Español**

Herramientas CAD de **Robotech FTC 26914** para **Autodesk Fusion**, reunidas en un único add-in. Abra Fusion, haga clic en el botón **EasyCad** (con el logo del equipo), elija la pieza, ajuste los números y Fusion crea el sólido terminado.

Basado en [FusionKit](https://github.com/000ZJM000/FusionKit) (MIT), de Jeremy. Interfaz traducida y muchas funciones nuevas para nuestra rutina de robótica.

> Solo **Windows**. Funciona con Fusion personal, educativo y comercial.

## Herramientas

| Herramienta | Qué crea |
| --- | --- |
| Engranaje Cilíndrico | Engranaje recto de evolvente en sólido, con espesor y agujero |
| Engranaje Espina de Pescado | Engranaje en V (dos hélices opuestas), con opción **espejada** para formar pareja |
| Engranaje Cónico (90°) | Par piñón + corona, ejes a 90°, con agujero independiente en cada uno |
| Engranaje Sinfín | Sinfín y corona, por separado o en conjunto |
| Polea Sincronizadora | Polea dentada en sólido (GT, HTD y **XL**), con agujero y reborde opcional |
| Celosía de Aligeramiento | Recortes para reducir peso en caras planas |

Todas las ventanas muestran los **radios y diámetros** (primitivo, exterior, raíz, agujero) mientras escribe, para saber si la pieza sirve antes de crearla.

## Descargar

Elija el idioma de la interfaz del add-in y descargue el ZIP (están en la carpeta [`downloads/`](downloads)):

| Idioma | Archivo |
| --- | --- |
| Português (Brasil) | [`downloads/EasyCad-pt-BR.zip`](downloads/EasyCad-pt-BR.zip) |
| English | [`downloads/EasyCad-en.zip`](downloads/EasyCad-en.zip) |
| **Español** | [`downloads/EasyCad-es.zip`](downloads/EasyCad-es.zip) |

Cada ZIP contiene una carpeta llamada **`EasyCad`**. Esa es la carpeta que se instala. Las tres versiones son el mismo add-in en idiomas distintos, así que instale **solo una**. Las carpetas de código son `EasyCad/` (portugués), `languages/en/EasyCad/` y `languages/es/EasyCad/`.

> Si el repositorio es privado, solo pueden descargar las personas invitadas. Para compartir los ZIP con todos, haga público el repositorio o publíquelos en **Releases**.

## Instalar

1. Cierre Fusion.
2. Copie la carpeta **`EasyCad`** completa a:

   ```
   %APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns\
   ```

   (pegue esa ruta en la barra de direcciones del Explorador de archivos). El resultado debe ser `...\AddIns\EasyCad\EasyCad.py`.
3. Abra Fusion y un diseño. Vaya a **Utilidades → Scripts y Add-Ins** (`Shift+S`) → pestaña **Add-Ins**.
4. Seleccione **EasyCad** y haga clic en **Ejecutar**. Marque **Ejecutar al iniciar** para cargarlo siempre.
5. En la pestaña **Sólido** aparece el botón **EasyCad**. Haga clic, elija la herramienta y **Abrir**.

No cambie el nombre de la carpeta ni de los archivos `EasyCad.py` y `EasyCad.manifest`.

### Actualizar, cambiar de idioma o quitar

- **Actualizar / cambiar de idioma:** en Fusion, seleccione **EasyCad** en Add-Ins y haga clic en **Detener**. Cierre Fusion, sustituya la carpeta `EasyCad` por la nueva y ábralo de nuevo.
- **Quitar:** detenga el add-in, desmarque **Ejecutar al iniciar** y borre la carpeta `EasyCad`.
- **Paneles duplicados:** si antes usó las herramientas separadas de FusionKit, deténgalas en Add-Ins y desmarque **Ejecutar al iniciar**. Solo EasyCad debe quedar activo.

## Cómo usar

Todas las piezas se crean **en el origen, en el plano XY**. Después use **Mover** en Fusion para posicionarlas. Todos los valores de longitud están en **mm**.

Vea la guía completa, campo por campo, en [`docs/guia-de-uso.es.md`](docs/guia-de-uso.es.md). Resumen:

- **Engranaje Cilíndrico:** indique módulo, dientes, ángulo de presión, **Espesor** y **Agujero Central** (sin agujero, redondo con diámetro libre, hexagonal 5 mm o 7 mm). Haga clic en OK.
- **Espina de Pescado:** mismos campos, más **Ángulo de la Hélice** y **Espejada**. Para una pareja, cree una normal y otra espejada con los mismos datos.
- **Engranaje Cónico:** módulo, dientes del piñón y de la corona, ancho de cara (menor que la distancia del cono) y **un agujero para cada engranaje**.
- **Polea Sincronizadora:** elija la familia (GT, HTD o XL), el tamaño y los dientes; defina **Espesor**, agujero y, si quiere, **Con reborde**.
- **Sinfín / Celosía:** vea la guía de uso.

### Agujero hexagonal

Hexágono de **5 mm o 7 mm entre caras**, con la punta hacia arriba y un círculo de Ø0,8 mm en cada uno de los 6 vértices (alivio de esquina).

## Notas importantes

- Las medidas del perfil **XL** son valores nominales de referencia. Compruébelas con el plano del fabricante de su correa antes de fabricar.
- La espina de pescado se hace con un barrido con torsión y un espejo en el plano medio. Si la hélice sale con la mano cambiada, use **Espejada**.
- Revise siempre las piezas en Fusion antes de imprimir en 3D o mecanizar.
- Las versiones en inglés y español se tradujeron para esta publicación y no se han probado en una sesión real de Fusion. Algunos mensajes técnicos internos de las bibliotecas de polea y celosía siguen en inglés. Informe cualquier texto incorrecto en una issue.

## Problemas y sugerencias

Abra una [issue](../../issues) con: nombre de la herramienta, versión de Fusion, pasos para reproducir y el texto del error (captura del mensaje). Vea también el [historial de versiones](CHANGELOG.es.md).

## Licencia, créditos y condiciones de uso

El código está bajo licencia **MIT** (vea [`LICENSE`](LICENSE) y la carpeta [`EasyCad/licenses`](EasyCad/licenses)). Cada componente de terceros mantiene su propia licencia.

### Créditos

| Componente | Origen | Licencia |
| --- | --- | --- |
| Base del add-in (engranajes cilíndrico y cónico, sinfín, polea, celosía) | [FusionKit](https://github.com/000ZJM000/FusionKit), de Jeremy | MIT |
| Generador de engranaje cónico | Crédito a R. Marchese (indicado en el FusionKit original) | según FusionKit |
| Celosía de Aligeramiento: biblioteca pyclipper 1.4.0 | Ratajc, Treyer, Chalton | MIT |
| Celosía de Aligeramiento: biblioteca Clipper 6.4.2 (dentro de pyclipper) | Angus Johnson | Boost Software License 1.0 |
| Traducción, integración EasyCad, agujero hexagonal, espina de pescado, brida y polea XL | Robotech FTC 26914 | MIT |

Los textos completos están en `EasyCad/licenses/` y en `EasyCad/tools/lattice/_vendor/THIRD_PARTY_NOTICES.txt`.

### Condiciones de uso

Pedimos a quien use, copie o adapte EasyCad:

1. **Mantenga los créditos y la licencia.** Al redistribuir, incluya `LICENSE`, la carpeta `licenses/` y los avisos de derechos de autor, como exige la licencia MIT.
2. **Cite la fuente.** Si publica una versión propia, indique que se basa en el EasyCad de Robotech FTC 26914 y en FusionKit, con un enlace a este repositorio.
3. **Indique qué cambió.** Describa los cambios en su propio `CHANGELOG`, para que nadie confunda su versión con la original.
4. **Use otro nombre y otro logo en versiones modificadas.** El nombre "EasyCad" y el logo de Robotech FTC 26914 identifican la versión original del equipo.
5. **Sin garantía.** El add-in se ofrece "tal cual". Revise siempre las piezas en Fusion antes de imprimir o mecanizar.

Para alianzas, dudas o solicitudes de autorización, abra una [issue](../../issues) en este repositorio.
