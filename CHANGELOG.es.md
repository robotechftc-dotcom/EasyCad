# Historial de versiones

## EasyCad 1.1

### Herramientas nuevas
- **Generador de correas:** correa 3D alrededor de dos poleas (GT2 2/3 mm, HTD 3M/5M, XL), ancho ajustable (0 = solo el dibujo), distancia entre centros en pantalla y el mínimo de dientes cuando no alcanza.
- **Correa personalizada (TPU):** correa redonda sólida para impresión 3D, con ancho y holgura en los dientes.
- **Distancia entre centros:** calculadora de engranajes, polea y correa o cadena para REV (FTC y FRC), goBILDA y un sistema "Personalizado" (XL). Incluye RT25 de REV FRC y GT2 2 mm de goBILDA.

### Agujeros
- Nuevos: Hexagonal 3/8", Hexagonal 1/2", REX 8 mm y Hub goBILDA (solo se hace si cabe).
- **Holgura del agujero** de -2 a +2 mm: positiva afloja, negativa aprieta (para que el tornillo abra rosca).

### Organización en Fusion
- Cada generación es un componente propio y un grupo en el historial con el mismo nombre. La Celosía no crea componente: lo que hace se nombra y agrupa.
- Documentos de tipo "Pieza": la pieza se crea sin componente, con un aviso.

### Interfaz
- Ventana nueva a la derecha, con los grupos Engranajes, Poleas y correas, Aligeramiento y Calculadora.
- Cada herramienta tiene una imagen de ejemplo; al hacer clic se abre.
- Nuevo logo (engranaje) en el botón.

### Celosía de Aligeramiento
- Pared, borde y agujeros redondos salen con la medida escrita (se quitó la limitación de la fresa).
- La unión de un agujero suelto sale de su centro, recta (horizontal o vertical), hacia el lado más cercano.
- Los ajustes guardados con la regla antigua de la fresa vuelven a los valores por defecto.

### Correcciones y avisos
- Corrección: el engranaje cónico fallaba al hacer el agujero central.
- Atención: como cada polea queda en un componente nuevo, la opción de reemplazar el boceto anterior ya no cambia la polea creada.

## EasyCad 1.0
- Add-in único para Autodesk Fusion (Windows) con el botón de Robotech y una ventana de elección de herramienta.
- Interfaz disponible en portugués, inglés y español (base: FusionKit, de Jeremy).
- Engranaje Cilíndrico en sólido: espesor, agujero (redondo, hexagonal 5 mm o 7 mm) y radios en pantalla.
- Engranaje Espina de Pescado (hélices opuestas en V), con opción espejada.
- Engranaje Cónico con agujero independiente para piñón y corona.
- Polea Sincronizadora en sólido: espesor, agujeros, reborde opcional (1,5 mm, chaflán interior de 1,3 mm) y correa XL.
- Piezas creadas en el origen, en el plano XY (sin selección de punto ni plano).
