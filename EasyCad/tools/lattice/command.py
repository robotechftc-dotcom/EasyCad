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
    ("auto", "Automático (Ramificação, Voronoi ou Bolsões)"),
    ("fixed", "Padrões Fixos"),
    ("manual", "Desenhe o Seu (Vigas Personalizadas)"),
]
AUTO_PATTERNS = [
    ("branching", "Ramificação Biomimética (Junções em T)"),
    ("voronoi", "Voronoi Orgânico"),
    ("pocket", "Bolsão Grande com Nervuras"),
]
FIXED_PATTERNS = [
    ("hex", "Favo de Mel Hexagonal"),
    ("isogrid", "Isogrid (Hexágonos e Triângulos)"),
    ("triangle", "Triângulos Equiláteros"),
    ("square", "Grade Quadrada"),
    ("diamond", "Grade em Losango"),
    ("circle", "Furos Redondos Alternados"),
    ("slot", "Rasgos de Pontas Arredondadas"),
    ("chevron", "Chevron (Espinha de Peixe)"),
    ("cairo", "Pentágonos de Cairo"),
    ("wave", "Onda"),
    ("radial_web", "Teia Radial"),
]
MANUAL_PATTERNS = [
    ("custom", "Vigas Personalizadas a partir de Curvas do Esboço"),
]
PATTERNS = AUTO_PATTERNS + FIXED_PATTERNS + MANUAL_PATTERNS
PATTERN_TO_CATEGORY = (
    {k: "auto" for k, _ in AUTO_PATTERNS}
    | {k: "fixed" for k, _ in FIXED_PATTERNS}
    | {k: "manual" for k, _ in MANUAL_PATTERNS}
)
CORNER_STYLES = [("fillet", "Arredondamento Circular"), ("chamfer", "Chanfro Reto"),
                 ("none", "Cantos Vivos")]
GRADIENTS = [("none", "Uniforme"), ("x", "Ao longo de X: Pequeno para Grande"), ("y", "Ao longo de Y: Pequeno para Grande"),
             ("radial", "Radial: Centro Pequeno, Borda Grande"), ("attractor", "Menor Perto do Atrator")]
OUTPUTS = [("sketch", "Somente Esboço Fechado"), ("through", "Esboço + Corte Passante (Uma ou Ambas as Direções)"),
           ("blind", "Esboço + Corte com Profundidade")]
CUSTOM_AVOID_SHAPES = [("circle", "Zona de Exclusão Circular"), ("rect", "Zona de Exclusão Retangular")]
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
            raise ValueError("Abra primeiro um documento de design do Fusion.")
        if adsk.fusion.Sketch.cast(getattr(self.app, "activeEditObject", None)):
            raise ValueError("Clique em Concluir Esboço antes de selecionar uma face plana para os recortes.")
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
        command.okButtonText = "Gerar"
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
            box.formattedText = "<i>Adicione uma zona de exclusão personalizada usando os controles acima.</i>"
            return
        lines = []
        for idx, item in enumerate(self.custom_avoids_data, 1):
            if item["shape"] == "circle":
                lines.append(f"{idx}. Círculo, centro ({_fmt_num(item['x'])}, {_fmt_num(item['y'])}) "
                             f"R={_fmt_num(item['w'])} mm, expansão = {_fmt_num(item['margin'])} mm")
            else:
                lines.append(f"{idx}. Retângulo, centro ({_fmt_num(item['x'])}, {_fmt_num(item['y'])}) "
                             f"{_fmt_num(item['w'])}×{_fmt_num(item['h'])} mm, expansão = {_fmt_num(item['margin'])} mm")
        box.formattedText = "<br>".join(lines)

    def create_dialog(self, c):
        root = self.command.commandInputs
        basic = root.addTabCommandInput("basic_tab", "Treliça").children
        protect = root.addTabCommandInput("protect_tab", "Zonas de Exclusão / Reforço").children
        advanced = root.addTabCommandInput("advanced_tab", "Gradação / Qualidade").children
        output = root.addTabCommandInput("output_tab", "Saída / Reuso").children

        self.text(basic, "intro", "<b>Treliça de Alívio</b> &nbsp; Selecione uma face plana → Escolha um modo de geração → Defina zonas de exclusão e parâmetros → Gerar", 2)
        self.select(basic, "face", "Face Plana Alvo", ["PlanarFaces"], True, 1,
                    "Selecione uma face plana, inclusive faces em montagens. Furos existentes são protegidos automaticamente.")
        init_cat = PATTERN_TO_CATEGORY.get(c.pattern, "auto")
        init_auto = c.pattern if init_cat == "auto" else "branching"
        init_fixed = c.pattern if init_cat == "fixed" else "hex"
        self.dropdown(basic, "pattern_category", "Modo de Geração", PATTERN_CATEGORIES, init_cat)
        self.dropdown(basic, "pattern_auto", "Padrão Automático", AUTO_PATTERNS, init_auto)
        self.dropdown(basic, "pattern_fixed", "Padrão Fixo", FIXED_PATTERNS, init_fixed)
        self.select(basic, "dividers", "Vigas Personalizadas (Curvas de Esboço ou Arestas)", ["SketchCurves", "Edges"],
                    tooltip="Selecione curvas de esboço ou arestas do modelo na face para dividi-la em vigas personalizadas e acabar os cantos.")
        self.value(basic, "divider_width", "Largura da Viga Personalizada", "mm", c.divider_width,
                   "Largura total de material mantido ao longo da linha de centro de cada viga selecionada.")
        self.value(basic, "pitch", "Espaçamento das Células", "mm", c.pitch)
        self.value(basic, "density", "Multiplicador de Densidade", "", c.density,
                   "1 mantém o espaçamento original. 2 dá cerca do dobro de células por unidade de área. Espaçamento real = espaçamento das células / √multiplicador.")
        self.value(basic, "web", "Espessura Mínima da Alma", "mm", c.web,
                   "Material mínimo restante entre os furos. A gradação e a área aberta alvo só podem aumentá-lo.")
        self.register(basic.addIntegerSpinnerCommandInput("seed", "Semente Aleatória", 0, 2147483647, 1, c.seed))
        self.value(basic, "border", "Largura da Borda", "mm", c.border)
        self.value(basic, "hole_margin", "Largura de Proteção de Furos Existentes", "mm", c.hole_margin)
        self.dropdown(basic, "corner_style", "Estilo dos Cantos", CORNER_STYLES, c.corner_style)
        self.value(basic, "fillet", "Raio de Arredondamento / Tamanho do Chanfro", "mm", c.fillet,
                   "Arredondamentos circulares usam entidades SketchArc nativas do Fusion. Chanfros retos criam cantos chanfrados. Para arredondamentos em CNC, informe o raio da ferramenta.")
        self.value(basic, "angle", "Rotação da Treliça", "deg", c.angle)
        self.value(basic, "offset_x", "Deslocamento em X", "mm", c.offset_x)
        self.value(basic, "offset_y", "Deslocamento em Y", "mm", c.offset_y)
        self.boolean(basic, "partial", "Cortar Células Parciais no Contorno", c.partial,
                     "Desativado, só são mantidos os furos inteiramente dentro da área disponível.")

        self.text(protect, "protect_help", "Use entradas coplanares com a face alvo. Selecione perfis ou curvas de esboço fechados, ou informe dimensões e coordenadas para zonas de exclusão personalizadas abaixo.", 3)
        self.boolean(protect, "protect_holes", "Proteger Furos Existentes Automaticamente", c.protect_holes,
                     "Desative para omitir o anel extra de proteção ao redor dos furos existentes.")
        self.select(protect, "avoid", "Regiões de Exclusão", ["PlanarFaces", "Profiles"], tooltip="Selecione uma ou mais faces coplanares ou perfis de esboço fechados.")
        self.select(protect, "avoid_curves", "Exclusões por Curva", ["Edges", "SketchCurves"],
                    tooltip="Selecione linhas, círculos ou splines. Curvas fechadas podem proteger toda a região interna.")
        self.boolean(protect, "fill_closed_avoid_curves", "Preencher Exclusões de Curvas Fechadas",
                     c.fill_closed_avoid_curves,
                     "Ativado, protege a região preenchida dentro de uma curva fechada e a expande para fora. Caso contrário, protege uma faixa ao redor do contorno.")
        self.value(protect, "avoid_margin", "Expansão de Face, Região Fechada e Ponto", "mm", c.avoid_margin)
        self.value(protect, "avoid_curve_margin", "Largura da Exclusão por Curva em Cada Lado", "mm", c.avoid_curve_margin,
                   "Largura da faixa em cada lado de uma curva aberta ou de uma curva fechada sem preenchimento.")
        self.select(protect, "avoid_points", "Exclusões por Ponto", ["Vertices", "SketchPoints"])
        self.value(protect, "point_radius", "Raio Base de Proteção do Ponto", "mm", c.point_radius,
                   "Raio final de proteção do ponto = raio base + expansão da exclusão.")
        self.select(protect, "ribs", "Caminhos de Reforço", ["Edges", "SketchCurves"],
                    tooltip="Mantém nervuras ao longo dos caminhos selecionados, inclusive círculos, splines e caminhos que se cruzam.")
        self.value(protect, "rib_width", "Espessura da Nervura de Reforço", "mm", c.rib_width)
        self.select(protect, "overrides", "Caminhos de Espessamento Local", ["Edges", "SketchCurves"])
        self.value(protect, "override_width", "Largura Total Local da Alma", "mm", c.override_width,
                   "Mantém metade da largura total em cada lado da curva. Selecione uma aresta do perímetro para espessar a borda localmente.")
        self.boolean(protect, "ignore_construction", "Ignorar Linhas de Construção em Nervuras e Divisores", c.ignore_construction)
        self.boolean(protect, "bridge_islands", "Conectar Ilhas Protegidas à Borda", c.bridge_islands,
                     "Conecta anéis internos protegidos e regiões de exclusão à borda com nervuras curtas, para reduzir material isolado após o corte.")
        self.boolean(protect, "optimal_truss", "Conexões de Treliça para Distribuição de Carga", c.optimal_truss,
                     "Conecta as exclusões e os anéis de proteção de furos internos com treliças triangulares e distribui nervuras de ancoragem pela borda.")
        self.value(protect, "truss_width", "Largura da Nervura da Treliça", "mm", c.truss_width,
                   "Largura das nervuras da treliça. Elas se fundem aos anéis protegidos e aos arredondamentos dos cantos.")

        self.dropdown(protect, "custom_avoid_shape", "Forma da Exclusão Personalizada", CUSTOM_AVOID_SHAPES, "circle")
        self.value(protect, "custom_avoid_x", "Deslocamento X do Centro em Relação ao Centro da Face", "mm", 0.0)
        self.value(protect, "custom_avoid_y", "Deslocamento Y do Centro em Relação ao Centro da Face", "mm", 0.0)
        self.value(protect, "custom_avoid_w", "Raio / Largura do Retângulo", "mm", 10.0)
        self.value(protect, "custom_avoid_h", "Altura do Retângulo", "mm", 10.0)
        self.value(protect, "custom_avoid_margin", "Expansão da Exclusão Personalizada", "mm", 2.0)
        self.button(protect, "add_custom_avoid", "Adicionar Exclusão Personalizada")
        self.button(protect, "undo_custom_avoid", "Remover Última Exclusão")
        self.button(protect, "clear_custom_avoids", "Limpar Exclusões Personalizadas")
        self.text(protect, "custom_avoids_list", "", 3)

        self.dropdown(advanced, "gradient", "Gradação do Tamanho dos Furos", GRADIENTS, c.gradient)
        self.value(advanced, "gradient_strength", "Intensidade da Gradação (0–0.95)", "", c.gradient_strength)
        self.select(advanced, "attractors", "Atrator da Gradação", ["Vertices", "SketchPoints"])
        self.value(advanced, "attractor_radius", "Raio de Influência do Atrator", "mm", c.attractor_radius)
        self.value(advanced, "reinforcement", "Espessura Extra da Alma Perto das Exclusões", "mm", c.reinforcement,
                   "Adiciona espessura à alma perto das exclusões, diminuindo com a distância. Use 0 para desativar.")
        self.value(advanced, "reinforcement_distance", "Distância de Redução da Espessura", "mm", c.reinforcement_distance)
        self.value(advanced, "target_open", "Área Aberta Alvo % (0 = Desligado)", "", c.target_open,
                   "Ajusta o tamanho dos furos dentro dos limites de espaçamento das células e espessura mínima da alma. Se o alvo for inalcançável, mostra o máximo possível.")
        self.value(advanced, "min_width", "Largura Mínima do Furo", "mm", c.min_width)
        self.value(advanced, "min_area", "Área Mínima do Furo (mm²)", "", c.min_area)
        self.value(advanced, "tolerance", "Tolerância da Curva", "mm", c.tolerance,
                   "Tolerância de amostragem do contorno. O motor de geometria reserva uma margem extra de três vezes este valor. Valores menores aumentam a complexidade do esboço.")
        self.value(advanced, "aspect", "Proporção do Rasgo", "", c.aspect)
        self.register(advanced.addIntegerSpinnerCommandInput("relaxation", "Iterações de Relaxamento do Voronoi", 0, 4, 1, c.relaxation))
        self.select(advanced, "seeds", "Pontos Voronoi Personalizados", ["Vertices", "SketchPoints"],
                    tooltip="Deixe em branco para pontos aleatórios com semente, ou selecione pelo menos dois pontos distintos para usá-los como pontos fixos.")
        self.register(advanced.addIntegerSpinnerCommandInput("max_cells", "Número Máximo de Células", 100, 10000, 100, c.max_cells))

        self.dropdown(output, "output", "Modo de Saída", OUTPUTS, "sketch")
        self.value(output, "depth", "Profundidade do Corte", "mm", 3)
        self.boolean(output, "flip", "Inverter Direção do Corte com Profundidade", False)
        self.boolean(output, "smooth", "Criar Arcos e Círculos Nativos", True,
                     "Usa entidades de arco e círculo do Fusion no esboço. Desativado, a saída usa segmentos de reta.")
        self.boolean(output, "lock_sketch", "Fixar Curvas do Esboço", c.lock_sketch,
                     "Desative para acelerar a resolução do esboço com muitos furos. Ative para evitar arrastos acidentais.")
        self.register(output.addStringValueInput("name", "Nome do Esboço", "Treliça de Alívio"))
        self.boolean(output, "export_dxf", "Exportar DXF", False)
        self.boolean(output, "export_svg", "Exportar SVG", False)
        self.boolean(output, "export_report", "Exportar Configurações e Estatísticas como JSON", False)
        self.select(output, "recipe", "Carregar Esboço de Treliça Existente", ["Sketches"], maximum=1,
                    tooltip="Selecione um esboço feito por este add-in e carregue-o. Ajuste as configurações para gerar uma nova versão mantendo o esboço anterior e os recursos posteriores.")
        self.button(output, "load_recipe", "Carregar Configurações do Esboço e Seleções de Origem")
        self.button(output, "detach_snapshot", "Limpar Instantâneo de Geometria Carregado")
        self.button(output, "import_preset", "Importar Predefinição JSON")
        self.button(output, "export_preset", "Salvar Predefinição JSON")
        self.text(output, "reuse_help", "O esboço guarda suas configurações e um instantâneo da geometria. Carregue-os para gerar uma nova versão. Se o modelo de origem mudar, selecione novamente a face e as exclusões para amostrar de novo.", 3)

        self.boolean(root, "auto_preview", "Pré-visualização Automática em Wireframe", True,
                     "Em treliças complexas, desative as atualizações automáticas e clique em Atualizar Pré-visualização quando quiser. A pré-visualização não adiciona entidades ao esboço.")
        self.button(root, "refresh", "Atualizar Pré-visualização / Calcular Área Aberta")
        self.text(root, "stats", "Selecione uma face plana para começar.", 5)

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
            raise ValueError("Selecione primeiro um esboço criado pela Treliça de Alívio.")
        sketch = self.inputs["recipe"].selection(0).entity
        data = settings.recipe_from_sketch(sketch)
        config = settings.config_from_dict(data["config"])
        faces = self.design.findEntityByToken(data["face_token"])
        face = next((adsk.fusion.BRepFace.cast(item) for item in faces
                     if adsk.fusion.BRepFace.cast(item)), None)
        if not face:
            raise ValueError("A face alvo original não foi encontrada. Limpe o instantâneo e selecione novamente a face e as exclusões.")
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
        self.status("As configurações e o <b>instantâneo de geometria</b> foram carregados. Gerar criará uma nova versão do esboço."
                    "Se a geometria de origem mudou, limpe o instantâneo e selecione-a novamente." +
                    (" Algumas seleções de origem não foram encontradas. Você ainda pode gerar a partir do instantâneo salvo." if missing else ""))

    def _add_custom_avoid(self):
        shape = self.choice("custom_avoid_shape", CUSTOM_AVOID_SHAPES)
        x = round(self.inputs["custom_avoid_x"].value * 10.0, 4)
        y = round(self.inputs["custom_avoid_y"].value * 10.0, 4)
        w = round(self.inputs["custom_avoid_w"].value * 10.0, 4)
        h = round(self.inputs["custom_avoid_h"].value * 10.0, 4)
        margin = round(self.inputs["custom_avoid_margin"].value * 10.0, 4)
        if w <= 0 or (shape == "rect" and h <= 0):
            raise ValueError("O raio, a largura e a altura da exclusão personalizada devem ser positivos.")
        if margin < 0:
            raise ValueError("A expansão da exclusão personalizada não pode ser negativa.")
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
                self.status("Instantâneo de geometria limpo. As seleções atuais serão amostradas.")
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
                path = self.file_dialog(False, "Importar Configurações da Treliça", "json")
                if path:
                    self.apply_config(settings.load_preset(path))
                return
            if key == "export_preset":
                config = self.read_config()
                path = self.file_dialog(True, "Salvar Configurações da Treliça", "json", "lattice-preset.json")
                if path:
                    settings.save_preset(path, config)
                    self.status("Predefinição salva.")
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
                    self.status("A seleção mudou. A pré-visualização agora amostra a geometria atual.")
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
            raise ValueError("Selecione a face plana alvo.")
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
        message = (f"<b>{len(result.holes)} furos</b> &nbsp; Área aberta <b>{result.open_percent:.1f}%</b><br>"
                   f"Área líquida da face {result.face_area:.1f} mm² &nbsp; Área cortada {result.removed_area:.1f} mm²<br>"
                   f"{result.candidates} células candidatas &nbsp; Tempo de cálculo {result.elapsed:.2f} s"
                   + (f" &nbsp; Grupos de treliça: {len(result.truss_paths)} " if getattr(result, "truss_paths", None) else ""))
        if self.snapshot:
            message += "<br>Usando o instantâneo de geometria salvo. Amostre de novo se o modelo de origem mudar."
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
        stage = "Calculando a geometria"
        try:
            self.clear_preview()
            progress = self.ui.createProgressDialog()
            progress.isCancelButtonShown = True
            progress.show("Treliça de Alívio", "Calculando e gerando perfis fechados… %p%", 0, 100, 0)
            last_ui = [time.monotonic()]

            def check_cancel(force_events=False):
                now = time.monotonic()
                if force_events or now - last_ui[0] >= 0.15:
                    last_ui[0] = now
                    adsk.doEvents()
                    if progress.wasCancelled:
                        raise Cancelled("Geração cancelada.")

            self.busy = True
            config, face, frame, scene, result = self.calculate(check_cancel)
            progress.progressValue = 20

            def update(index, count):
                now = time.monotonic()
                if now - last_ui[0] >= 0.15 or index + 1 == count:
                    progress.progressValue = 20 + int(70 * index / max(1, count))
                    check_cancel(force_events=True)

            stage = "Criando o esboço"
            name = self.inputs["name"].value.strip() or "Treliça de Alívio"
            with rt_agrupar.Peca(self.design, name, componente=False):
                sketch = fg.write_sketch(self.design, face, frame, result, config, name,
                                         self.inputs["smooth"].value, update)
                settings.attach_recipe(sketch, face, config, scene, self.selections())
                mode = self.choice("output", OUTPUTS)
                if mode != "sketch":
                    stage = "Cortando por extrusão"
                    fg.cut_sketch(self.design, sketch, face.body, frame, result, mode,
                                  self.inputs["depth"].value * 10, self.inputs["flip"].value, face)

            progress.progressValue = 100
            progress.hide()
            progress = None
            try:
                settings.save_settings(config)
            except OSError as exc:
                log(f"Falha ao salvar as preferências: {exc}")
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
                            self.ui.messageBox(f"Esboço gerado. A exportação falhou: {exc}", "Treliça de Alívio")
            if result.warnings:
                self.ui.messageBox("Geração concluída.\n\n" + "\n".join(result.warnings), "Treliça de Alívio")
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
            adsk.core.Application.get().userInterface.messageBox(str(exc), "Treliça de Alívio")


def close_sessions():
    for session in list(_sessions):
        session.clear_preview()
    _sessions.clear()
