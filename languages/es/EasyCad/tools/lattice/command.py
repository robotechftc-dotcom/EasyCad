"""Native Fusion command dialog and event lifecycle."""
from dataclasses import asdict, fields
import html
import json
import math
from pathlib import Path
import time
import rt_agrupar
import traceback
import adsk.core
import adsk.fusion
from . import fusion_geometry as fg
from . import settings
from .lib.engine import Config, Cancelled, generate, make_domain_full, parse_custom_avoids
from .lib.exporters import write_svg, write_dxf, write_report

PATTERN_CATEGORIES = [
    ("auto", "Automático (Ramificación, Voronoi o Bolsillos)"),
    ("fixed", "Patrones Fijos"),
    ("manual", "Dibuje el Suyo (Vigas Personalizadas)"),
]
AUTO_PATTERNS = [
    ("branching", "Ramificación Biomimética (Uniones en T)"),
    ("voronoi", "Voronoi Orgánico"),
    ("pocket", "Bolsillo Grande con Nervios"),
]
FIXED_PATTERNS = [
    ("hex", "Panal Hexagonal"),
    ("isogrid", "Isogrid (Hexágonos y Triángulos)"),
    ("triangle", "Triángulos Equiláteros"),
    ("square", "Rejilla Cuadrada"),
    ("diamond", "Rejilla en Rombo"),
    ("circle", "Agujeros Redondos Alternados"),
    ("slot", "Ranuras de Puntas Redondeadas"),
    ("chevron", "Chevron (Espina de Pescado)"),
    ("cairo", "Pentágonos de El Cairo"),
    ("wave", "Onda"),
    ("radial_web", "Telaraña Radial"),
]
MANUAL_PATTERNS = [
    ("custom", "Vigas Personalizadas a partir de Curvas del Boceto"),
]
PATTERNS = AUTO_PATTERNS + FIXED_PATTERNS + MANUAL_PATTERNS
PATTERN_TO_CATEGORY = (
    {k: "auto" for k, _ in AUTO_PATTERNS}
    | {k: "fixed" for k, _ in FIXED_PATTERNS}
    | {k: "manual" for k, _ in MANUAL_PATTERNS}
)
CORNER_STYLES = [("fillet", "Redondeo Circular"), ("chamfer", "Chaflán Recto"),
                 ("none", "Esquinas Vivas")]
GRADIENTS = [("none", "Uniforme"), ("x", "A lo largo de X: Pequeño a Grande"), ("y", "A lo largo de Y: Pequeño a Grande"),
             ("radial", "Radial: Centro Pequeño, Borde Grande"), ("attractor", "Menor Cerca del Atractor")]
OUTPUTS = [("sketch", "Solo Boceto Cerrado"), ("through", "Boceto + Corte Pasante (Una o Ambas Direcciones)"),
           ("blind", "Boceto + Corte con Profundidad")]
CUSTOM_AVOID_SHAPES = [("circle", "Zona de Exclusión Circular"), ("rect", "Zona de Exclusión Rectangular")]
LENGTHS = {"pitch", "web", "border", "hole_margin", "avoid_margin", "avoid_curve_margin",
           "point_radius", "rib_width", "override_width", "divider_width", "truss_width",
           "offset_x", "offset_y", "fillet", "min_width", "tolerance",
           "attractor_radius", "reinforcement", "reinforcement_distance"}
SELECTION_KEYS = ("dividers", "avoid", "avoid_curves", "avoid_points",
                  "ribs", "overrides", "seeds", "attractors")
_DOMAIN_KEYS = ("border", "hole_margin", "avoid_margin", "avoid_curve_margin", "point_radius",
                "rib_width", "override_width", "divider_width", "tolerance",
                "optimal_truss", "truss_width",
                "ignore_construction", "protect_holes", "fill_closed_avoid_curves",
                "custom_avoids")
_sessions = []


def log(message):
    try:
        adsk.core.Application.get().log(str(message))
    except Exception:
        pass


def _fmt_num(value):
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    return text if text and text != "-0" else "0"


class CommandHandler(adsk.core.CommandEventHandler):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def notify(self, args):
        self.callback(args)


class InputHandler(adsk.core.InputChangedEventHandler):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def notify(self, args):
        self.callback(args)


class ValidateHandler(adsk.core.ValidateInputsEventHandler):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def notify(self, args):
        self.callback(args)


class Session:
    def __init__(self, command):
        self.app = adsk.core.Application.get()
        self.ui = self.app.userInterface
        self.design = adsk.fusion.Design.cast(self.app.activeProduct)
        if not self.design:
            raise ValueError("Abra primero un documento de diseño de Fusion.")
        if adsk.fusion.Sketch.cast(getattr(self.app, "activeEditObject", None)):
            raise ValueError("Haga clic en Finalizar Boceto antes de seleccionar una cara plana para los recortes.")
        self.command = command
        self.inputs = {}
        self.handlers = []
        self.preview_group = None
        self.selection_revision = 0
        self.scene_cache_key = None
        self.scene_cache = None
        self.domain_cache_key = None
        self.domain_cache = None
        self.cache_key = None
        self.cache = None
        self.busy = False
        self.loading = False
        self.snapshot = None
        self.snapshot_face = None
        self.snapshot_sketch = None
        self.loaded_source_tokens = {}
        self.custom_avoids_data = []
        self.create_dialog(settings.load_settings())
        self.listen(command.inputChanged, InputHandler(self.changed))
        self.listen(command.validateInputs, ValidateHandler(self.validate))
        self.listen(command.executePreview, CommandHandler(self.preview))
        self.listen(command.execute, CommandHandler(self.execute))
        self.listen(command.destroy, CommandHandler(self.destroy))
        command.setDialogInitialSize(490, 760)
        command.setDialogMinimumSize(430, 560)
        command.okButtonText = "Generar"
        _sessions.append(self)

    def listen(self, event, handler):
        event.add(handler)
        self.handlers.append(handler)

    def register(self, item, tooltip=""):
        self.inputs[item.id] = item
        if tooltip:
            item.tooltip = tooltip
        return item

    def text(self, parent, key, text, rows=2):
        return self.register(parent.addTextBoxCommandInput(key, "", text, rows, True))

    def select(self, parent, key, label, filters, required=False, maximum=0, tooltip=""):
        item = self.register(parent.addSelectionInput(key, label, tooltip or label), tooltip)
        for selection_filter in filters:
            item.addSelectionFilter(selection_filter)
        item.setSelectionLimits(1 if required else 0, maximum)
        return item

    def boolean(self, parent, key, label, value, tooltip=""):
        return self.register(parent.addBoolValueInput(key, label, True, "", value), tooltip)

    def button(self, parent, key, label):
        resources = str(Path(__file__).resolve().parent / "resources")
        item = self.register(parent.addBoolValueInput(key, label, False, resources, False))
        item.text = label
        return item

    def value(self, parent, key, label, units, value, tooltip=""):
        expression = f"{_fmt_num(value)} {units}" if units else _fmt_num(value)
        return self.register(parent.addValueInput(key, label, units,
                                                  adsk.core.ValueInput.createByString(expression)), tooltip)

    def dropdown(self, parent, key, label, options, selected):
        item = self.register(parent.addDropDownCommandInput(key, label,
                            adsk.core.DropDownStyles.TextListDropDownStyle))
        for value, name in options:
            item.listItems.add(name, value == selected, "")
        return item

    def refresh_custom_avoids_ui(self):
        box = self.inputs.get("custom_avoids_list")
        if not box:
            return
        if not self.custom_avoids_data:
            box.formattedText = "<i>Añada una zona de exclusión personalizada con los controles de arriba.</i>"
            return
        lines = []
        for idx, item in enumerate(self.custom_avoids_data, 1):
            if item["shape"] == "circle":
                lines.append(f"{idx}. Círculo, centro ({_fmt_num(item['x'])}, {_fmt_num(item['y'])}) "
                             f"R={_fmt_num(item['w'])} mm, expansión = {_fmt_num(item['margin'])} mm")
            else:
                lines.append(f"{idx}. Rectángulo, centro ({_fmt_num(item['x'])}, {_fmt_num(item['y'])}) "
                             f"{_fmt_num(item['w'])}×{_fmt_num(item['h'])} mm, expansión = {_fmt_num(item['margin'])} mm")
        box.formattedText = "<br>".join(lines)

    def create_dialog(self, c):
        root = self.command.commandInputs
        basic = root.addTabCommandInput("basic_tab", "Celosía").children
        protect = root.addTabCommandInput("protect_tab", "Zonas de Exclusión / Refuerzo").children
        advanced = root.addTabCommandInput("advanced_tab", "Gradación / Calidad").children
        output = root.addTabCommandInput("output_tab", "Salida / Reutilización").children

        self.text(basic, "intro", "<b>Celosía de Aligeramiento</b> &nbsp; Seleccione una cara plana → Elija un modo de generación → Defina zonas de exclusión y parámetros → Generar", 2)
        self.select(basic, "face", "Cara Plana de Destino", ["PlanarFaces"], True, 1,
                    "Seleccione una cara plana, incluidas las caras de ensamblajes. Los agujeros existentes se protegen automáticamente.")
        init_cat = PATTERN_TO_CATEGORY.get(c.pattern, "auto")
        init_auto = c.pattern if init_cat == "auto" else "branching"
        init_fixed = c.pattern if init_cat == "fixed" else "hex"
        self.dropdown(basic, "pattern_category", "Modo de Generación", PATTERN_CATEGORIES, init_cat)
        self.dropdown(basic, "pattern_auto", "Patrón Automático", AUTO_PATTERNS, init_auto)
        self.dropdown(basic, "pattern_fixed", "Patrón Fijo", FIXED_PATTERNS, init_fixed)
        self.select(basic, "dividers", "Vigas Personalizadas (Curvas de Boceto o Aristas)", ["SketchCurves", "Edges"],
                    tooltip="Seleccione curvas de boceto o aristas del modelo sobre la cara para dividirla en vigas personalizadas y rematar las esquinas.")
        self.value(basic, "divider_width", "Ancho de la Viga Personalizada", "mm", c.divider_width,
                   "Ancho total de material que se mantiene a lo largo de la línea central de cada viga seleccionada.")
        self.value(basic, "pitch", "Espaciado de las Celdas", "mm", c.pitch)
        self.value(basic, "density", "Multiplicador de Densidad", "", c.density,
                   "1 mantiene el espaciado original. 2 da aproximadamente el doble de celdas por unidad de área. Espaciado real = espaciado de celdas / √multiplicador.")
        self.value(basic, "web", "Espesor Mínimo del Alma", "mm", c.web,
                   "Material mínimo que queda entre los agujeros. La gradación y el área abierta objetivo solo pueden aumentarlo.")
        self.register(basic.addIntegerSpinnerCommandInput("seed", "Semilla Aleatoria", 0, 2147483647, 1, c.seed))
        self.value(basic, "border", "Ancho del Borde", "mm", c.border)
        self.value(basic, "hole_margin", "Ancho de Protección de Agujeros Existentes", "mm", c.hole_margin)
        self.dropdown(basic, "corner_style", "Estilo de las Esquinas", CORNER_STYLES, c.corner_style)
        self.value(basic, "fillet", "Radio de Redondeo / Tamaño del Chaflán", "mm", c.fillet,
                   "Los redondeos circulares usan entidades SketchArc nativas de Fusion. Los chaflanes rectos crean esquinas biseladas. Para redondeos en CNC, indique el radio de la herramienta.")
        self.value(basic, "angle", "Rotación de la Celosía", "deg", c.angle)
        self.value(basic, "offset_x", "Desplazamiento en X", "mm", c.offset_x)
        self.value(basic, "offset_y", "Desplazamiento en Y", "mm", c.offset_y)
        self.boolean(basic, "partial", "Cortar Celdas Parciales en el Contorno", c.partial,
                     "Desactivado, solo se mantienen los agujeros completamente dentro del área disponible.")

        self.text(protect, "protect_help", "Use entradas coplanares con la cara de destino. Seleccione perfiles o curvas de boceto cerrados, o indique dimensiones y coordenadas para zonas de exclusión personalizadas abajo.", 3)
        self.boolean(protect, "protect_holes", "Proteger Agujeros Existentes Automáticamente", c.protect_holes,
                     "Desactive para omitir el anillo extra de protección alrededor de los agujeros existentes.")
        self.select(protect, "avoid", "Regiones de Exclusión", ["PlanarFaces", "Profiles"], tooltip="Seleccione una o más caras coplanares o perfiles de boceto cerrados.")
        self.select(protect, "avoid_curves", "Exclusiones por Curva", ["Edges", "SketchCurves"],
                    tooltip="Seleccione líneas, círculos o splines. Las curvas cerradas pueden proteger toda la región interior.")
        self.boolean(protect, "fill_closed_avoid_curves", "Rellenar Exclusiones de Curvas Cerradas",
                     c.fill_closed_avoid_curves,
                     "Activado, protege la región rellena dentro de una curva cerrada y la expande hacia fuera. Si no, protege una franja alrededor del contorno.")
        self.value(protect, "avoid_margin", "Expansión de Cara, Región Cerrada y Punto", "mm", c.avoid_margin)
        self.value(protect, "avoid_curve_margin", "Ancho de la Exclusión por Curva a Cada Lado", "mm", c.avoid_curve_margin,
                   "Ancho de la franja a cada lado de una curva abierta o de una curva cerrada sin relleno.")
        self.select(protect, "avoid_points", "Exclusiones por Punto", ["Vertices", "SketchPoints"])
        self.value(protect, "point_radius", "Radio Base de Protección del Punto", "mm", c.point_radius,
                   "Radio final de protección del punto = radio base + expansión de la exclusión.")
        self.select(protect, "ribs", "Trayectos de Refuerzo", ["Edges", "SketchCurves"],
                    tooltip="Mantiene nervios a lo largo de los trayectos seleccionados, incluidos círculos, splines y trayectos que se cruzan.")
        self.value(protect, "rib_width", "Espesor del Nervio de Refuerzo", "mm", c.rib_width)
        self.select(protect, "overrides", "Trayectos de Engrosamiento Local", ["Edges", "SketchCurves"])
        self.value(protect, "override_width", "Ancho Total Local del Alma", "mm", c.override_width,
                   "Mantiene la mitad del ancho total a cada lado de la curva. Seleccione una arista del perímetro para engrosar el borde localmente.")
        self.boolean(protect, "ignore_construction", "Ignorar Líneas de Construcción en Nervios y Divisores", c.ignore_construction)
        self.boolean(protect, "bridge_islands", "Conectar Islas Protegidas al Borde", c.bridge_islands,
                     "Conecta anillos interiores protegidos y regiones de exclusión al borde con nervios cortos, para reducir el material aislado tras el corte.")
        self.boolean(protect, "optimal_truss", "Conexiones de Celosía para Distribución de Carga", c.optimal_truss,
                     "Conecta las exclusiones y los anillos de protección de agujeros interiores con celosías triangulares y distribuye nervios de anclaje por el borde.")
        self.value(protect, "truss_width", "Ancho del Nervio de la Celosía", "mm", c.truss_width,
                   "Ancho de los nervios de la celosía. Se funden con los anillos protegidos y los redondeos de las esquinas.")

        self.dropdown(protect, "custom_avoid_shape", "Forma de la Exclusión Personalizada", CUSTOM_AVOID_SHAPES, "circle")
        self.value(protect, "custom_avoid_x", "Desplazamiento X del Centro Respecto al Centro de la Cara", "mm", 0.0)
        self.value(protect, "custom_avoid_y", "Desplazamiento Y del Centro Respecto al Centro de la Cara", "mm", 0.0)
        self.value(protect, "custom_avoid_w", "Radio / Ancho del Rectángulo", "mm", 10.0)
        self.value(protect, "custom_avoid_h", "Alto del Rectángulo", "mm", 10.0)
        self.value(protect, "custom_avoid_margin", "Expansión de la Exclusión Personalizada", "mm", 2.0)
        self.button(protect, "add_custom_avoid", "Añadir Exclusión Personalizada")
        self.button(protect, "undo_custom_avoid", "Quitar Última Exclusión")
        self.button(protect, "clear_custom_avoids", "Borrar Exclusiones Personalizadas")
        self.text(protect, "custom_avoids_list", "", 3)

        self.dropdown(advanced, "gradient", "Gradación del Tamaño de los Agujeros", GRADIENTS, c.gradient)
        self.value(advanced, "gradient_strength", "Intensidad de la Gradación (0–0.95)", "", c.gradient_strength)
        self.select(advanced, "attractors", "Atractor de la Gradación", ["Vertices", "SketchPoints"])
        self.value(advanced, "attractor_radius", "Radio de Influencia del Atractor", "mm", c.attractor_radius)
        self.value(advanced, "reinforcement", "Espesor Extra del Alma Cerca de las Exclusiones", "mm", c.reinforcement,
                   "Añade espesor al alma cerca de las exclusiones, disminuyendo con la distancia. Use 0 para desactivar.")
        self.value(advanced, "reinforcement_distance", "Distancia de Reducción del Espesor", "mm", c.reinforcement_distance)
        self.value(advanced, "target_open", "Área Abierta Objetivo % (0 = Desactivado)", "", c.target_open,
                   "Ajusta el tamaño de los agujeros dentro de los límites de espaciado de celdas y espesor mínimo del alma. Si el objetivo es inalcanzable, muestra el máximo posible.")
        self.value(advanced, "min_width", "Ancho Mínimo del Agujero", "mm", c.min_width)
        self.value(advanced, "min_area", "Área Mínima del Agujero (mm²)", "", c.min_area)
        self.value(advanced, "tolerance", "Tolerancia de la Curva", "mm", c.tolerance,
                   "Tolerancia de muestreo del contorno. El motor de geometría reserva un margen extra de tres veces este valor. Valores menores aumentan la complejidad del boceto.")
        self.value(advanced, "aspect", "Proporción de la Ranura", "", c.aspect)
        self.register(advanced.addIntegerSpinnerCommandInput("relaxation", "Iteraciones de Relajación de Voronoi", 0, 4, 1, c.relaxation))
        self.select(advanced, "seeds", "Puntos Voronoi Personalizados", ["Vertices", "SketchPoints"],
                    tooltip="Déjelo en blanco para puntos aleatorios con semilla, o seleccione al menos dos puntos distintos para usarlos como puntos fijos.")
        self.register(advanced.addIntegerSpinnerCommandInput("max_cells", "Número Máximo de Celdas", 100, 10000, 100, c.max_cells))

        self.dropdown(output, "output", "Modo de Salida", OUTPUTS, "sketch")
        self.value(output, "depth", "Profundidad del Corte", "mm", 3)
        self.boolean(output, "flip", "Invertir Dirección del Corte con Profundidad", False)
        self.boolean(output, "smooth", "Crear Arcos y Círculos Nativos", True,
                     "Usa entidades de arco y círculo de Fusion en el boceto. Desactivado, la salida usa segmentos de recta.")
        self.boolean(output, "lock_sketch", "Fijar Curvas del Boceto", c.lock_sketch,
                     "Desactive para acelerar la resolución del boceto con muchos agujeros. Active para evitar arrastres accidentales.")
        self.register(output.addStringValueInput("name", "Nombre del Boceto", "Celosía de Aligeramiento"))
        self.boolean(output, "export_dxf", "Exportar DXF", False)
        self.boolean(output, "export_svg", "Exportar SVG", False)
        self.boolean(output, "export_report", "Exportar Configuración y Estadísticas como JSON", False)
        self.select(output, "recipe", "Cargar Boceto de Celosía Existente", ["Sketches"], maximum=1,
                    tooltip="Seleccione un boceto hecho por este add-in y cárguelo. Ajuste la configuración para generar una nueva versión conservando el boceto anterior y las operaciones posteriores.")
        self.button(output, "load_recipe", "Cargar Configuración del Boceto y Selecciones de Origen")
        self.button(output, "detach_snapshot", "Borrar Instantánea de Geometría Cargada")
        self.button(output, "import_preset", "Importar Preajuste JSON")
        self.button(output, "export_preset", "Guardar Preajuste JSON")
        self.text(output, "reuse_help", "El boceto guarda su configuración y una instantánea de la geometría. Cárguelos para generar una nueva versión. Si el modelo de origen cambia, vuelva a seleccionar la cara y las exclusiones para muestrear de nuevo.", 3)

        self.boolean(root, "auto_preview", "Vista Previa Automática en Alambre", True,
                     "En celosías complejas, desactive las actualizaciones automáticas y haga clic en Actualizar Vista Previa cuando quiera. La vista previa no añade entidades al boceto.")
        self.button(root, "refresh", "Actualizar Vista Previa / Calcular Área Abierta")
        self.text(root, "stats", "Seleccione una cara plana para empezar.", 5)

        self.custom_avoids_data = parse_custom_avoids(c.custom_avoids)
        self.refresh_custom_avoids_ui()
        self.toggle_inputs()

    def choice(self, key, options):
        return options[self.inputs[key].selectedItem.index][0]

    def current_category(self):
        return self.choice("pattern_category", PATTERN_CATEGORIES)

    def current_pattern(self):
        category = self.current_category()
        if category == "auto":
            return self.choice("pattern_auto", AUTO_PATTERNS)
        if category == "fixed":
            return self.choice("pattern_fixed", FIXED_PATTERNS)
        return "custom"

    def select_pattern(self, pattern):
        category = PATTERN_TO_CATEGORY.get(pattern, "auto")
        cat_item = self.inputs["pattern_category"]
        cat_idx = next(i for i, p in enumerate(PATTERN_CATEGORIES) if p[0] == category)
        cat_item.listItems.item(cat_idx).isSelected = True
        if category == "auto":
            idx = next(i for i, p in enumerate(AUTO_PATTERNS) if p[0] == pattern)
            self.inputs["pattern_auto"].listItems.item(idx).isSelected = True
        elif category == "fixed":
            idx = next(i for i, p in enumerate(FIXED_PATTERNS) if p[0] == pattern)
            self.inputs["pattern_fixed"].listItems.item(idx).isSelected = True

    def read_config(self):
        values = {}
        for f in fields(Config):
            key = f.name
            if key == "custom_avoids":
                values[key] = (json.dumps(self.custom_avoids_data, ensure_ascii=False)
                               if self.custom_avoids_data else "")
                continue
            if key == "pattern":
                values[key] = self.current_pattern()
                continue
            item = self.inputs[key]
            if key == "corner_style":
                value = self.choice(key, CORNER_STYLES)
            elif key == "gradient":
                value = self.choice(key, GRADIENTS)
            else:
                value = item.value
                if key in LENGTHS:
                    value = round(value * 10.0, 6)
                elif key == "angle":
                    value = round(value * 180.0 / math.pi, 6)
                elif isinstance(value, float):
                    value = round(value, 6)
            values[key] = value
        config = Config(**values)
        config.validate()
        return config

    def apply_config(self, config):
        self.loading = True
        try:
            for key, value in asdict(config).items():
                if key == "custom_avoids":
                    self.custom_avoids_data = parse_custom_avoids(value)
                    self.refresh_custom_avoids_ui()
                    continue
                if key == "pattern":
                    self.select_pattern(value)
                    continue
                item = self.inputs[key]
                if key in ("corner_style", "gradient"):
                    options = CORNER_STYLES if key == "corner_style" else GRADIENTS
                    item.listItems.item(next(i for i, p in enumerate(options) if p[0] == value)).isSelected = True
                elif key in LENGTHS:
                    item.expression = f"{_fmt_num(value)} mm"
                elif key == "angle":
                    item.expression = f"{_fmt_num(value)} deg"
                elif isinstance(value, (bool, int)):
                    item.value = value
                else:
                    item.expression = _fmt_num(value)
        finally:
            self.loading = False
        self.invalidate()
        self.toggle_inputs()

    def selections(self):
        data = {key: [self.inputs[key].selection(i).entity
                      for i in range(self.inputs[key].selectionCount)] for key in SELECTION_KEYS}
        if self.current_pattern() != "custom":
            data["dividers"] = []
        return data

    def status(self, message):
        self.inputs["stats"].formattedText = message

    def clear_preview(self):
        if self.preview_group:
            try:
                if self.preview_group.isValid:
                    self.preview_group.deleteMe()
            except RuntimeError:
                pass
            self.preview_group = None

    def invalidate(self, selection_changed=False):
        self.cache_key = None
        self.cache = None
        if selection_changed:
            self.selection_revision += 1
            self.scene_cache_key = None
            self.scene_cache = None
            self.domain_cache_key = None
            self.domain_cache = None
        self.clear_preview()

    def toggle_inputs(self):
        cat = self.current_category()
        pattern = self.current_pattern()
        gradient = self.choice("gradient", GRADIENTS)
        corner_style = self.choice("corner_style", CORNER_STYLES)
        blind = self.choice("output", OUTPUTS) == "blind"

        def _show(key, active):
            item = self.inputs[key]
            item.isVisible = active
            item.isEnabled = active

        _show("pattern_auto", cat == "auto")
        _show("pattern_fixed", cat == "fixed")
        _show("dividers", cat == "manual")
        _show("divider_width", cat == "manual")
        _show("pitch", pattern not in ("pocket", "custom"))
        _show("density", pattern not in ("pocket", "custom"))
        _show("web", pattern != "custom")
        _show("seed", pattern in ("branching", "voronoi"))
        _show("angle", pattern not in ("pocket", "custom", "voronoi"))
        _show("offset_x", pattern not in ("pocket", "custom", "voronoi", "branching"))
        _show("offset_y", pattern not in ("pocket", "custom", "voronoi", "branching"))
        _show("partial", pattern not in ("pocket", "custom", "branching"))
        _show("fillet", corner_style != "none")
        _show("hole_margin", bool(self.inputs["protect_holes"].value))
        _show("truss_width", bool(self.inputs["optimal_truss"].value))
        _show("relaxation", pattern == "voronoi")
        _show("seeds", pattern == "voronoi")
        _show("aspect", pattern == "slot")
        _show("attractors", gradient == "attractor")
        _show("attractor_radius", gradient == "attractor")
        _show("gradient_strength", gradient != "none")
        _show("custom_avoid_h", self.choice("custom_avoid_shape", CUSTOM_AVOID_SHAPES) == "rect")
        _show("depth", blind)
        _show("flip", blind)

    def file_dialog(self, save, title, extension, filename=""):
        dialog = self.ui.createFileDialog()
        dialog.title = title
        dialog.filter = f"{extension.upper()} (*.{extension})"
        dialog.initialFilename = filename
        result = dialog.showSave() if save else dialog.showOpen()
        if result != adsk.core.DialogResults.DialogOK:
            return None
        path = Path(dialog.filename)
        if save and path.suffix.lower() != "." + extension:
            path = path.with_suffix("." + extension)
        return str(path)

    def load_recipe(self):
        if not self.inputs["recipe"].selectionCount:
            raise ValueError("Seleccione primero un boceto creado por la Celosía de Aligeramiento.")
        sketch = self.inputs["recipe"].selection(0).entity
        data = settings.recipe_from_sketch(sketch)
        config = settings.config_from_dict(data["config"])
        faces = self.design.findEntityByToken(data["face_token"])
        face = next((adsk.fusion.BRepFace.cast(item) for item in faces
                     if adsk.fusion.BRepFace.cast(item)), None)
        if not face:
            raise ValueError("No se encontró la cara de destino original. Borre la instantánea y vuelva a seleccionar la cara y las exclusiones.")
        self.loading = True
        missing = []
        try:
            self.inputs["face"].clearSelection()
            self.inputs["face"].addSelection(face)
            for key in SELECTION_KEYS:
                self.inputs[key].clearSelection()
                for token in data.get("sources", {}).get(key, []):
                    entities = self.design.findEntityByToken(token) if token else []
                    if not entities or not self.inputs[key].addSelection(entities[0]):
                        missing.append(key)
            snap_data = data.get("scene_snapshot")
            self.snapshot = settings.scene_from_dict(snap_data) if snap_data else None
            self.snapshot_face = face if self.snapshot else None
            self.snapshot_sketch = sketch if self.snapshot else None
            self.loaded_source_tokens = data.get("sources", {})
        finally:
            self.loading = False
        self.invalidate(selection_changed=True)
        self.apply_config(config)
        self.status("Se cargaron la configuración y la <b>instantánea de geometría</b>. Generar creará una nueva versión del boceto."
                    "Si la geometría de origen cambió, borre la instantánea y selecciónela de nuevo." +
                    (" No se encontraron algunas selecciones de origen. Aún puede generar a partir de la instantánea guardada." if missing else ""))

    def _add_custom_avoid(self):
        shape = self.choice("custom_avoid_shape", CUSTOM_AVOID_SHAPES)
        x = round(self.inputs["custom_avoid_x"].value * 10.0, 4)
        y = round(self.inputs["custom_avoid_y"].value * 10.0, 4)
        w = round(self.inputs["custom_avoid_w"].value * 10.0, 4)
        h = round(self.inputs["custom_avoid_h"].value * 10.0, 4)
        margin = round(self.inputs["custom_avoid_margin"].value * 10.0, 4)
        if w <= 0 or (shape == "rect" and h <= 0):
            raise ValueError("El radio, el ancho y el alto de la exclusión personalizada deben ser positivos.")
        if margin < 0:
            raise ValueError("La expansión de la exclusión personalizada no puede ser negativa.")
        entry = {"shape": shape, "x": x, "y": y, "w": w, "h": h if shape == "rect" else w, "margin": margin}
        self.custom_avoids_data.append(entry)
        self.refresh_custom_avoids_ui()
        self.invalidate()

    def changed(self, args):
        if self.loading or self.busy:
            return
        key = args.input.id
        try:
            if key == "load_recipe":
                self.load_recipe()
                return
            if key == "detach_snapshot":
                self.snapshot = self.snapshot_face = self.snapshot_sketch = None
                self.invalidate(selection_changed=True)
                self.status("Instantánea de geometría borrada. Se muestrearán las selecciones actuales.")
                return
            if key == "add_custom_avoid":
                self._add_custom_avoid()
                return
            if key == "undo_custom_avoid":
                if self.custom_avoids_data:
                    self.custom_avoids_data.pop()
                    self.refresh_custom_avoids_ui()
                    self.invalidate()
                return
            if key == "clear_custom_avoids":
                if self.custom_avoids_data:
                    self.custom_avoids_data.clear()
                    self.refresh_custom_avoids_ui()
                    self.invalidate()
                return
            if key == "custom_avoid_shape":
                self.toggle_inputs()
                return
            if key == "import_preset":
                path = self.file_dialog(False, "Importar Configuración de la Celosía", "json")
                if path:
                    self.apply_config(settings.load_preset(path))
                return
            if key == "export_preset":
                config = self.read_config()
                path = self.file_dialog(True, "Guardar Configuración de la Celosía", "json", "lattice-preset.json")
                if path:
                    settings.save_preset(path, config)
                    self.status("Preajuste guardado.")
                return
            if key == "refresh":
                self.invalidate()
                self.compute_preview(force=True)
                return
            if key == "auto_preview":
                if not self.inputs[key].value:
                    self.clear_preview()
                    return
            elif key in ("face",) + SELECTION_KEYS:
                if self.snapshot:
                    self.snapshot = self.snapshot_face = self.snapshot_sketch = None
                    self.status("La selección cambió. La vista previa ahora muestrea la geometría actual.")
                self.invalidate(selection_changed=True)
                self.toggle_inputs()
                return
            if key in ("pattern_category", "pattern_auto", "pattern_fixed") or key in {f.name for f in fields(Config)}:
                self.invalidate()
            self.toggle_inputs()
        except Exception as exc:
            self.status("<b>Input:</b>" + html.escape(str(exc)))
            log(traceback.format_exc())

    def validate(self, args):
        try:
            config = self.read_config()
            valid = self.inputs["face"].selectionCount == 1
            if config.pattern == "custom":
                has_snap_beams = bool(self.snapshot and (getattr(self.snapshot, "dividers", None)
                                                         or getattr(self.snapshot, "ribs", None)))
                has_sel_beams = self.inputs["dividers"].selectionCount > 0 or self.inputs["ribs"].selectionCount > 0
                valid = valid and (has_snap_beams or has_sel_beams)
            if self.choice("gradient", GRADIENTS) == "attractor":
                valid = valid and (bool(self.snapshot and self.snapshot.attractors) or
                                   self.inputs["attractors"].selectionCount > 0)
            if self.choice("output", OUTPUTS) == "blind":
                valid = valid and self.inputs["depth"].value > 0
            args.areInputsValid = valid
        except (ValueError, RuntimeError, AttributeError):
            args.areInputsValid = False

    def calculate(self, cancel=None):
        config = self.read_config()
        if not self.inputs["face"].selectionCount:
            raise ValueError("Seleccione la cara plana de destino.")
        face = self.inputs["face"].selection(0).entity
        cfg_dict = asdict(config)
        key = (self.selection_revision, bool(self.snapshot), json.dumps(cfg_dict, sort_keys=True))
        if self.cache_key == key and self.cache:
            return self.cache

        scene_key = (self.selection_revision, bool(self.snapshot), config.pattern == "custom",
                     config.tolerance, config.ignore_construction)
        if self.scene_cache_key == scene_key and self.scene_cache:
            frame, scene = self.scene_cache
        else:
            if self.snapshot:
                frame = fg.Frame.from_face(face)
                scene = self.snapshot
            else:
                frame, scene = fg.read_scene(face, self.selections(), config)
            self.scene_cache_key = scene_key
            self.scene_cache = (frame, scene)

        domain_key = (scene_key, tuple(cfg_dict[k] for k in _DOMAIN_KEYS))
        if self.domain_cache_key == domain_key and self.domain_cache:
            domain = self.domain_cache
        else:
            domain = make_domain_full(scene, config)
            self.domain_cache_key = domain_key
            self.domain_cache = domain

        result = generate(scene, config, cancel, cached_domain=domain)
        self.cache = config, face, frame, scene, result
        self.cache_key = key
        return self.cache

    def show_stats(self, result):
        message = (f"<b>{len(result.holes)} agujeros</b> &nbsp; Área abierta <b>{result.open_percent:.1f}%</b><br>"
                   f"Área neta de la cara {result.face_area:.1f} mm² &nbsp; Área cortada {result.removed_area:.1f} mm²<br>"
                   f"{result.candidates} celdas candidatas &nbsp; Tiempo de cálculo {result.elapsed:.2f} s"
                   + (f" &nbsp; Grupos de celosía: {len(result.truss_paths)} " if getattr(result, "truss_paths", None) else ""))
        if self.snapshot:
            message += "<br>Usando la instantánea de geometría guardada. Vuelva a muestrear si el modelo de origen cambia."
        for warning in result.warnings:
            message += "<br>" + html.escape(warning)
        self.status(message)

    def compute_preview(self, force=False):
        if self.busy or not self.inputs["face"].selectionCount:
            return
        if not force and not self.inputs["auto_preview"].value:
            return
        self.busy = True
        try:
            _, face, frame, _, result = self.calculate()
            self.clear_preview()
            owner = fg.target_component(self.design, face)
            self.preview_group = fg.show_preview(owner, frame, result)
            self.show_stats(result)
            self.app.activeViewport.refresh()
        except Exception as exc:
            self.clear_preview()
            self.status("<b>Preview:</b>" + html.escape(str(exc)))
            log(traceback.format_exc())
        finally:
            self.busy = False

    def preview(self, args):
        self.compute_preview()
        # Preview graphics are not sketch output; execute must always run.
        args.isValidResult = False

    def execute(self, args):
        progress = None
        stage = "Calculando la geometría"
        try:
            self.clear_preview()
            progress = self.ui.createProgressDialog()
            progress.isCancelButtonShown = True
            progress.show("Celosía de Aligeramiento", "Calculando y generando perfiles cerrados… %p%", 0, 100, 0)
            last_ui = [time.monotonic()]

            def check_cancel(force_events=False):
                now = time.monotonic()
                if force_events or now - last_ui[0] >= 0.15:
                    last_ui[0] = now
                    adsk.doEvents()
                    if progress.wasCancelled:
                        raise Cancelled("Generación cancelada.")

            self.busy = True
            config, face, frame, scene, result = self.calculate(check_cancel)
            progress.progressValue = 20

            def update(index, count):
                now = time.monotonic()
                if now - last_ui[0] >= 0.15 or index + 1 == count:
                    progress.progressValue = 20 + int(70 * index / max(1, count))
                    check_cancel(force_events=True)

            stage = "Creando el boceto"
            name = self.inputs["name"].value.strip() or "Celosía de Aligeramiento"
            with rt_agrupar.Peca(self.design, name, componente=False):
                sketch = fg.write_sketch(self.design, face, frame, result, config, name,
                                         self.inputs["smooth"].value, update)
                settings.attach_recipe(sketch, face, config, scene, self.selections())
                mode = self.choice("output", OUTPUTS)
                if mode != "sketch":
                    stage = "Cortando por extrusión"
                    fg.cut_sketch(self.design, sketch, face.body, frame, result, mode,
                                  self.inputs["depth"].value * 10, self.inputs["flip"].value, face)

            progress.progressValue = 100
            progress.hide()
            progress = None
            try:
                settings.save_settings(config)
            except OSError as exc:
                log(f"Error al guardar las preferencias: {exc}")
            exports = [("export_dxf", "dxf", write_dxf), ("export_svg", "svg", write_svg),
                       ("export_report", "json", write_report)]
            for key, extension, writer in exports:
                if self.inputs[key].value:
                    path = self.file_dialog(True, f"Exportar {extension.upper()}", extension,
                                            "lightening-lattice." + extension)
                    if path:
                        try:
                            writer(path, result, config)
                        except OSError as exc:
                            self.ui.messageBox(f"Boceto generado. La exportación falló: {exc}", "Celosía de Aligeramiento")
            if result.warnings:
                self.ui.messageBox("Generación completada.\n\n" + "\n".join(result.warnings), "Celosía de Aligeramiento")
        except Exception as exc:
            tb = traceback.format_exc()
            settings.write_error_log(f"[{stage}] {exc}\n\n{tb}")
            args.executeFailed = True
            args.executeFailedMessage = f"[{stage}] {exc}"
            log(tb)
        finally:
            self.busy = False
            if progress:
                progress.hide()

    def destroy(self, args):
        self.clear_preview()
        if self in _sessions:
            _sessions.remove(self)
        self.handlers.clear()


class CreatedHandler(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            Session(args.command)
        except Exception as exc:
            tb = traceback.format_exc()
            settings.write_error_log(tb)
            log(tb)
            adsk.core.Application.get().userInterface.messageBox(str(exc), "Celosía de Aligeramiento")


def close_sessions():
    for session in list(_sessions):
        session.clear_preview()
    _sessions.clear()
