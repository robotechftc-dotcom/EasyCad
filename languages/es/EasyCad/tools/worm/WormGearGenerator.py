"""
WormGearGenerator.py - Fusion entry point for the parametric worm gear generator.

The worm uses a helical sweep cut. The wheel uses a loft of conjugate sections and a circular cut pattern.
Based on GB/T 10085-2018.
"""

import sys
import os
import math
import rt_agrupar
import traceback
import importlib

import adsk.core
import adsk.fusion

# Put the absolute add-in path first on sys.path.
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir in sys.path:
    sys.path.remove(current_dir)
sys.path.insert(0, current_dir)


def reload_submodules():
    """Reload submodules so Fusion uses the current workspace files instead of cached modules from an older path."""
    if current_dir in sys.path:
        sys.path.remove(current_dir)
    sys.path.insert(0, current_dir)

    # Invalidate the importlib directory cache. The bytecode cache checks only mtime and size,
    # so rapid file edits can leave a reload using stale bytecode.
    importlib.invalidate_caches()

    for mod in ["doc_intent", "worm_phase", "gear_builder", "worm_builder", "worm_math"]:
        if mod in sys.modules:
            del sys.modules[mod]

    import worm_math
    import worm_builder
    import gear_builder
    import doc_intent
    import worm_phase
    return worm_math, worm_builder, gear_builder, doc_intent, worm_phase


# Initial module imports.
worm_math, worm_builder, gear_builder, doc_intent, worm_phase = reload_submodules()

from worm_math import WormGearMath
from worm_builder import build_worm
from gear_builder import build_worm_wheel

COMMAND_ID = "ParametricWormGearGeneratorCmd"
COMMAND_NAME = "Generador de Engranaje Sinfín"
COMMAND_DESCRIPTION = "Genera sólidos de sinfín y corona, o un conjunto engranado, usando la GB/T 10085 y secciones conjugadas en loft."
WORKSPACE_ID = "FusionSolidEnvironment"
PANEL_ID = "SolidCreatePanel"

# Keep global event handlers alive so Fusion UI events continue to fire.
# Each command instance registers its own handlers. Release them when the command closes
# so the handler list does not grow with each use.
handlers = []

# Store the last live validation failure for display in the dialog.
_last_calc_error = ""


class WormGearCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def __init__(self):
        super().__init__()
        self._batch = []

    def notify(self, args: adsk.core.CommandCreatedEventArgs):
        try:
            cmd = args.command
            # The API property is spelled isExecutedWhenPreEmpted, with an uppercase E.
            # Fusion silently ignored assignments to the misspelled property.
            try:
                cmd.isExecutedWhenPreEmpted = False
            except Exception:
                pass

            # Register lifecycle and input handlers owned by this instance.
            # Release them when the instance is destroyed.
            self._batch = []

            def _reg(event, handler_obj):
                event.add(handler_obj)
                self._batch.append(handler_obj)
                handlers.append(handler_obj)

            _reg(cmd.execute, WormGearCommandExecuteHandler())
            _reg(cmd.inputChanged, WormGearInputChangedHandler())
            _reg(cmd.validateInputs, WormGearValidateInputsHandler())
            _reg(cmd.destroy, WormGearCommandDestroyHandler(self))

            inputs = cmd.commandInputs

            # Dialog introduction.
            intro = inputs.addTextBoxCommandInput(
                "intro_text", "", "", 3, True
            )
            intro.isFullWidth = True
            intro.formattedText = (
                "<b>Generador Paramétrico de Engranaje Sinfín</b> usa la geometría de la GB/T 10085-2018 para generar "
                "un sinfín cilíndrico de la longitud especificada y un sólido de corona conjugada.<br>"
                "Las Comprobaciones de Diseño se actualizan a medida que edita los campos. "
                "La generación se interrumpe e informa del motivo cuando la validación falla."
            )

            # =================================================================
            # Group 1: Generation Setup
            # =================================================================
            grp_target = inputs.addGroupCommandInput("grp_target", "Configuración de la Generación")
            grp_target.isExpanded = True
            gt = grp_target.children

            drop_target = gt.addDropDownCommandInput(
                "target_comp", "Generar", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_target.listItems.add("Conjunto (Sinfín + Corona con Juntas Rotativas)", True)
            drop_target.listItems.add("Solo Corona", False)
            drop_target.listItems.add("Solo Sinfín", False)
            drop_target.tooltip = (
                "El conjunto coloca las piezas en ejes cruzados a 90° y añade juntas rotativas y un vínculo de movimiento basado en la relación de transmisión.\n"
                "Solo Corona y Solo Sinfín generan un único sólido."
            )

            drop_profile = gt.addDropDownCommandInput(
                "worm_type", "Perfil del Sinfín", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_profile.listItems.add("ZA Arquimediano (Perfil Axial Recto)", True)
            drop_profile.listItems.add("ZN (Perfil Normal Recto)", False)
            drop_profile.tooltip = (
                "ZA usa perfil axial recto y ángulo de presión axial estándar de 20°. Es la opción habitual en la GB/T 10085.\n"
                "ZN usa perfil normal recto y ángulo de presión normal estándar de 20°.\n"
                "Ambos barren una herramienta de sección normal a lo largo de una hélice. El barrido es exacto para ZN y una aproximación por sección normal para ZA."
            )

            drop_dir = gt.addDropDownCommandInput(
                "direction", "Sentido de la Hélice", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_dir.listItems.add("Hélice a la Derecha (Común)", True)
            drop_dir.listItems.add("Hélice a la Izquierda", False)
            drop_dir.tooltip = (
                "El sentido de la hélice del sinfín también define la dirección del hueco de los dientes de la corona y\n"
                "el sentido del vínculo de movimiento. Ajústelo según la aplicación."
            )

            drop_quality = gt.addDropDownCommandInput(
                "quality", "Calidad del Loft de la Superficie del Diente", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_quality.listItems.add("Alta (9 Secciones, Recomendado)", True)
            drop_quality.listItems.add("Ultra (11 Secciones)", False)
            drop_quality.listItems.add("Estándar (7 Secciones)", False)
            drop_quality.listItems.add("Rápida (5 Secciones)", False)
            drop_quality.tooltip = (
                "Secciones en loft del hueco conjugado del diente a lo largo del ancho de cara de la corona.\n"
                "Más secciones dan una superficie más lisa, pero tardan más en generarse.\n"
                "Para muchos dientes (z2 cerca de 120), pruebe primero la opción Rápida."
            )

            # =================================================================
            # Group 2: Basic Parameters (GB/T 10085)
            # =================================================================
            grp_basic = inputs.addGroupCommandInput("grp_basic", "Parámetros Básicos (GB/T 10085)")
            grp_basic.isExpanded = True
            gb = grp_basic.children

            inp_module = gb.addValueInput(
                "module", "Módulo m", "mm", adsk.core.ValueInput.createByString("2.0 mm")
            )
            inp_module.tooltip = "Módulo axial mx = m. Serie estándar: 1, 1.25, 1.6, 2, 2.5, 3.15, 4, 5, 6.3, 8, 10 mm."

            inp_z1 = gb.addIntegerSpinnerCommandInput("z1", "Entradas del Sinfín z1", 1, 6, 1, 1)
            inp_z1.tooltip = (
                "Número de entradas (filetes) del sinfín. Relación i = z2 / z1.\n"
                "Valores recomendados: 1, 2, 4 y 6. Una sola entrada favorece el autobloqueo; más entradas mejoran el rendimiento."
            )

            inp_z2 = gb.addIntegerSpinnerCommandInput("z2", "Dientes de la Corona z2", 17, 120, 1, 30)
            inp_z2.tooltip = (
                "Use al menos 17 dientes en la corona para evitar un socavado severo.\n"
                "La GB/T 10085 recomienda 28–80 dientes."
            )

            inp_q = gb.addFloatSpinnerCommandInput("q", "Factor de Diámetro q", "", 6.0, 25.0, 0.5, 10.0)
            inp_q.tooltip = (
                "q = d1 / m define el diámetro primitivo del sinfín y el ángulo de avance γ = arctan(z1 / q).\n"
                "q debe ser mayor que 2.4 para mantener positivo el diámetro de raíz del sinfín.\n"
                "Valores recomendados: 6.3, 7.1, 8, 9, 10, 11.2, 12.5, 14, 16, 18, 20, 22.4, 25.\n"
                "Una q mayor aumenta la rigidez y reduce el ángulo de avance."
            )

            inp_alpha = gb.addValueInput(
                "alpha", "Ángulo de Presión α", "deg", adsk.core.ValueInput.createByString("20.0 deg")
            )
            inp_alpha.tooltip = "El valor estándar suele ser 20°. ZA usa el ángulo de presión axial y ZN usa el ángulo de presión normal."

            # =================================================================
            # Group 3: Center Distance and Profile Shift
            # =================================================================
            grp_dist = inputs.addGroupCommandInput("grp_dist", "Distancia entre Centros y Desplazamiento de Perfil")
            grp_dist.isExpanded = True
            gd = grp_dist.children

            drop_mode = gd.addDropDownCommandInput(
                "dist_mode", "Modo de Cálculo", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_mode.listItems.add("Calcular la Distancia entre Centros a a partir del Desplazamiento de Perfil x2", True)
            drop_mode.listItems.add("Calcular el Desplazamiento de Perfil x2 a partir de la Distancia entre Centros Especificada a", False)
            drop_mode.tooltip = (
                "Elija un modo de cálculo:\n"
                "· A partir de x2: a = 0.5·m·(q + z2 + 2·x2), útil para elegir un desplazamiento durante el diseño.\n"
                "· A partir de a: x2 = a/m − 0.5·(q + z2), útil para ajustarse a una distancia entre centros ya existente."
            )

            inp_x2 = gd.addFloatSpinnerCommandInput("x2", "Coeficiente de Desplazamiento de Perfil x2", "", -1.0, 1.0, 0.05, 0.0)
            inp_x2.tooltip = (
                "Coeficiente de desplazamiento de perfil de la corona. Rango habitual: −0.5 a +0.5.\n"
                "Un desplazamiento positivo puede evitar el socavado. Valores altos reducen la holgura entre la punta de la corona y la raíz del sinfín. Revise el informe de validación."
            )

            custom_a_input = gd.addValueInput(
                "custom_a", "Distancia entre Centros a", "mm", adsk.core.ValueInput.createByString("40.0 mm")
            )
            custom_a_input.isVisible = False
            custom_a_input.tooltip = "Distancia entre centros deseada. Valores preferentes: 40, 50, 63, 80, 100, 125, 160, 200, 250 mm."

            # =================================================================
            # Group 4: Dimensions and Finishing
            # =================================================================
            grp_struct = inputs.addGroupCommandInput("grp_struct", "Dimensiones y Acabado")
            grp_struct.isExpanded = True
            gs = grp_struct.children

            calc_init = WormGearMath(m=2.0, z1=1, z2=30, q=10.0)
            init_res = calc_init.to_dict()
            b1_init_str = f"{init_res['worm_length_b1']} mm"
            b2_init_str = f"{init_res['wheel_face_width_b2']} mm"
            chamfer_init_str = f"{init_res['wheel_chamfer_c']} mm"

            inp_b1 = gs.addValueInput("b1", "Longitud de la Rosca del Sinfín b1", "mm", adsk.core.ValueInput.createByString(b1_init_str))
            inp_b1.tooltip = (
                "Longitud total de la rosca. El sinfín es cilíndrico, sin extensiones de eje, y la longitud del modelo es igual a este valor.\n"
                "Longitud efectiva mínima estándar: b1 ≥ (11 + 0.06·z2)·m. También debe cubrir la cuerda de engrane en la garganta de la corona.\n"
                "El add-in recomienda un valor por defecto. Cambiar el módulo, el número de dientes o el desplazamiento actualiza la recomendación incluso después de una edición manual."
            )

            inp_b2 = gs.addValueInput("b2", "Ancho de Cara de la Corona b2", "mm", adsk.core.ValueInput.createByString(b2_init_str))
            inp_b2.tooltip = (
                "Ancho axial de los dientes de la corona.\n"
                "Límites estándar: b2 ≤ 0.75·da1 para z1 ≤ 2, 0.70·da1 para z1 = 3 y 0.67·da1 para z1 ≥ 4.\n"
                "Aumentar b2 adelgaza la punta de los dientes. La validación rechaza anchos por encima del límite."
            )

            inp_backlash = gs.addValueInput(
                "backlash", "Juego Normal jn", "mm", adsk.core.ValueInput.createByString("0.0 mm")
            )
            inp_backlash.tooltip = (
                "La mitad del juego se asigna a cada pieza, adelgazando los dientes para el ajuste y la lubricación.\n"
                "0 mm da juego teórico cero. La validación rechaza valores que eliminen el espesor del diente."
            )

            inp_chamfer = gs.addValueInput(
                "wheel_chamfer", "Chaflán de los Extremos de la Corona", "mm", adsk.core.ValueInput.createByString(chamfer_init_str)
            )
            inp_chamfer.tooltip = (
                "Chaflán en cada borde exterior de la corona. Por defecto es el 5% del ancho de cara.\n"
                "Debe ser menor que la mitad del ancho de cara."
            )

            inp_fillet = gs.addValueInput(
                "worm_fillet", "Redondeo de la Punta del Sinfín", "mm", adsk.core.ValueInput.createByString("0.0 mm")
            )
            inp_fillet.tooltip = (
                "Radio de redondeo de las dos aristas helicoidales de la punta del diente del sinfín. Use 0 para aristas vivas.\n"
                "El radio aplicado se limita a 0.35·m para que los redondeos no se superpongan.\n"
                "Si el redondeo y el chaflán fallan, aparece un error. Ponga el radio en 0 mm e inténtelo de nuevo."
            )

            # =================================================================
            # Group 5: Design Checks and Drive Parameters
            # =================================================================
            grp_calc = inputs.addGroupCommandInput("grp_calc", "Comprobaciones de Diseño y Parámetros de la Transmisión")
            grp_calc.isExpanded = True
            gc = grp_calc.children

            calc_box = gc.addTextBoxCommandInput("calc_display", "", "", 10, True)
            calc_box.isFullWidth = True
            calc_box.tooltip = (
                "Las comprobaciones de geometría se actualizan en vivo. Los errores en rojo impiden la generación. Los avisos en naranja permiten continuar.\n"
                "La corona usa un loft de secciones conjugadas del hueco de los dientes y un patrón circular de cortes.\n"
                "El sinfín usa un corte por barrido helicoidal."
            )

            # Populate the initial results.
            update_calculated_display(inputs)

        except Exception:
            ui = adsk.core.Application.get().userInterface
            ui.messageBox(f"No se pudo iniciar la ventana:\n{traceback.format_exc()}")


class WormGearInputChangedHandler(adsk.core.InputChangedEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args: adsk.core.InputChangedEventArgs):
        try:
            inputs = args.inputs
            changed_id = args.input.id

            # Update visibility when the center distance mode changes.
            if changed_id == "dist_mode":
                dist_mode_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("dist_mode"))
                if dist_mode_item and dist_mode_item.selectedItem:
                    is_custom_a = "Especificada" in dist_mode_item.selectedItem.name
                    inputs.itemById("x2").isVisible = not is_custom_a
                    inputs.itemById("custom_a").isVisible = is_custom_a

            # Refresh the recommended worm length and wheel face width when key mesh parameters change.
            # Include custom_a so edits in specified center distance mode also refresh
            # b1, b2, and the chamfer for the new center distance.
            if changed_id in ["module", "z1", "z2", "q", "x2", "custom_a"]:
                m_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("module"))
                z1_inp = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z1"))
                z2_inp = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z2"))
                q_inp = adsk.core.FloatSpinnerCommandInput.cast(inputs.itemById("q"))
                x2_inp = adsk.core.FloatSpinnerCommandInput.cast(inputs.itemById("x2"))
                a_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("custom_a"))
                if m_inp and z1_inp and z2_inp and q_inp:
                    m_val = m_inp.value * 10.0
                    z1_val = z1_inp.value
                    z2_val = z2_inp.value
                    q_val = q_inp.value
                    # Solve x2 from a in specified center distance mode. Otherwise read x2 directly.
                    a_mode = False
                    dist_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("dist_mode"))
                    if dist_item and dist_item.selectedItem and "Especificada" in dist_item.selectedItem.name:
                        a_mode = True
                    if a_mode:
                        x2_val = None
                        a_val = a_inp.value * 10.0 if a_inp else None
                    else:
                        x2_val = x2_inp.value if x2_inp else 0.0
                        a_val = None
                    if m_val > 0 and q_val > 0:
                        w_math, _, _, _, _ = reload_submodules()
                        temp_calc = w_math.WormGearMath(
                            m=m_val, z1=z1_val, z2=z2_val, q=q_val,
                            x2=x2_val, a=a_val
                        )
                        temp_res = temp_calc.to_dict()
                        b1_rec = temp_res["worm_length_b1"]
                        b2_rec = temp_res["wheel_face_width_b2"]

                        b1_item = adsk.core.ValueCommandInput.cast(inputs.itemById("b1"))
                        b2_item = adsk.core.ValueCommandInput.cast(inputs.itemById("b2"))
                        ch_item = adsk.core.ValueCommandInput.cast(inputs.itemById("wheel_chamfer"))
                        if b1_item:
                            b1_item.expression = f"{b1_rec:.1f} mm"
                        if b2_item:
                            b2_item.expression = f"{b2_rec:.1f} mm"
                        if ch_item:
                            ch_item.expression = f"{0.05 * b2_rec:.2f} mm"

                        custom_a_item = adsk.core.ValueCommandInput.cast(inputs.itemById("custom_a"))
                        if custom_a_item and not custom_a_item.isVisible:
                            custom_a_item.expression = f"{temp_res['center_distance_a']:.2f} mm"

            if changed_id == "b2":
                b2_item = adsk.core.ValueCommandInput.cast(inputs.itemById("b2"))
                ch_item = adsk.core.ValueCommandInput.cast(inputs.itemById("wheel_chamfer"))
                if b2_item and ch_item:
                    b2_val = b2_item.value * 10.0
                    if b2_val > 0:
                        ch_item.expression = f"{0.05 * b2_val:.2f} mm"

            update_calculated_display(inputs)
        except Exception:
            pass


class WormGearValidateInputsHandler(adsk.core.ValidateInputsEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args: adsk.core.ValidateInputsEventArgs):
        try:
            inputs = args.inputs
            m_input = adsk.core.ValueCommandInput.cast(inputs.itemById("module"))
            q_input = adsk.core.FloatSpinnerCommandInput.cast(inputs.itemById("q"))
            z2_input = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z2"))
            z1_input = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z1"))

            # Check values that can get past the spinner limits to avoid unreachable branches.
            if m_input and m_input.value <= 0:
                args.areInputsValid = False
                return
            if q_input and q_input.value <= 2.4:
                args.areInputsValid = False
                return
            if z2_input and z2_input.value < 17:
                args.areInputsValid = False
                return
            if z1_input and not (1 <= z1_input.value <= 6):
                args.areInputsValid = False
                return

            args.areInputsValid = True
        except Exception:
            args.areInputsValid = False


class WormGearCommandExecuteHandler(adsk.core.CommandEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args: adsk.core.CommandEventArgs):
        app = adsk.core.Application.get()
        ui = app.userInterface
        try:
            inputs = args.command.commandInputs

            # Read inputs. Fusion stores length.value in cm, so multiply by 10 for mm.
            m_mm = adsk.core.ValueCommandInput.cast(inputs.itemById("module")).value * 10.0
            z1 = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z1")).value
            z2 = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z2")).value
            q = adsk.core.FloatSpinnerCommandInput.cast(inputs.itemById("q")).value
            alpha_deg = math.degrees(adsk.core.ValueCommandInput.cast(inputs.itemById("alpha")).value)

            target_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("target_comp"))
            target_mode = target_item.selectedItem.name if (target_item and target_item.selectedItem) else "Conjunto"

            prof_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("worm_type"))
            worm_type = "ZN" if (prof_item and prof_item.selectedItem and "ZN" in prof_item.selectedItem.name) else "ZA"

            dir_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("direction"))
            direction = "Left" if (dir_item and dir_item.selectedItem and "Hélice a la Izquierda" in dir_item.selectedItem.name) else "Right"

            qual_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("quality"))
            qual_name = qual_item.selectedItem.name if (qual_item and qual_item.selectedItem) else ""
            # Identify the quality preset by name, independent of the displayed section count.
            if "Ultra" in qual_name:
                quality = "ultra"
            elif "Alta" in qual_name:
                quality = "fine"
            elif "Rápida" in qual_name:
                quality = "fast"
            else:
                quality = "standard"

            dist_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("dist_mode"))
            dist_mode = dist_item.selectedItem.name if (dist_item and dist_item.selectedItem) else ""
            if "Especificada" in dist_mode:
                custom_a_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("custom_a"))
                a_target = custom_a_inp.value * 10.0 if custom_a_inp else None
                x2_val = None
            else:
                x2_inp = adsk.core.FloatSpinnerCommandInput.cast(inputs.itemById("x2"))
                x2_val = x2_inp.value if x2_inp else 0.0
                a_target = None

            b1_item = inputs.itemById("b1")
            b2_item = inputs.itemById("b2")
            b1_mm = adsk.core.ValueCommandInput.cast(b1_item).value * 10.0 if b1_item else None
            b2_mm = adsk.core.ValueCommandInput.cast(b2_item).value * 10.0 if b2_item else None

            backlash_item = inputs.itemById("backlash")
            chamfer_item = inputs.itemById("wheel_chamfer")
            fillet_item = inputs.itemById("worm_fillet")
            backlash_val = adsk.core.ValueCommandInput.cast(backlash_item).value * 10.0 if backlash_item else 0.0
            chamfer_val = adsk.core.ValueCommandInput.cast(chamfer_item).value * 10.0 if chamfer_item else None
            fillet_val = adsk.core.ValueCommandInput.cast(fillet_item).value * 10.0 if fillet_item else 0.0

            # Reload submodules from the current workspace to avoid stale code or paths in the Fusion process.
            w_math, w_builder, g_builder, doc_intent, worm_phase = reload_submodules()

            # Solve the core geometry.
            gear_math = w_math.WormGearMath(
                m=m_mm, z1=z1, z2=z2, q=q,
                x2=x2_val, a=a_target,
                alpha_deg=alpha_deg,
                worm_type=worm_type,
                direction=direction,
                b1=b1_mm,
                b2=b2_mm,
                backlash=backlash_val,
                wheel_chamfer=chamfer_val,
                worm_fillet=fillet_val
            )
            params = gear_math.to_dict()

            # Validate all parameters before modeling. The old validate() only returned errors,
            # so invalid or self-intersecting solids could be reported as successful.
            is_valid, v_errors, v_warnings = gear_math.validate()
            if not is_valid:
                ui.messageBox(
                    "La validación falló. La generación se interrumpió.\n\n"
                    + "\n".join(f"· {e}" for e in v_errors)
                    + ("\n\nAvisos:\n" + "\n".join(f"· {w}" for w in v_warnings) if v_warnings else "")
                )
                return
            if v_warnings:
                ui.messageBox(
                    "La generación puede continuar con estos avisos:\n\n"
                    + "\n".join(f"· {w}" for w in v_warnings)
                )

            # Get the active design.
            design = adsk.fusion.Design.cast(app.activeProduct)
            if not design:
                ui.messageBox("Ejecute este comando en el espacio de trabajo Diseño.")
                return

            root_comp = design.rootComponent

            # -----------------------------------------------------------------
            # Choose a generation strategy from the document intent.
            #
            # Fusion design intents have different component limits:
            #   Part allows one component for the document.
            #   Assembly supports multiple child components.
            #   Hybrid supports both workflows.
            # Revolute joints require separate components for the worm and wheel.
            # Choose among these strategies:
            #
            #   1) Part: build and position both solids in the root component,
            #                           then report that joints and the motion link were skipped.
            #   2) Assembly: create both components. If component creation fails,
            #                           stop and report a document intent or state error.
            #   3) Hybrid or unknown: use the ordinary generation path.
            #
            # doc_intent.py contains this logic and can be tested outside Fusion.
            # -----------------------------------------------------------------
            doc_kind = doc_intent.classify(design, adsk.fusion.DesignIntentTypes)
            is_multi_part = ("Conjunto" in target_mode)

            new_component_failed = [False]

            def _new_sub_component(name, transform):
                """Create and name a component.

                Return (occurrence_or_None, component).
                In a Part design, Fusion disallows child components.
                Build in the root component and return None for the occurrence.
                """
                try:
                    occ = root_comp.occurrences.addNewComponent(transform)
                    comp = occ.component
                    comp.name = name
                    return occ, comp
                except Exception as exc:
                    new_component_failed[0] = True
                    new_component_failed.append(str(exc))
                    return None, root_comp

            def _insert_body(target_comp, transient_body, fallback_name):
                """Insert a temporary or external BRep body into a component.

                For parametric designs, BRepBodies.add requires a targetBaseFeature
                in edit mode. Direct modeling designs can add the body directly.
                Return the inserted body, or None if insertion fails.
                """
                design_is_parametric = False
                try:
                    design_obj = adsk.fusion.Design.cast(target_comp.parentDesign)
                    design_is_parametric = bool(
                        design_obj
                        and design_obj.designType == adsk.fusion.DesignTypes.ParametricDesignType
                    )
                except Exception:
                    design_is_parametric = False

                if not design_is_parametric:
                    new_body = target_comp.bRepBodies.add(transient_body)
                    if new_body is not None:
                        new_body.name = fallback_name
                    return new_body

                base_feat = None
                try:
                    base_feat = target_comp.features.baseFeatures.add()
                    base_feat.startEdit()
                    try:
                        new_body = target_comp.bRepBodies.add(transient_body, base_feat)
                    finally:
                        base_feat.finishEdit()
                except Exception:
                    # Clean up the partial BaseFeature to avoid leaving an empty feature.
                    if base_feat is not None:
                        try:
                            base_feat.deleteMe()
                        except Exception:
                            pass
                    return None

                if new_body is None:
                    return None
                # Assign the name after the caller reacquires the body.
                # The proxy can be invalid after leaving BaseFeature edit mode.
                return new_body

            def _build_into_root(kind, transform=None):
                """For Part designs, build both bodies in the root component.

                Without a separate component, the assembly transform has to be applied
                to the finished body. Otherwise the worm remains at the origin on global Z,
                where its axis coincides with the wheel axis.
                The intended pose crosses the wheel axis at 90°, with the worm at x = a.
                """
                if kind == "WHEEL":
                    body = g_builder.build_worm_wheel(root_comp, params, quality)
                    if body is not None:
                        body.name = f"Corona_m{m_mm}_z{z2}"
                    return root_comp

                body = w_builder.build_worm(root_comp, params)
                if body is None:
                    return root_comp

                name = f"Sinfin_m{m_mm}_z{z1}"
                body.name = name

                if transform is None:
                    return root_comp

                # Copy and transform the temporary BRep body, then insert it into the root component.
                mgr = adsk.fusion.TemporaryBRepManager.get()
                moved = mgr.copy(body)
                mgr.transform(moved, transform)

                try:
                    root_comp.features.removeFeatures.add(body)
                except Exception:
                    pass

                new_body = _insert_body(root_comp, moved, name)
                if new_body is None:
                    raise RuntimeError(
                        "El sinfín se generó, pero no se pudo insertar en el componente raíz en la posición de montaje "
                        "(BRepBodies.add exige una BaseFeature válida). "
                        "Elija Solo Sinfín o cree un nuevo diseño en blanco e inténtelo de nuevo."
                    )
                return root_comp

            def _no_joint_message(prefix=""):
                return (
                    prefix
                    + "El sinfín y la corona se generaron y se colocaron en la distancia entre centros seleccionada.\n\n"
                    + "El documento actual es {} y no admite varios componentes. "
                      "Las piezas se colocaron sin juntas rotativas ni vínculo de movimiento.\n\n"
                      "Las piezas están en ejes cruzados a 90°. El sinfín está en x = a, con la punta del filete alineada con el hueco de la corona. "
                      "Para crear juntas móviles, cree un diseño en blanco y ejecute el generador de nuevo.".format(
                          doc_intent.describe(doc_kind)
                      )
                )

            def _abort_message(what, exc_text):
                return (
                    "El documento {} debería aceptar componentes hijos, pero la creación de {} falló.\n"
                    "Error original: {}\n\n"
                    "Compruebe el estado del documento "
                    "o cree un nuevo diseño en blanco e inténtelo de nuevo.".format(
                        doc_intent.describe(doc_kind), what, exc_text
                    )
                )

            def _fail_detail():
                return new_component_failed[1] if len(new_component_failed) > 1 else "Desconocido"

            nome = 'Tornillo Sin Fin m{0} z{1}-{2}'.format(m_mm, z1, z2)
            with rt_agrupar.Peca(design, nome, componente=False):
                # Build an assembly or a single part according to the selected output.
                if is_multi_part:
                    # 2. Place the worm with an orthonormal transform. Its axis is global Y and its center is (a, 0, 0).
                    #    The worm starts in the mesh position.
                    a_cm = params["center_distance_a"] * 0.1

                    # ---- Worm assembly pose ----
                    # 1) The worm and wheel axes cross at 90° in space.
                    #      The wheel axis is global Z, the axis of the revolved wheel blank.
                    #      The worm axis is global Y, matching the wheel tooth-space construction.
                    #      Center distance runs along global X, with the worm at x = a.
                    # 2) At z=0, the wheel gap is at θ=0 while the worm helix phase is
                    #    pi/z1 (a pz/2 axial shift). Add that phase about the worm axis.
                    #
                    # Compute the three final orthonormal basis columns and build the matrix in one operation.
                    # Composing rotations with Matrix3D.transformBy() can yield a transform
                    # that addNewComponent rejects with "invalid argument transform".
                    #
                    # The columns must form a right-handed orthonormal basis (ax × ay = az),
                    # with az (the worm axis) equal to global +Y. A sign error can produce
                    # a reflection (det = -1) or a nonorthogonal matrix that Fusion rejects.
                    #
                    # Verified for every z1 from 1 to 6:
                    #   Orthogonal unit axes ✓   ax × ay = az ✓   det = +1 ✓   az = (0,1,0) ✓
                    def _make_worm_transform():
                        """Build the worm assembly transform with axis +Y and center (a,0,0).

                        The assembly uses two pure rotations:
                          1) Rotate -90° about global X to map local Z (the worm axis) to global +Y.
                          2) Rotate by phase ψ about global +Y to aim the thread centerline at the wheel gap.
                        worm_phase.worm_basis() returns the three combined basis columns:
                          ax = (-cos ψ, 0,  sin ψ)
                          ay = ( sin ψ, 0,  cos ψ)
                          az = (     0, 1,      0)   worm axis -> global +Y
                        """
                        psi_rad = worm_phase.worm_phase_rad()
                        psi_deg = worm_phase.worm_phase_deg(z1)
                        bx, by, bz = worm_phase.worm_basis(psi_deg, z1)
                        vx = adsk.core.Vector3D.create(bx[0], bx[1], bx[2])   # Worm local X -> global coordinates
                        vy = adsk.core.Vector3D.create(by[0], by[1], by[2])   # Worm local Y -> global coordinates
                        vz = adsk.core.Vector3D.create(bz[0], bz[1], bz[2])   # Worm local Z -> global coordinates (axis)
                        mat = adsk.core.Matrix3D.create()
                        if not mat.setWithCoordinateSystem(
                            adsk.core.Point3D.create(a_cm, 0.0, 0.0), vx, vy, vz
                        ):
                            raise RuntimeError(
                                "No se pudo crear la transformación de montaje del sinfín (setWithCoordinateSystem devolvió False)."
                            )
                        return mat, psi_deg

                    mat_trans, worm_phase_deg = _make_worm_transform()

                    # ---- Part design: Build in the root component without joints ----
                    if doc_intent.strategy_for(doc_kind, True) == doc_intent.STRATEGY_PART_NO_JOINTS:
                        _build_into_root("WHEEL")
                        _build_into_root("WORM", mat_trans)
                        ui.messageBox(_no_joint_message())
                        return

                    # ---- Create child components ----
                    wheel_occ, wheel_comp = _new_sub_component(
                        f"Corona_m{m_mm}_z{z2}", adsk.core.Matrix3D.create()
                    )
                    if wheel_occ is None:
                        # ---- Assembly design: Stop if component creation fails ----
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente de la corona", _fail_detail()))
                        # Other or unknown intent: Build in the root component.
                        _build_into_root("WHEEL")
                        _build_into_root("WORM", mat_trans)
                        ui.messageBox(_no_joint_message())
                        return
                    g_builder.build_worm_wheel(wheel_comp, params, quality)

                    worm_occ, worm_comp = _new_sub_component(
                        f"Sinfin_m{m_mm}_z{z1}", mat_trans
                    )
                    if worm_occ is None:
                        # The wheel component exists but the worm component failed. Document intent and state disagree.
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente del sinfín", _fail_detail()))
                        _build_into_root("WORM", mat_trans)
                        ui.messageBox(_no_joint_message())
                        return
                    w_builder.build_worm(worm_comp, params)

                    # =============================================================
                    # 3. Create native Fusion revolute joints and a motion link.
                    # Build the assembly constraints with JointOrigin objects.
                    # Use root joint origins to avoid extra frame components and coincident origin resets.
                    # =============================================================
                    try:
                        joints = root_comp.joints
                        motion_links = root_comp.motionLinks

                        # 1) Wheel revolute joint:
                        # Place the local joint origin in wheel_comp on its Z axis.
                        # Place the matching origin in root_comp on global Z.
                        geo_wheel = adsk.fusion.JointGeometry.createByPoint(wheel_comp.originConstructionPoint)
                        jo_wheel_in = wheel_comp.jointOrigins.createInput(geo_wheel)
                        jo_wheel_in.zAxisEntity = wheel_comp.zConstructionAxis
                        jo_wheel_in.xAxisEntity = wheel_comp.xConstructionAxis
                        jo_wheel = wheel_comp.jointOrigins.add(jo_wheel_in)
                        jo_wheel.name = "Origen de la Junta Rotativa de la Corona"
                        jo_wheel.isLightBulbOn = False

                        geo_root_wheel = adsk.fusion.JointGeometry.createByPoint(root_comp.originConstructionPoint)
                        jo_root_wheel_in = root_comp.jointOrigins.createInput(geo_root_wheel)
                        jo_root_wheel_in.zAxisEntity = root_comp.zConstructionAxis
                        jo_root_wheel_in.xAxisEntity = root_comp.xConstructionAxis
                        jo_root_wheel = root_comp.jointOrigins.add(jo_root_wheel_in)
                        jo_root_wheel.name = "Eje de Montaje de la Corona"
                        jo_root_wheel.isLightBulbOn = False

                        jo_wheel_proxy = jo_wheel.createForAssemblyContext(wheel_occ)
                        wheel_j_in = joints.createInput(jo_wheel_proxy, jo_root_wheel)
                        wheel_j_in.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                        wheel_joint = joints.add(wheel_j_in)
                        wheel_joint.name = "Junta Rotativa de la Corona"

                        # 2) Worm revolute joint:
                        # Place the local joint origin in worm_comp on its cylindrical Z axis.
                        # Place the matching root origin at x = a with global Y as the rotation axis.
                        geo_worm = adsk.fusion.JointGeometry.createByPoint(worm_comp.originConstructionPoint)
                        jo_worm_in = worm_comp.jointOrigins.createInput(geo_worm)
                        jo_worm_in.zAxisEntity = worm_comp.zConstructionAxis
                        jo_worm_in.xAxisEntity = worm_comp.xConstructionAxis
                        jo_worm = worm_comp.jointOrigins.add(jo_worm_in)
                        jo_worm.name = "Origen de la Junta Rotativa del Sinfín"
                        jo_worm.isLightBulbOn = False

                        geo_root_worm = adsk.fusion.JointGeometry.createByPoint(root_comp.originConstructionPoint)
                        jo_root_worm_in = root_comp.jointOrigins.createInput(geo_root_worm)
                        jo_root_worm_in.offsetX = adsk.core.ValueInput.createByReal(a_cm)
                        jo_root_worm_in.zAxisEntity = root_comp.yConstructionAxis
                        jo_root_worm_in.xAxisEntity = root_comp.xConstructionAxis
                        # Match the initial joint angle to the assembly transform.
                        # Aim the worm crest towards global -X to engage the wheel gap.
                        joint_angle_rad = math.radians(worm_phase_deg % 360.0)
                        jo_root_worm_in.angle = adsk.core.ValueInput.createByReal(joint_angle_rad)
                        jo_root_worm = root_comp.jointOrigins.add(jo_root_worm_in)
                        jo_root_worm.name = "Eje de Montaje del Sinfín"
                        jo_root_worm.isLightBulbOn = False

                        jo_worm_proxy = jo_worm.createForAssemblyContext(worm_occ)
                        worm_j_in = joints.createInput(jo_worm_proxy, jo_root_worm)
                        worm_j_in.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                        worm_joint = joints.add(worm_j_in)
                        worm_joint.name = "Junta Rotativa del Sinfín"

                        # 3) Link the drive ratio.
                        # A 360° worm turn rotates the wheel by 360 * z1 / z2 degrees.
                        #
                        # MotionLink compares angles about each joint axis.
                        # The worm is on +Y and the wheel is on +Z, so take the sign from
                        # the mesh geometry, using the helix direction of the wheel gap:
                        #   dθ_wheel/dz > 0 (right-hand) reverses the link. A negative slope keeps its direction.
                        # This slope is set by params["direction"].
                        #   isReversed = (direction == "Right")
                        # Keep this sign consistent with the worm assembly orientation. If the basis
                        # in mat_trans is changed to reverse the worm axis, flip the sign here as well.
                        # Verify the sign with TestSlotHandedness in test_math.py.
                        ml_input = motion_links.createInput(worm_joint, wheel_joint)
                        ml_input.valueOne = adsk.core.ValueInput.createByString("360 deg")
                        ml_input.valueTwo = adsk.core.ValueInput.createByString(f"{(360.0 * z1 / float(z2)):.4f} deg")
                        ml_input.isReversed = (direction == "Right")
                        ml_link = motion_links.add(ml_input)
                        ml_link.name = f"Transmisión Sinfín_{params['ratio_i']:.1f} a 1"
                    except Exception as e_joint:
                        ui.messageBox(f"Aviso sobre la junta rotativa:\n{traceback.format_exc()}")

                    ui.messageBox(
                        f"Conjunto de engranaje sinfín generado.\n\n"
                        f"Distancia entre centros a: {params['center_distance_a']:.2f} mm\n"
                        f"Relación i: {params['ratio_i']:.2f}:1 (z2 / z1 = {z2} / {z1})\n"
                        f"Ángulo de avance γ: {params['lead_angle_gamma_deg']:.2f}°\n"
                        f"Sentido de la hélice: {'a la derecha' if direction == 'Right' else 'a la izquierda'}\n"
                        f"Fase de montaje: {worm_phase_deg:.1f}° (punta del filete alineada con el hueco de la corona)\n"
                        f"Comprobación de autobloqueo: {params['self_locking_status']}\n\n"
                        f"Juntas rotativas y vínculo de movimiento creados. Una vuelta de 360° del sinfín gira la corona en "
                        f"{360.0 * z1 / float(z2):.4f}°.\n"
                        f"Arrastre el sinfín o haga clic derecho en el vínculo de movimiento en el Navegador para animar."
                    )

                elif "Solo Sinfín" in target_mode:
                    # Part designs also require a single generated part to be built in the root component.
                    if doc_intent.strategy_for(doc_kind, False) == doc_intent.STRATEGY_PART_NO_JOINTS:
                        _build_into_root("WORM")
                        ui.messageBox(
                            "Sinfín generado.\n\n"
                            f"Diámetro de punta da1: {params['worm_tip_diameter_da1']:.2f} mm\n"
                            f"Longitud de la rosca b1: {params['worm_length_b1']:.2f} mm\n"
                            f"Ángulo de avance γ: {params['lead_angle_gamma_deg']:.2f}°\n"
                            f"Sentido de la hélice: {'a la derecha' if direction == 'Right' else 'a la izquierda'}\n\n"
                            "El documento {} contiene el sinfín como sólido en el componente raíz, "
                            "sin componente separado ni juntas de montaje.".format(
                                doc_intent.describe(doc_kind)
                            )
                        )
                        return

                    worm_occ, worm_comp = _new_sub_component(
                        f"Sinfin_m{m_mm}_z{z1}", adsk.core.Matrix3D.create()
                    )
                    if worm_occ is None:
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente del sinfín", _fail_detail()))
                        _build_into_root("WORM")
                    else:
                        w_builder.build_worm(worm_comp, params)
                    ui.messageBox(
                        f"Sinfín generado.\n\n"
                        f"Diámetro de punta da1: {params['worm_tip_diameter_da1']:.2f} mm\n"
                        f"Longitud de la rosca b1: {params['worm_length_b1']:.2f} mm\n"
                        f"Ángulo de avance γ: {params['lead_angle_gamma_deg']:.2f}°\n"
                        f"Sentido de la hélice: {'a la derecha' if direction == 'Right' else 'a la izquierda'}"
                    )

                else:
                    # Wheel Only
                    if doc_intent.strategy_for(doc_kind, False) == doc_intent.STRATEGY_PART_NO_JOINTS:
                        _build_into_root("WHEEL")
                        ui.messageBox(
                            "Corona generada.\n\n"
                            f"Diámetro de la garganta da2: {params['wheel_throat_diameter_da2']:.2f} mm\n"
                            f"Ancho de cara b2: {params['wheel_face_width_b2']:.2f} mm\n"
                            f"Dientes z2: {z2}\n\n"
                            "El documento {} contiene la corona como sólido en el componente raíz, "
                            "sin componente separado ni juntas de montaje.".format(
                                doc_intent.describe(doc_kind)
                            )
                        )
                        return

                    wheel_occ, wheel_comp = _new_sub_component(
                        f"Corona_m{m_mm}_z{z2}", adsk.core.Matrix3D.create()
                    )
                    if wheel_occ is None:
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente de la corona", _fail_detail()))
                        _build_into_root("WHEEL")
                    else:
                        g_builder.build_worm_wheel(wheel_comp, params, quality)
                    ui.messageBox(
                        f"Corona generada.\n\n"
                        f"Diámetro de la garganta da2: {params['wheel_throat_diameter_da2']:.2f} mm\n"
                        f"Ancho de cara b2: {params['wheel_face_width_b2']:.2f} mm\n"
                        f"Dientes z2: {z2}"
                    )

        except Exception:
            ui.messageBox(f"La generación falló:\n{traceback.format_exc()}")


class WormGearCommandDestroyHandler(adsk.core.CommandEventHandler):
    def __init__(self, created_handler=None):
        super().__init__()
        self._created = created_handler

    def notify(self, args: adsk.core.CommandEventArgs):
        """Release handlers owned by the closing command to keep the global list bounded."""
        created = self._created
        if created is None:
            return
        try:
            for h in list(getattr(created, "_batch", []) or []):
                try:
                    if h in handlers:
                        handlers.remove(h)
                except Exception:
                    pass
            created._batch = []
        except Exception:
            pass


def update_calculated_display(inputs: adsk.core.CommandInputs):
    """Read the inputs, solve with WormGearMath, and refresh the live HTML report.

    Show the failure reason in the report when a refresh fails.
    """
    global _last_calc_error
    try:
        m_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("module"))
        z1_inp = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z1"))
        z2_inp = adsk.core.IntegerSpinnerCommandInput.cast(inputs.itemById("z2"))
        q_inp = adsk.core.FloatSpinnerCommandInput.cast(inputs.itemById("q"))
        alpha_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("alpha"))
        calc_box = adsk.core.TextBoxCommandInput.cast(inputs.itemById("calc_display"))

        if not (m_inp and z1_inp and z2_inp and q_inp and alpha_inp and calc_box):
            return

        m_mm = m_inp.value * 10.0
        z1 = z1_inp.value
        z2 = z2_inp.value
        q = q_inp.value
        alpha_deg = math.degrees(alpha_inp.value)

        dist_mode_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("dist_mode"))
        dist_mode = dist_mode_item.selectedItem.name if (dist_mode_item and dist_mode_item.selectedItem) else ""
        if "Especificada" in dist_mode:
            custom_a_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("custom_a"))
            a_val = custom_a_inp.value * 10.0 if custom_a_inp else None
            x2_val = None
        else:
            x2_inp = adsk.core.FloatSpinnerCommandInput.cast(inputs.itemById("x2"))
            x2_val = x2_inp.value if x2_inp else 0.0
            a_val = None

        prof_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("worm_type"))
        worm_type = "ZN" if (prof_item and prof_item.selectedItem and "ZN" in prof_item.selectedItem.name) else "ZA"

        dir_item = adsk.core.DropDownCommandInput.cast(inputs.itemById("direction"))
        direction = "Left" if (dir_item and dir_item.selectedItem and "Hélice a la Izquierda" in dir_item.selectedItem.name) else "Right"

        b1_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("b1"))
        b2_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("b2"))
        b1_val = b1_inp.value * 10.0 if b1_inp else None
        b2_val = b2_inp.value * 10.0 if b2_inp else None

        backlash_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("backlash"))
        chamfer_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("wheel_chamfer"))
        fillet_inp = adsk.core.ValueCommandInput.cast(inputs.itemById("worm_fillet"))
        backlash_val = backlash_inp.value * 10.0 if backlash_inp else 0.0
        chamfer_val = chamfer_inp.value * 10.0 if chamfer_inp else None
        fillet_val = fillet_inp.value * 10.0 if fillet_inp else 0.0

        if m_mm <= 0 or q <= 2.4:
            calc_box.formattedText = "<font color='red'>El módulo debe ser positivo y el factor de diámetro q debe ser mayor que 2.4.</font>"
            return

        w_math, _, _, _, _ = reload_submodules()
        gear = w_math.WormGearMath(
            m=m_mm, z1=z1, z2=z2, q=q,
            x2=x2_val, a=a_val,
            alpha_deg=alpha_deg,
            worm_type=worm_type,
            direction=direction,
            b1=b1_val,
            b2=b2_val,
            backlash=backlash_val,
            wheel_chamfer=chamfer_val,
            worm_fillet=fillet_val
        )
        calc_box.formattedText = gear.summary_html()
        _last_calc_error = ""

    except Exception as exc:
        # Write the exception to the report so the user can see what failed.
        _last_calc_error = traceback.format_exc()
        try:
            calc_box = adsk.core.TextBoxCommandInput.cast(inputs.itemById("calc_display"))
            if calc_box:
                calc_box.formattedText = (
                    "<font color='red'><b>Fallo en el cálculo en vivo:</b> "
                    f"{type(exc).__name__}: {exc}</font><br>"
                    "<font color='#cc8800'>Compruebe los rangos y las unidades de los campos.</font>"
                )
        except Exception:
            pass


def run(context):
    """Register the command and open its dialog when the add-in is started manually."""
    ui = None
    try:
        reload_submodules()
        app = adsk.core.Application.get()
        ui = app.userInterface

        # Remove any stale command definition.
        existing_cmd = ui.commandDefinitions.itemById(COMMAND_ID)
        if existing_cmd:
            existing_cmd.deleteMe()

        # Create the command definition using the absolute resources path.
        res_folder = os.path.join(current_dir, "resources")
        cmd_def = ui.commandDefinitions.addButtonDefinition(
            COMMAND_ID, COMMAND_NAME, COMMAND_DESCRIPTION, res_folder
        )

        on_created = WormGearCommandCreatedHandler()
        cmd_def.commandCreated.add(on_created)
        handlers.append(on_created)

        # Add the button to Solid -> Create and promote it to the toolbar.
        # Add the button to Solid -> Create and promote it to the toolbar.
        # For API compatibility, try allToolbarPanels first, then toolbarTabs and workspace panels.
        create_panel = ui.allToolbarPanels.itemById(PANEL_ID)
        if not create_panel:
            solid_ws = ui.workspaces.itemById(WORKSPACE_ID)
            if solid_ws:
                solid_tab = solid_ws.toolbarTabs.itemById("SolidTab")
                if solid_tab:
                    create_panel = solid_tab.toolbarPanels.itemById(PANEL_ID)
                if not create_panel:
                    create_panel = solid_ws.toolbarPanels.itemById(PANEL_ID)

        if create_panel:
            existing_ctrl = create_panel.controls.itemById(COMMAND_ID)
            if existing_ctrl:
                existing_ctrl.deleteMe()

            ctrl = create_panel.controls.addCommand(cmd_def)
            ctrl.isPromoted = True
            ctrl.isPromotedByDefault = True
            ctrl.isVisible = True

        # When the user clicks Run in Scripts and Add-Ins,
        # open the generator dialog immediately.
        is_startup = False
        if isinstance(context, dict):
            is_startup = context.get("IsApplicationStartup", False)

        if not is_startup:
            # Check for an open Design document.
            if app.activeProduct is None or not isinstance(app.activeProduct, adsk.fusion.Design):
                app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            # Execute the command to open the dialog.
            cmd_def.execute()

    except Exception:
        if ui:
            ui.messageBox(f"No se pudo iniciar el add-in:\n{traceback.format_exc()}")


def stop(context):
    """Remove toolbar controls when the add-in stops."""
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        create_panel = ui.allToolbarPanels.itemById(PANEL_ID)
        if not create_panel:
            solid_ws = ui.workspaces.itemById(WORKSPACE_ID)
            if solid_ws:
                solid_tab = solid_ws.toolbarTabs.itemById("SolidTab")
                if solid_tab:
                    create_panel = solid_tab.toolbarPanels.itemById(PANEL_ID)
                if not create_panel:
                    create_panel = solid_ws.toolbarPanels.itemById(PANEL_ID)

        if create_panel:
            ctrl = create_panel.controls.itemById(COMMAND_ID)
            if ctrl:
                ctrl.deleteMe()

        cmd_def = ui.commandDefinitions.itemById(COMMAND_ID)
        if cmd_def:
            cmd_def.deleteMe()

        global handlers
        handlers.clear()

        # Clear the module cache so the next start loads fresh files.
        for mod_name in ["WormGearGenerator", "gear_builder", "worm_builder", "worm_math"]:
            if mod_name in sys.modules:
                del sys.modules[mod_name]

    except Exception:
        if ui:
            ui.messageBox(f"No se pudo detener el add-in:\n{traceback.format_exc()}")
