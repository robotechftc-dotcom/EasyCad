"""Fusion add-in entry point. Installed folder and entry point must share this name."""
import os
import traceback
import adsk.core
from . import command

# Fusion UI identifiers only accept ASCII letters, digits and underscores.
COMMAND_ID = "LighteningLattice_Generate_v1"
PANEL_ID = "LighteningLattice_Panel_v1"
_handlers = []


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        workspace = ui.workspaces.itemById("FusionSolidEnvironment")
        if not workspace:
            raise RuntimeError("Espacio de trabajo Diseño no disponible. Abra primero un documento de diseño de Fusion.")
        solid_tab = workspace.toolbarTabs.itemById("SolidTab")
        if not solid_tab:
            raise RuntimeError("La pestaña Sólido no está disponible. No se pudo registrar el comando Celosía de Aligeramiento.")
        definition = ui.commandDefinitions.itemById(COMMAND_ID)
        if not definition:
            resources = os.path.join(os.path.dirname(__file__), "resources")
            definition = ui.commandDefinitions.addButtonDefinition(
                COMMAND_ID, "Celosía de Aligeramiento", "Seleccione una cara plana, zonas de exclusión y un patrón de celosía para crear perfiles cerrados para un corte por extrusión.", resources)
        # Starting again in the same session must not open multiple dialogs.
        for existing in _handlers:
            definition.commandCreated.remove(existing)
        _handlers.clear()
        handler = command.CreatedHandler()
        definition.commandCreated.add(handler)
        _handlers.append(handler)
        # Workspace.toolbarPanels.add defaults to Tools, even for the Design
        # workspace. Create through SolidTab so the visible location is explicit.
        panel = solid_tab.toolbarPanels.itemById(PANEL_ID)
        if not panel:
            legacy = workspace.toolbarPanels.itemById(PANEL_ID)
            if legacy:
                legacy_control = legacy.controls.itemById(COMMAND_ID)
                if legacy_control:
                    legacy_control.deleteMe()
                if legacy.controls.count:
                    raise RuntimeError("El panel antiguo de la Celosía de Aligeramiento contiene otros comandos. Reinicie Fusion y ejecute el add-in de nuevo.")
                legacy.deleteMe()
            panel = solid_tab.toolbarPanels.add(PANEL_ID, "Celosía de Aligeramiento")
        if not panel:
            raise RuntimeError("No se pudo crear el panel Celosía de Aligeramiento en la pestaña Sólido.")
        if not panel.controls.itemById(COMMAND_ID):
            control = panel.controls.addCommand(definition)
            if not control:
                raise RuntimeError("No se pudo crear el comando Celosía de Aligeramiento.")
            control.isPromoted = True
            control.isPromotedByDefault = True
    except Exception:
        if ui:
            ui.messageBox("La Celosía de Aligeramiento falló al cargar:\n" + traceback.format_exc())


def stop(context):
    try:
        command.close_sessions()
        ui = adsk.core.Application.get().userInterface
        workspace = ui.workspaces.itemById("FusionSolidEnvironment")
        panel = workspace.toolbarPanels.itemById(PANEL_ID) if workspace else None
        if panel:
            control = panel.controls.itemById(COMMAND_ID)
            if control:
                control.deleteMe()
            panel.deleteMe()
        definition = ui.commandDefinitions.itemById(COMMAND_ID)
        if definition:
            definition.deleteMe()
        _handlers.clear()
    except Exception:
        adsk.core.Application.get().log(traceback.format_exc())
