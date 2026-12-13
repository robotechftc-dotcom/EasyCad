# Guía de uso de EasyCad

🌐 [Português](guia-de-uso.md) · [English](user-guide.en.md) · **Español**

Todas las longitudes están en **mm**. Las piezas se crean en el **origen, en el plano XY**; después use **Mover** para posicionarlas. Todas las ventanas tienen un cuadro **Radios (mm)** que se actualiza mientras escribe.

## Cómo abrir una herramienta

1. Pestaña **Sólido** → botón **EasyCad** (logo de Robotech).
2. Marque la herramienta en la lista y haga clic en **Abrir**.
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
| Agujero Central | Sin agujero, Redondo (diámetro libre), Hexagonal 5 mm o Hexagonal 7 mm |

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

## Agujero hexagonal

Hexágono de 5 o 7 mm **entre caras**, con la punta hacia arriba y un círculo de Ø0,8 mm en cada vértice. El agujero debe caber en la raíz de la pieza: la ventana avisa si queda demasiado grande.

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
