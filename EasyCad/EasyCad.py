# -*- coding: utf-8 -*-
"""EasyCad: um único add-in do Fusion com as ferramentas de CAD da Robotech FTC 26914.

Cria o painel "EasyCad" na aba Sólido, com um botão (menu suspenso) que reúne:
  - Engrenagem Cilíndrica   (tools/spur)
  - Engrenagem Cônica       (tools/bevel)
  - Engrenagem Sem-fim      (tools/worm)
  - Polia Sincronizadora    (tools/pulley)
  - Treliça de Alívio       (tools/lattice)

Copyright (c) 2026 Robotech FTC 26914. Baseado no FusionKit, de Jeremy (MIT). Licença: veja LICENSE e a pasta "licenses".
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
MENU_TOOLTIP = "Ferramentas de CAD da Robotech FTC 26914"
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
    cmd = _fresh_command(ui, "EasyCad_Spur", "Engrenagem Cilíndrica",
                         "Gera uma engrenagem cilíndrica evolvente em sólido, com furo e espessura.",
                         os.path.join(TOOLS_DIR, "spur", "resources"))
    handler = mod.GearCommandCreatedHandler()
    cmd.commandCreated.add(handler)
    _handlers.append(handler)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Spur", None))


def _add_herringbone(ui, menu):
    mod = _load_module("rt_spur", os.path.join(TOOLS_DIR, "spur", "SpurGearGenerator.py"))
    cmd = _fresh_command(ui, "EasyCad_Herringbone", "Engrenagem Espinha de Peixe",
                         "Gera uma engrenagem espinha de peixe (duas hélices opostas), com opção espelhada.",
                         os.path.join(TOOLS_DIR, "spur", "resources"))
    handler = mod.GearCommandCreatedHandler(herringbone=True)
    cmd.commandCreated.add(handler)
    _handlers.append(handler)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Herringbone", None))


def _add_bevel(ui, menu):
    mod = _load_module("rt_bevel", os.path.join(TOOLS_DIR, "bevel", "BevelGearGenerator.py"))
    cmd = _fresh_command(ui, "EasyCad_Bevel", "Engrenagem Cônica (90°)",
                         "Gera um par de engrenagens cônicas retas com eixos a 90°.",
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
        raise RuntimeError("O comando da Engrenagem Sem-fim não foi registrado.")
    cmd.name = "Engrenagem Sem-fim"
    menu.controls.addCommand(cmd)
    _registered.append((mod.COMMAND_ID, mod))


def _add_pulley(ui, menu):
    mod = _load_module("rt_pulley", os.path.join(TOOLS_DIR, "pulley", "TimingPulleyGenerator.py"))
    mod.PANEL_IDS = []                             # a ferramenta não cria botões próprios
    mod.run(None)
    cmd = ui.commandDefinitions.itemById(mod.CMD_ID)
    if not cmd:
        raise RuntimeError("O comando da Polia Sincronizadora não foi registrado.")
    menu.controls.addCommand(cmd)
    _registered.append((mod.CMD_ID, mod))


def _add_lattice(ui, menu):
    pkg_dir = os.path.join(TOOLS_DIR, "lattice")
    _load_module("rt_lattice", os.path.join(pkg_dir, "__init__.py"), package_dir=pkg_dir)
    command = importlib.import_module("rt_lattice.command")
    cmd = _fresh_command(ui, "EasyCad_Lattice", "Treliça de Alívio",
                         "Seleciona uma face plana e gera recortes de alívio (ramificação, padrões fixos ou vigas).",
                         os.path.join(pkg_dir, "resources"))
    handler = command.CreatedHandler()
    cmd.commandCreated.add(handler)
    _handlers.append(handler)
    menu.controls.addCommand(cmd)
    _registered.append(("EasyCad_Lattice", command))


TOOL_LABELS = [
    ("EasyCad_Spur", "Engrenagem Cilíndrica"),
    ("EasyCad_Herringbone", "Engrenagem Espinha de Peixe"),
    ("EasyCad_Bevel", "Engrenagem Cônica (90°)"),
    ("ParametricWormGearGeneratorCmd", "Engrenagem Sem-fim"),
    ("TimingPulleyGenerator_Create", "Polia Sincronizadora"),
    ("EasyCad_Lattice", "Treliça de Alívio"),
]

TOOLS = [
    ("Engrenagem Cilíndrica", _add_spur),
    ("Engrenagem Espinha de Peixe", _add_herringbone),
    ("Engrenagem Cônica", _add_bevel),
    ("Engrenagem Sem-fim", _add_worm),
    ("Polia Sincronizadora", _add_pulley),
    ("Treliça de Alívio", _add_lattice),
]


# ---------------------------------------------------------------------------
# Plano B: botão único com a logo que abre uma janela com as ferramentas.
# Usado só se o Fusion não permitir promover o menu suspenso para a barra.
# ---------------------------------------------------------------------------

LAUNCHER_ID = "EasyCad_Launcher"
LAUNCH_EVENT = "EasyCad_LaunchEvent"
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
            _log("Falha ao abrir a ferramenta:\n{0}".format(traceback.format_exc()))


class _LauncherCreated(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            cmd = args.command
            cmd.okButtonText = "Abrir"
            cmd.cancelButtonText = "Fechar"
            group = cmd.commandInputs.addRadioButtonGroupCommandInput("rt_tool", "Escolha a ferramenta")
            for cmd_id, label in _launcher_items:
                group.listItems.add(label, False)
            changed = _LauncherChanged()
            cmd.inputChanged.add(changed)
            destroyed = _LauncherDestroyed()
            cmd.destroy.add(destroyed)
            _handlers.extend([changed, destroyed])
            _launcher_state["choice"] = None
        except Exception:
            _log("Falha ao montar o seletor:\n{0}".format(traceback.format_exc()))


class _LauncherChanged(adsk.core.InputChangedEventHandler):
    def notify(self, args):
        try:
            if args.input.id != "rt_tool":
                return
            group = adsk.core.RadioButtonGroupCommandInput.cast(args.input)
            for i in range(group.listItems.count):
                if group.listItems.item(i).isSelected:
                    _launcher_state["choice"] = _launcher_items[i][0]
            if _launcher_state["choice"]:
                args.firingEvent.sender.doExecute(True)   # fecha a janela e abre a ferramenta
        except Exception:
            _log("Falha ao escolher a ferramenta:\n{0}".format(traceback.format_exc()))


class _LauncherDestroyed(adsk.core.CommandEventHandler):
    def notify(self, args):
        try:
            choice = _launcher_state.get("choice")
            _launcher_state["choice"] = None
            if choice:
                adsk.core.Application.get().fireCustomEvent(LAUNCH_EVENT, choice)
        except Exception:
            _log("Falha ao abrir a ferramenta:\n{0}".format(traceback.format_exc()))


_launcher_items = []
_launcher_state = {"choice": None}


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
            _log("Não foi possível definir {0} no botão:\n{1}".format(prop, traceback.format_exc()))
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
            raise RuntimeError("A aba Sólido do espaço de trabalho Design não está disponível. "
                               "Abra um documento de design do Fusion e execute o add-in de novo.")

        old = panel.controls.itemById(MENU_ID)
        if old:
            old.deleteMe()
        menu = panel.controls.addDropDown(MENU_NAME, RES_DIR, MENU_ID)
        for label, adder in TOOLS:
            try:
                adder(ui, menu)
                _log("{0}: carregada".format(label))
            except Exception:
                _errors.append("{0}:\n{1}".format(label, traceback.format_exc()))
                _log("{0}: falhou\n{1}".format(label, traceback.format_exc()))

        # Promove o menu para a barra de ferramentas (ícone grande com a logo).
        # Feito depois de adicionar as ferramentas e em tentativas separadas.
        promoted = False
        if not USE_LAUNCHER:
            for prop in ("isPromoted", "isPromotedByDefault"):
                try:
                    setattr(menu, prop, True)
                except Exception:
                    _log("Não foi possível definir {0}:\n{1}".format(prop, traceback.format_exc()))
            try:
                promoted = bool(menu.isPromoted)
            except Exception:
                promoted = False
        if USE_LAUNCHER or not promoted:
            _log("Usando o botão com seletor de ferramentas.")
            menu.deleteMe()
            _build_launcher(ui, panel)

        if _errors:
            ui.messageBox("Algumas ferramentas do EasyCad não carregaram. As demais continuam disponíveis.\n\n"
                          + "\n\n".join(_errors))
    except Exception:
        if ui:
            ui.messageBox("O EasyCad falhou ao iniciar:\n{0}".format(traceback.format_exc()))


def stop(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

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
                _log("Falha ao parar {0}:\n{1}".format(cmd_id, traceback.format_exc()))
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
            ui.messageBox("O EasyCad falhou ao parar:\n{0}".format(traceback.format_exc()))
