# -*- coding: utf-8 -*-
"""EasyCad: um único add-in do Fusion com as ferramentas de CAD da Robotech FTC 26914.

Cria o painel "EasyCad" na aba Sólido, com um botão (menu suspenso) que reúne:
  - Engranaje Cilíndrico   (tools/spur)
  - Engranaje Cónico       (tools/bevel)
  - Engranaje Sinfín      (tools/worm)
  - Polea Sincronizadora    (tools/pulley)
  - Celosía de Aligeramiento       (tools/lattice)

Copyright (c) 2026 Robotech FTC 26914. Basado en FusionKit, de Jeremy (MIT). Licencia: vea LICENSE y la carpeta "licenses".
Cada ferramenta é carregada de forma isolada: se uma falhar ao carregar, as outras continuam funcionando.
As ferramentas são baseadas no FusionKit (Jeremy, licença MIT). Veja a pasta "licenses".
"""
import importlib
import importlib.util
import os
import sys
import traceback

import adsk.core
import adsk.fusion

ADDIN_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLS_DIR = os.path.join(ADDIN_DIR, "tools")
RES_DIR = os.path.join(ADDIN_DIR, "resources")

WORKSPACE_ID = "FusionSolidEnvironment"
TAB_ID = "SolidTab"
PANEL_ID = "EasyCad_Panel"
MENU_ID = "EasyCad_Menu"
MENU_NAME = "EasyCad"
MENU_TOOLTIP = "Herramientas CAD de Robotech FTC 26914"
# True: um botão com a logo na barra que abre a lista de ferramentas (2 etapas).
# False: menu suspenso dentro do painel (3 etapas se o Fusion não promover o menu).
USE_LAUNCHER = True

_handlers = []      # mantém os handlers vivos
_registered = []    # (cmd_id, módulo ou None) para limpeza
_errors = []        # falhas ao carregar ferramentas


def _log(msg):
    try:
        print("[EasyCad] {0}".format(msg))
    except Exception:
        pass


def _load_module(name, path, package_dir=None):
    """Carrega um arquivo .py (ou pacote) com um nome único, sem depender do nome da pasta."""
    kwargs = {}
    if package_dir:
        kwargs["submodule_search_locations"] = [package_dir]
    spec = importlib.util.spec_from_file_location(name, path, **kwargs)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(name, None)
        raise
    return module


def _fresh_command(ui, cmd_id, name, tooltip, icon_dir):
    old = ui.commandDefinitions.itemById(cmd_id)
    if old:
        old.deleteMe()
    return ui.commandDefinitions.addButtonDefinition(cmd_id, name, tooltip, icon_dir)


# ---------------------------------------------------------------------------
# Ferramentas
# ---------------------------------------------------------------------------

def _add_spur(ui, menu):
    mod = _load_module("rt_spur", os.path.join(TOOLS_DIR, "spur", "SpurGearGenerator.py"))
    cmd = _fresh_command(ui, "EasyCad_Spur", "Engranaje Cilíndrico",
                         "Crea un engranaje cilíndrico de evolvente sólido, con agujero y espesor.",
                         os.path.join(TOOLS_DIR, "spur", "resources"))
    handler = mod.GearCommandCreatedHandler()
    cmd.commandCreated.add(handler)
    _handlers.append(handler)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Spur", None))


def _add_herringbone(ui, menu):
    mod = _load_module("rt_spur", os.path.join(TOOLS_DIR, "spur", "SpurGearGenerator.py"))
    cmd = _fresh_command(ui, "EasyCad_Herringbone", "Engranaje Espina de Pescado",
                         "Crea un engranaje de espina de pescado (dos hélices opuestas), con opción espejada.",
                         os.path.join(TOOLS_DIR, "spur", "resources"))
    handler = mod.GearCommandCreatedHandler(herringbone=True)
    cmd.commandCreated.add(handler)
    _handlers.append(handler)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Herringbone", None))


def _add_bevel(ui, menu):
    mod = _load_module("rt_bevel", os.path.join(TOOLS_DIR, "bevel", "BevelGearGenerator.py"))
    cmd = _fresh_command(ui, "EasyCad_Bevel", "Engranaje Cónico (90°)",
                         "Crea un par de engranajes cónicos rectos con ejes a 90°.",
                         os.path.join(TOOLS_DIR, "bevel", "resources"))
    handler = mod.BevelGearCommandCreatedHandler()
    cmd.commandCreated.add(handler)
    _handlers.append(handler)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Bevel", None))


def _add_worm(ui, menu):
    mod = _load_module("rt_worm", os.path.join(TOOLS_DIR, "worm", "WormGearGenerator.py"))
    mod.PANEL_ID = "EasyCad_NoPanel"        # a ferramenta não cria botão próprio
    mod.run({"IsApplicationStartup": True})        # registra o comando sem abrir a janela
    cmd = ui.commandDefinitions.itemById(mod.COMMAND_ID)
    if not cmd:
        raise RuntimeError("No se registró el comando del Engranaje Sinfín.")
    cmd.name = "Engranaje Sinfín"
    menu.controls.addCommand(cmd)
    _registered.append((mod.COMMAND_ID, mod))


def _add_pulley(ui, menu):
    mod = _load_module("rt_pulley", os.path.join(TOOLS_DIR, "pulley", "TimingPulleyGenerator.py"))
    mod.PANEL_IDS = []                             # a ferramenta não cria botões próprios
    mod.run(None)
    cmd = ui.commandDefinitions.itemById(mod.CMD_ID)
    if not cmd:
        raise RuntimeError("No se registró el comando de la Polea Sincronizadora.")
    menu.controls.addCommand(cmd)
    _registered.append((mod.CMD_ID, mod))


def _add_lattice(ui, menu):
    pkg_dir = os.path.join(TOOLS_DIR, "lattice")
    _load_module("rt_lattice", os.path.join(pkg_dir, "__init__.py"), package_dir=pkg_dir)
    command = importlib.import_module("rt_lattice.command")
    cmd = _fresh_command(ui, "EasyCad_Lattice", "Celosía de Aligeramiento",
                         "Selecciona una cara plana y genera recortes de aligeramiento (ramificación, patrones fijos o vigas).",
                         os.path.join(pkg_dir, "resources"))
    handler = command.CreatedHandler()
    cmd.commandCreated.add(handler)
    _handlers.append(handler)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Lattice", command))


# ---------------------------------------------------------------------------
# Correias e calculadora
# ---------------------------------------------------------------------------
def _add_belts(ui, menu):
    belt = _load_module("rt_belt", os.path.join(TOOLS_DIR, "belt", "belt.py"))
    for cmd_id, name, tip, flat in (("EasyCad_Belt", "Generador de correas", "Crea la correa 3D alrededor de dos poleas.", True),
                                    ("EasyCad_BeltTPU", "Correa personalizada (TPU)", "Correa redonda sólida para imprimir en TPU.", False)):
        cmd = _fresh_command(ui, cmd_id, name, tip, RES_DIR)
        belt.register(cmd, flat)
        menu.controls.addCommand(cmd)
        _registered.append((cmd_id, None))


class _CalcCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        show = _CalcShow()
        args.command.execute.add(show)
        _handlers.append(show)


class _CalcShow(adsk.core.CommandEventHandler):
    def notify(self, args):
        ui = adsk.core.Application.get().userInterface
        old = ui.palettes.itemById(CALC_PALETTE_ID)
        if old:
            old.deleteMe()
        page = os.path.join(RES_DIR, _launcher_page().replace("launcher", "calc")).replace("\\", "/")
        palette = ui.palettes.add(CALC_PALETTE_ID, "Distancia entre centros", page, True, True, True, 260, 520, True)
        palette.dockingState = adsk.core.PaletteDockingStates.PaletteDockStateRight


def _add_calc(ui, menu):
    cmd = _fresh_command(ui, "EasyCad_Calc", "Distancia entre centros", "Calculadora de distancia entre centros para REV y goBILDA.", RES_DIR)
    created = _CalcCreated()
    cmd.commandCreated.add(created)
    _handlers.append(created)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Calc", None))


TOOL_LABELS = [
    ("EasyCad_Spur", "Engranaje Cilíndrico"),
    ("EasyCad_Herringbone", "Engranaje Espina de Pescado"),
    ("EasyCad_Bevel", "Engranaje Cónico (90°)"),
    ("ParametricWormGearGeneratorCmd", "Engranaje Sinfín"),
    ("TimingPulleyGenerator_Create", "Polea Sincronizadora"),
    ("EasyCad_Belt", "Generador de correas"),
    ("EasyCad_BeltTPU", "Correa personalizada (TPU)"),
    ("EasyCad_Lattice", "Celosía de Aligeramiento"),
    ("EasyCad_Calc", "Distancia entre centros"),
]

TOOLS = [
    ("Engranaje Cilíndrico", _add_spur),
    ("Engranaje Espina de Pescado", _add_herringbone),
    ("Engranaje Cónico", _add_bevel),
    ("Engranaje Sinfín", _add_worm),
    ("Polea Sincronizadora", _add_pulley),
    ("Celosía de Aligeramiento", _add_lattice),
    ("Generador de correas", _add_belts),
    ("Distancia entre centros", _add_calc),
]


# ---------------------------------------------------------------------------
# Plano B: botão único com a logo que abre uma janela com as ferramentas.
# Usado só se o Fusion não permitir promover o menu suspenso para a barra.
# ---------------------------------------------------------------------------

LAUNCHER_ID = "EasyCad_Launcher"
LAUNCH_EVENT = "EasyCad_LaunchEvent"
PALETTE_ID = "EasyCad_Palette"
CALC_PALETTE_ID = "EasyCad_CalcPalette"
_launch_event = None


class _LaunchHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        try:
            cmd_id = args.additionalInfo
            ui = adsk.core.Application.get().userInterface
            cmd = ui.commandDefinitions.itemById(cmd_id)
            if cmd:
                cmd.execute()
        except Exception:
            _log("Error al abrir la herramienta:\n{0}".format(traceback.format_exc()))


class _LauncherCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            show = _LauncherShow()
            args.command.execute.add(show)
            _handlers.append(show)
        except Exception:
            _log("Error al crear el selector:\n{0}".format(traceback.format_exc()))


class _LauncherShow(adsk.core.CommandEventHandler):
    """Abre a janela (HTML) com as fotos; clicar numa foto abre a ferramenta."""

    def notify(self, args):
        try:
            ui = adsk.core.Application.get().userInterface
            _delete_palette(ui)
            page = os.path.join(RES_DIR, _launcher_page()).replace("\\", "/")
            palette = ui.palettes.add(PALETTE_ID, MENU_NAME, page, True, True, True, 230, 520, True)
            palette.dockingState = adsk.core.PaletteDockingStates.PaletteDockStateRight
            clicked = _PaletteClicked()
            palette.incomingFromHTML.add(clicked)
            _handlers.append(clicked)
        except Exception:
            _log("Error al crear el selector:\n{0}".format(traceback.format_exc()))


class _PaletteClicked(adsk.core.HTMLEventHandler):
    def notify(self, args):
        try:
            event = adsk.core.HTMLEventArgs.cast(args)
            if event.action != "abrir":
                return
            app = adsk.core.Application.get()
            palette = app.userInterface.palettes.itemById(PALETTE_ID)
            if palette:
                palette.isVisible = False
            app.fireCustomEvent(LAUNCH_EVENT, event.data)
        except Exception:
            _log("Error al elegir la herramienta:\n{0}".format(traceback.format_exc()))


def _launcher_page():
    """Página da janela com o mesmo tom do tema do Fusion (2 = azul escuro, 3 = cinza escuro)."""
    try:
        theme = adsk.core.Application.get().preferences.generalPreferences.activeUserInterfaceTheme
    except Exception:
        theme = 0
    return {2: "launcher-escuro.html", 3: "launcher-cinza.html"}.get(theme, "launcher.html")


def _delete_palette(ui):
    palette = ui.palettes.itemById(PALETTE_ID)
    if palette:
        palette.deleteMe()


_launcher_items = []


def _build_launcher(ui, panel):
    """Cria o botão com a logo (promovido) que abre o seletor de ferramentas."""
    global _launch_event
    del _launcher_items[:]
    for cmd_id, label in TOOL_LABELS:
        if ui.commandDefinitions.itemById(cmd_id):
            _launcher_items.append((cmd_id, label))
    cmd = _fresh_command(ui, LAUNCHER_ID, MENU_NAME, MENU_TOOLTIP, RES_DIR)
    created = _LauncherCreated()
    cmd.commandCreated.add(created)
    _handlers.append(created)
    app = adsk.core.Application.get()
    try:
        app.unregisterCustomEvent(LAUNCH_EVENT)
    except Exception:
        pass
    _launch_event = app.registerCustomEvent(LAUNCH_EVENT)
    handler = _LaunchHandler()
    _launch_event.add(handler)
    _handlers.append(handler)
    control = panel.controls.addCommand(cmd)
    for prop in ("isPromoted", "isPromotedByDefault"):
        try:
            setattr(control, prop, True)
        except Exception:
            _log("No se pudo definir {0} en el botón:\n{1}".format(prop, traceback.format_exc()))
    _registered.append((LAUNCHER_ID, None))


# ---------------------------------------------------------------------------
# Ciclo de vida
# ---------------------------------------------------------------------------

def _get_panel(ui, create):
    workspace = ui.workspaces.itemById(WORKSPACE_ID)
    if not workspace:
        return None
    tab = workspace.toolbarTabs.itemById(TAB_ID)
    if not tab:
        return None
    panel = tab.toolbarPanels.itemById(PANEL_ID)
    if not panel and create:
        panel = tab.toolbarPanels.add(PANEL_ID, MENU_NAME)
    return panel


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        del _handlers[:], _registered[:], _errors[:]

        panel = _get_panel(ui, True)
        if not panel:
            raise RuntimeError("La pestaña Sólido del espacio de trabajo Diseño no está disponible. "
                               "Abra un documento de diseño de Fusion y ejecute el add-in de nuevo.")

        old = panel.controls.itemById(MENU_ID)
        if old:
            old.deleteMe()
        menu = panel.controls.addDropDown(MENU_NAME, RES_DIR, MENU_ID)
        _load_module("rt_agrupar", os.path.join(TOOLS_DIR, "agrupar.py"))
        for label, adder in TOOLS:
            try:
                adder(ui, menu)
                _log("{0}: cargada".format(label))
            except Exception:
                _errors.append("{0}:\n{1}".format(label, traceback.format_exc()))
                _log("{0}: falló\n{1}".format(label, traceback.format_exc()))

        # Promove o menu para a barra de ferramentas (ícone grande com a logo).
        # Feito depois de adicionar as ferramentas e em tentativas separadas.
        promoted = False
        if not USE_LAUNCHER:
            for prop in ("isPromoted", "isPromotedByDefault"):
                try:
                    setattr(menu, prop, True)
                except Exception:
                    _log("No se pudo definir {0}:\n{1}".format(prop, traceback.format_exc()))
            try:
                promoted = bool(menu.isPromoted)
            except Exception:
                promoted = False
        if USE_LAUNCHER or not promoted:
            _log("Usando el botón con selector de herramientas.")
            menu.deleteMe()
            _build_launcher(ui, panel)

        if _errors:
            ui.messageBox("Algunas herramientas de EasyCad no se cargaron. Las demás siguen disponibles.\n\n"
                          + "\n\n".join(_errors))
    except Exception:
        if ui:
            ui.messageBox("EasyCad no pudo iniciarse:\n{0}".format(traceback.format_exc()))


def stop(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        _delete_palette(ui)
        if ui.palettes.itemById(CALC_PALETTE_ID):
            ui.palettes.itemById(CALC_PALETTE_ID).deleteMe()

        panel = _get_panel(ui, False)
        if panel:
            menu = panel.controls.itemById(MENU_ID)
            if menu:
                menu.deleteMe()
            if panel.controls.count == 0:
                panel.deleteMe()

        try:
            app.unregisterCustomEvent(LAUNCH_EVENT)
        except Exception:
            pass

        for cmd_id, module in list(_registered):
            try:
                if module is not None and hasattr(module, "stop"):
                    module.stop(None)
                elif module is not None and hasattr(module, "close_sessions"):
                    module.close_sessions()
            except Exception:
                _log("Error al detener {0}:\n{1}".format(cmd_id, traceback.format_exc()))
            cmd = ui.commandDefinitions.itemById(cmd_id)
            if cmd:
                cmd.deleteMe()

        for name in [n for n in list(sys.modules)
                     if n.startswith("rt_") or n in ("tpg", "worm_math", "worm_builder", "gear_builder",
                                                       "doc_intent", "worm_phase")
                     or n.startswith("tpg.")]:
            sys.modules.pop(name, None)
        del _handlers[:], _registered[:]
    except Exception:
        if ui:
            ui.messageBox("EasyCad no pudo detenerse:\n{0}".format(traceback.format_exc()))
