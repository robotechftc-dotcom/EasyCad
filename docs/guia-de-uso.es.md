# Guía de uso de EasyCad

🌐 [Português](guia-de-uso.md) · [English](user-guide.en.md) · **Español**

> Esta guía es de la versión para **Fusion**. Para las otras, vea [Onshape](../onshape/README.es.md) y [SolidWorks](../solidworks/README.es.md).

Todas las longitudes están en **mm**. Las piezas se crean en el **origen, en el plano XY**; después use **Mover** para posicionarlas. Todas las ventanas tienen un cuadro **Radios (mm)** que se actualiza mientras escribe.

## Cómo abrir una herramienta

1. Pestaña **Sólido** → botón **EasyCad** (un engranaje).
2. En la ventana de la derecha, haga clic en la imagen de la herramienta.
3. Rellene los campos y haga clic en **OK**.

## Engranaje Cilíndrico

| Campo | Para qué sirve |
| --- | --- |
| Módulo (m) | Tamaño del diente. Dos engranajes que engranan necesitan el mismo módulo |
| Dientes (z) | Número de dientes |
| Ángulo de Presión (α) | Por defecto 20° |
| Coeficiente de Desplazamiento de Perfil (x) | Corrige pocos dientes (por defecto 0) |
| Juego entre Dientes (j) | Holgura para engranar sin atascarse |
| Coef. de Addendum (ha*) / Holgura en el Pie (c*) | Altura del diente sobre y bajo el primitivo |
| Radio del Pie (Rf) / de la Punta (Rt) | Redondeos |
| Espesor | Ancho del engranaje (0 crea solo el boceto) |
| Agujero Central | Vea la sección **Agujeros** (con **holgura**) |

**Distancia entre ejes** de una pareja: `m × (z1 + z2) / 2`.

## Engranaje Espina de Pescado

Mismos campos que el cilíndrico, más:

- **Ángulo de la Hélice (β):** inclinación de los dientes (por defecto 20°).
- **Espejada (mano opuesta):** invierte el sentido de la hélice.

Para formar una pareja: cree un engranaje normal y otro **espejado**, con los mismos datos. Después gire uno de ellos hasta que los dientes encajen.

## Engranaje Cónico (90°)

Crea piñón y corona ya engranados, con ejes a 90°.

- **Módulo**, **Dientes del Piñón (z1)** y **de la Corona (z2)**.
- **Ancho de Cara (b):** debe ser menor que la distancia del cono (Re), mostrada en el cuadro Radios.
- **Agujero del Piñón** y **Agujero de la Corona:** se eligen por separado, con las mismas opciones de agujero.

## Polea Sincronizadora

1. Pestaña **Básico:** elija **Familia de Perfil** (GT, HTD o XL), **Tamaño** y **Dientes**.
2. Defina **Espesor** (ancho de la parte dentada), **Agujero Central** y, si quiere, marque **Con reborde (flange) en ambos lados**.
3. Las pestañas **Canal**, **Salida** y **Resultados** tienen ajustes finos y un resumen del cálculo.

Reborde: 1,5 mm de espesor en cada lado, Ø exterior de la polea + 4 mm, con chaflán interior de 1,3 mm. El reborde se suma **por fuera** del espesor indicado.

Perfil **XL**: paso 5,08 mm, canal trapezoidal. Las medidas son nominales de referencia; compruébelas con el plano de su correa.

## Agujeros

| Agujero | Medida |
| --- | --- |
| Redondo | El diámetro que escriba |
| Hexagonal 5 mm, 7 mm, 3/8", 1/2" | **Entre caras**, punta hacia arriba, círculo de Ø0,8 mm en cada vértice |
| REX 8 mm | Hexágono de 7 mm entre caras con las esquinas en un círculo de 8 mm |
| Hub goBILDA | Centro de 14 mm + 4 agujeros de 4,15 mm en un cuadrado de 16 mm |

El agujero debe caber dentro de la raíz de la pieza; la ventana avisa si es demasiado grande.

### Holgura del agujero

- Positiva lo deja más flojo; negativa lo aprieta. Límite: -2 a +2 mm.
- Se aplica al diámetro completo (o entre caras), **no** por lado.
- **Rosca:** en el patrón Hub, -0,85 mm deja los 4 agujeros en 3,3 mm para que el tornillo M4 abra su propia rosca. El centro de 14 mm no disminuye. La rosca no se dibuja.
- Cada impresora es distinta: imprima una pieza de prueba.

## Generador de correas

Crea la correa con la forma que toma montada en dos poleas.

| Campo | Para qué sirve |
| --- | --- |
| Perfil | GT2 2 mm, GT2 3 mm, HTD 3M, HTD 5M o XL |
| Dientes de la polea 1 y 2 | De 10 a 200 |
| Dientes de la correa | Hasta 400. Si no alcanza, la ventana indica el mínimo |
| Ancho de la correa | Por defecto 9 mm; mínimo 2 mm. 0 crea solo el dibujo |

La ventana muestra la **distancia entre centros** mientras escribe.

## Correa personalizada (TPU)

Anillo dentado redondo para imprimir en TPU.

| Campo | Para qué sirve |
| --- | --- |
| Perfil | Los mismos del generador |
| Dientes de la correa | De 20 a 400 |
| Ancho | Por defecto 9 mm; mínimo 2 mm |
| Holgura en los dientes | Adelgaza los dientes para encajar en la polea (por defecto 0,15 mm) |

## Distancia entre centros

Elija el sistema, el tipo de transmisión, la pieza y los dientes. Números enteros de 8 a 500.

| Sistema | Engranaje | Correa | Cadena |
| --- | --- | --- | --- |
| REV (FTC) | MOD 0,75 (plástico) y 0,8 (metal) | GT2 3 mm | #25 |
| REV (FRC) | 20DP | HTD 5M, GT2 3 mm, RT25 (0,25 in) | #25 y #35 |
| goBILDA | MOD 0,8 | HTD 5M, HTD 3M, GT2 2 mm | 8 mm |
| Personalizado | | XL (5,08 mm) | |

## Engranaje Sinfín

Crea un sinfín cilíndrico y una corona conjugada con la geometría de la GB/T 10085-2018.

1. Elija **Conjunto** (sinfín + corona con juntas rotativas), **Solo Sinfín** o **Solo Corona**.
2. Elija ZA o ZN, el sentido de la hélice y la calidad del loft (Rápida 5, Estándar 7, Alta 9, Ultra 11 secciones).
3. Indique módulo, entradas del sinfín (se recomiendan 1, 2, 4 o 6), dientes de la corona (al menos 17) y factor de diámetro q (mayor que 2,4).
4. Defina el desplazamiento de perfil x2 o una distancia entre centros a especificada, y revise las **Comprobaciones de Diseño y Parámetros de la Transmisión** antes de generar.

Ejemplo: `m = 2 mm`, `z1 = 1`, `z2 = 50`, `q = 18`, `a = 70 mm` especificada da `x2 = +1,0`, con un aviso de holgura para revisar.

## Celosía de Aligeramiento

Seleccione una cara plana, elija el modo de generación y el patrón, defina las zonas de exclusión, compruebe la vista previa y genere. La salida puede ser solo un boceto cerrado, o boceto más corte pasante o con profundidad.

## Problemas comunes

| Síntoma | Qué hacer |
| --- | --- |
| No aparece el botón EasyCad | Compruebe que el add-in está en **Ejecutar** (Shift+S → Add-Ins) |
| Aparece un panel duplicado | Detenga las herramientas antiguas de FusionKit y desmarque **Ejecutar al iniciar** |
| "Agujero demasiado grande" | Reduzca el agujero o aumente dientes/módulo |
| La hélice de la espina de pescado tiene la mano equivocada | Marque/desmarque **Espejada** |
| Error al generar | Haga una captura del mensaje y abra una issue |
