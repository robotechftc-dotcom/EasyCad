# EasyCad para Onshape

🌐 [Português](README.md) · [English](README.en.md) · **Español** · [Volver a la página de EasyCad](../README.es.md)

EasyCad funciona dentro de Onshape, en el navegador. Sirve en Windows, Mac, Linux y Chromebook, y no se instala nada en la computadora: copia un código y lo pega en un documento suyo.

**Necesita:** una cuenta de [Onshape](https://www.onshape.com). No hace falta saber programar. Las ventanas están solo en **portugués**; la tabla de herramientas explica cada una.

## 1. Copiar el código

1. Abra el **[código de EasyCad](https://github.com/WinTechLib/EasyCad/raw/main/onshape/EasyCad-Onshape.fs)**. Aparecerá una página solo de texto.
2. Pulse `Ctrl + A` para seleccionar todo y `Ctrl + C` para copiar. En Mac, use `Cmd`.

## 2. Pegarlo en Onshape

1. En Onshape, haga clic en **Create → Document** y póngale el nombre **EasyCad**.
2. En la esquina inferior izquierda, haga clic en **+** y elija **Create Feature Studio**.
3. Haga clic dentro del área de código, pulse `Ctrl + A` y después `Ctrl + V`. El código pegado debe **reemplazar todo** lo que había.
4. Haga clic en **Commit**, arriba.

## 3. Usar

1. Abra la pestaña **Part Studio 1**, en la parte de abajo de la pantalla.
2. Al final de la barra de herramientas, haga clic en el icono **`{}`** con una flechita. Ahí aparecen las 9 herramientas de EasyCad.
3. Elija **Engrenagem Cilindrica (EasyCad)**, deje los valores que ya vienen y confirme con **✓**.

✅ **Funcionó si** el engranaje apareció en el centro de la pantalla.

> **¿Medidas en pulgadas?** Cambie las unidades del documento a **milímetro** en el menú del documento, en **Workspace units**.

Para cambiar una pieza después, haga doble clic en ella en la lista de features, a la izquierda. Cambie los dientes o el agujero y se rehace.

## 4. Usar en otros documentos

1. En el documento EasyCad, haga clic en **Create version** y póngale un nombre, como `EasyCad 1.0`.
2. En el otro documento, abra el Part Studio y haga clic en el botón de **agregar custom features**, al final de la barra.
3. En **Other documents**, busque su documento **EasyCad** y haga clic en las herramientas. Quedan en la barra.

## Herramientas

| Herramienta | Para qué sirve |
| --- | --- |
| Engrenagem Cilindrica | Engranaje de dientes rectos: módulo 0,75 (REV), 0,8 (goBILDA y REV), 1, 20DP o personalizado |
| Engrenagem Espinha de Peixe | Dientes en V. Para una pareja, cree uno normal y otro espejado (**Espelhada**) |
| Engrenagem Conica 90 | Piñón y corona ya engranados, con agujeros separados |
| Engrenagem Sem-fim | Sinfín y corona, para mucha reducción |
| Polia Sincronizadora | Polea GT2, HTD o XL, con rebordes opcionales |
| Gerador de Correias | Correa alrededor de dos poleas. Muestra la distancia y marca los dos centros |
| Correia Personalizada TPU | Correa redonda para imprimir en TPU |
| Distancia entre Centros | Engranaje, correa o cadena, con piezas REV y goBILDA |
| Trelica de Alivio | Recorta una cara plana, con 14 patrones |

**Correa con poleas:** cree primero el **Gerador de Correias**. Después cree cada **Polia Sincronizadora**, con el mismo perfil y los mismos dientes, y en el campo **Centro** haga clic en uno de los puntos marcados por la correa. Los dientes salen alineados.

**Agujeros y holgura:** son los mismos de Fusion. Vea la [tabla de agujeros](../README.es.md#qué-agujero-elegir).

## Problemas comunes

| Qué pasa | Cómo resolverlo |
| --- | --- |
| No aparece el icono `{}` | Compruebe que hizo clic en **Commit**. Si la ventana es estrecha, agrándela, porque el icono está al final de la barra |
| El código muestra un error después de pegarlo | Borre todo y péguelo de nuevo. La primera línea debe ser `FeatureScript 3149;` y solo puede aparecer una vez |
| Las herramientas no aparecen en otro documento | La lista solo muestra lo que está en una **versión** guardada. Haga el paso 4 |
| "O furo não cabe" (el agujero no cabe) | Reduzca el agujero o aumente los dientes |

¿No se resolvió? [Abra una issue](https://github.com/WinTechLib/EasyCad/issues) con una captura de toda la pantalla.

## Actualizar

Copie el código nuevo, péguelo sobre el antiguo en el mismo Feature Studio y haga clic en **Commit**. Para que el cambio llegue a otros documentos, cree otra versión y actualice la referencia en ellos.

## Qué se probó

La geometría se probó en Onshape: medidas comparadas con la versión de Fusion, pares engranados sin invasión y los 14 patrones de la celosía. Las ventanas del engranaje cilíndrico, la polea y el generador de correas se usaron en pantalla; las de las otras herramientas, todavía no. Revise la pieza e imprima una prueba antes de fabricar.

Respecto a Fusion, la celosía no tiene exportación DXF/SVG, porcentaje de aligeramiento ni modelos listos.
