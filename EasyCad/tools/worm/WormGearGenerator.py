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
COMMAND_NAME = "Gerador de Engrenagem Sem-fim"
COMMAND_DESCRIPTION = "Gera sólidos de sem-fim e coroa, ou um conjunto engrenado, usando a GB/T 10085 e seções conjugadas em loft."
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
                "<b>Gerador Paramétrico de Engrenagem Sem-fim</b> usa a geometria da GB/T 10085-2018 para gerar "
                "um sem-fim cilíndrico do comprimento especificado e um sólido de coroa conjugada.<br>"
                "As Verificações de Projeto são atualizadas conforme você edita os campos. "
                "A geração é interrompida e informa o motivo quando a validação falha."
            )

            # =================================================================
            # Group 1: Generation Setup
            # =================================================================
            grp_target = inputs.addGroupCommandInput("grp_target", "Configuração da Geração")
            grp_target.isExpanded = True
            gt = grp_target.children

            drop_target = gt.addDropDownCommandInput(
                "target_comp", "Gerar", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_target.listItems.add("Conjunto (Sem-fim + Coroa com Juntas Rotativas)", True)
            drop_target.listItems.add("Somente Coroa", False)
            drop_target.listItems.add("Somente Sem-fim", False)
            drop_target.tooltip = (
                "O conjunto posiciona as peças em eixos cruzados a 90° e adiciona juntas rotativas e um vínculo de movimento baseado na relação de transmissão.\n"
                "Somente Coroa e Somente Sem-fim geram um único sólido."
            )

            drop_profile = gt.addDropDownCommandInput(
                "worm_type", "Perfil do Sem-fim", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_profile.listItems.add("ZA Arquimediano (Perfil Axial Reto)", True)
            drop_profile.listItems.add("ZN (Perfil Normal Reto)", False)
            drop_profile.tooltip = (
                "ZA usa perfil axial reto e ângulo de pressão axial padrão de 20°. É a escolha usual na GB/T 10085.\n"
                "ZN usa perfil normal reto e ângulo de pressão normal padrão de 20°.\n"
                "Ambos varrem uma ferramenta de seção normal ao longo de uma hélice. A varredura é exata para ZN e uma aproximação por seção normal para ZA."
            )

            drop_dir = gt.addDropDownCommandInput(
                "direction", "Sentido da Hélice", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_dir.listItems.add("Hélice à Direita (Comum)", True)
            drop_dir.listItems.add("Hélice à Esquerda", False)
            drop_dir.tooltip = (
                "O sentido da hélice do sem-fim também define a direção do vão dos dentes da coroa e\n"
                "o sentido do vínculo de movimento. Ajuste-o conforme a aplicação."
            )

            drop_quality = gt.addDropDownCommandInput(
                "quality", "Qualidade do Loft da Superfície do Dente", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_quality.listItems.add("Alta (9 Seções, Recomendado)", True)
            drop_quality.listItems.add("Ultra (11 Seções)", False)
            drop_quality.listItems.add("Padrão (7 Seções)", False)
            drop_quality.listItems.add("Rápida (5 Seções)", False)
            drop_quality.tooltip = (
                "Seções em loft do vão conjugado do dente ao longo da largura da face da coroa.\n"
                "Mais seções dão uma superfície mais lisa, mas demoram mais para gerar.\n"
                "Para muitos dentes (z2 perto de 120), tente primeiro a opção Rápida."
            )

            # =================================================================
            # Group 2: Basic Parameters (GB/T 10085)
            # =================================================================
            grp_basic = inputs.addGroupCommandInput("grp_basic", "Parâmetros Básicos (GB/T 10085)")
            grp_basic.isExpanded = True
            gb = grp_basic.children

            inp_module = gb.addValueInput(
                "module", "Módulo m", "mm", adsk.core.ValueInput.createByString("2.0 mm")
            )
            inp_module.tooltip = "Módulo axial mx = m. Série padrão: 1, 1.25, 1.6, 2, 2.5, 3.15, 4, 5, 6.3, 8, 10 mm."

            inp_z1 = gb.addIntegerSpinnerCommandInput("z1", "Entradas do Sem-fim z1", 1, 6, 1, 1)
            inp_z1.tooltip = (
                "Número de entradas (filetes) do sem-fim. Relação i = z2 / z1.\n"
                "Valores recomendados: 1, 2, 4 e 6. Uma única entrada favorece o autotravamento; mais entradas melhoram o rendimento."
            )

            inp_z2 = gb.addIntegerSpinnerCommandInput("z2", "Dentes da Coroa z2", 17, 120, 1, 30)
            inp_z2.tooltip = (
                "Use pelo menos 17 dentes na coroa para evitar rebaixo severo.\n"
                "A GB/T 10085 recomenda 28–80 dentes."
            )

            inp_q = gb.addFloatSpinnerCommandInput("q", "Fator de Diâmetro q", "", 6.0, 25.0, 0.5, 10.0)
            inp_q.tooltip = (
                "q = d1 / m define o diâmetro primitivo do sem-fim e o ângulo de avanço γ = arctan(z1 / q).\n"
                "q deve ser maior que 2.4 para manter positivo o diâmetro de raiz do sem-fim.\n"
                "Valores recomendados: 6.3, 7.1, 8, 9, 10, 11.2, 12.5, 14, 16, 18, 20, 22.4, 25.\n"
                "Um q maior aumenta a rigidez e reduz o ângulo de avanço."
            )

            inp_alpha = gb.addValueInput(
                "alpha", "Ângulo de Pressão α", "deg", adsk.core.ValueInput.createByString("20.0 deg")
            )
            inp_alpha.tooltip = "O valor padrão costuma ser 20°. ZA usa o ângulo de pressão axial e ZN usa o ângulo de pressão normal."

            # =================================================================
            # Group 3: Center Distance and Profile Shift
            # =================================================================
            grp_dist = inputs.addGroupCommandInput("grp_dist", "Distância entre Centros e Deslocamento de Perfil")
            grp_dist.isExpanded = True
            gd = grp_dist.children

            drop_mode = gd.addDropDownCommandInput(
                "dist_mode", "Modo de Cálculo", adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drop_mode.listItems.add("Calcular Distância entre Centros a a partir do Deslocamento de Perfil x2", True)
            drop_mode.listItems.add("Calcular Deslocamento de Perfil x2 a partir da Distância entre Centros Especificada a", False)
            drop_mode.tooltip = (
                "Escolha um modo de cálculo:\n"
                "· A partir de x2: a = 0.5·m·(q + z2 + 2·x2), útil para escolher um deslocamento durante o projeto.\n"
                "· A partir de a: x2 = a/m − 0.5·(q + z2), útil para ajustar a uma distância entre centros já existente."
            )

            inp_x2 = gd.addFloatSpinnerCommandInput("x2", "Coeficiente de Deslocamento de Perfil x2", "", -1.0, 1.0, 0.05, 0.0)
            inp_x2.tooltip = (
                "Coeficiente de deslocamento de perfil da coroa. Faixa comum: −0.5 a +0.5.\n"
                "Deslocamento positivo pode evitar rebaixo. Valores altos reduzem a folga entre o topo da coroa e a raiz do sem-fim. Confira o relatório de validação."
            )

            custom_a_input = gd.addValueInput(
                "custom_a", "Distância entre Centros a", "mm", adsk.core.ValueInput.createByString("40.0 mm")
            )
            custom_a_input.isVisible = False
            custom_a_input.tooltip = "Distância entre centros desejada. Valores preferenciais: 40, 50, 63, 80, 100, 125, 160, 200, 250 mm."

            # =================================================================
            # Group 4: Dimensions and Finishing
            # =================================================================
            grp_struct = inputs.addGroupCommandInput("grp_struct", "Dimensões e Acabamento")
            grp_struct.isExpanded = True
            gs = grp_struct.children

            calc_init = WormGearMath(m=2.0, z1=1, z2=30, q=10.0)
            init_res = calc_init.to_dict()
            b1_init_str = f"{init_res['worm_length_b1']} mm"
            b2_init_str = f"{init_res['wheel_face_width_b2']} mm"
            chamfer_init_str = f"{init_res['wheel_chamfer_c']} mm"

            inp_b1 = gs.addValueInput("b1", "Comprimento da Rosca do Sem-fim b1", "mm", adsk.core.ValueInput.createByString(b1_init_str))
            inp_b1.tooltip = (
                "Comprimento total da rosca. O sem-fim é cilíndrico, sem extensões de eixo, e o comprimento do modelo é igual a este valor.\n"
                "Comprimento efetivo mínimo padrão: b1 ≥ (11 + 0.06·z2)·m. Também deve cobrir a corda de engrenamento na garganta da coroa.\n"
                "O add-in recomenda um valor padrão. Alterar módulo, número de dentes ou deslocamento atualiza a recomendação mesmo após uma edição manual."
            )

            inp_b2 = gs.addValueInput("b2", "Largura da Face da Coroa b2", "mm", adsk.core.ValueInput.createByString(b2_init_str))
            inp_b2.tooltip = (
                "Largura axial dos dentes da coroa.\n"
                "Limites padrão: b2 ≤ 0.75·da1 para z1 ≤ 2, 0.70·da1 para z1 = 3 e 0.67·da1 para z1 ≥ 4.\n"
                "Aumentar b2 afina o topo dos dentes. A validação rejeita larguras acima do limite."
            )

            inp_backlash = gs.addValueInput(
                "backlash", "Folga Normal jn", "mm", adsk.core.ValueInput.createByString("0.0 mm")
            )
            inp_backlash.tooltip = (
                "Metade da folga é atribuída a cada peça, afinando os dentes para ajuste e lubrificação.\n"
                "0 mm dá folga teórica zero. A validação rejeita valores que eliminem a espessura do dente."
            )

            inp_chamfer = gs.addValueInput(
                "wheel_chamfer", "Chanfro das Extremidades da Coroa", "mm", adsk.core.ValueInput.createByString(chamfer_init_str)
            )
            inp_chamfer.tooltip = (
                "Chanfro em cada borda externa da coroa. O padrão é 5% da largura da face.\n"
                "Deve ser menor que metade da largura da face."
            )

            inp_fillet = gs.addValueInput(
                "worm_fillet", "Arredondamento do Topo do Sem-fim", "mm", adsk.core.ValueInput.createByString("0.0 mm")
            )
            inp_fillet.tooltip = (
                "Raio de arredondamento das duas arestas helicoidais do topo do dente do sem-fim. Use 0 para arestas vivas.\n"
                "O raio aplicado é limitado a 0.35·m para que os arredondamentos não se sobreponham.\n"
                "Se o arredondamento e o chanfro falharem, aparece um erro. Defina o raio como 0 mm e tente de novo."
            )

            # =================================================================
            # Group 5: Design Checks and Drive Parameters
            # =================================================================
            grp_calc = inputs.addGroupCommandInput("grp_calc", "Verificações de Projeto e Parâmetros da Transmissão")
            grp_calc.isExpanded = True
            gc = grp_calc.children

            calc_box = gc.addTextBoxCommandInput("calc_display", "", "", 10, True)
            calc_box.isFullWidth = True
            calc_box.tooltip = (
                "As verificações de geometria são atualizadas ao vivo. Erros em vermelho impedem a geração. Avisos em laranja permitem continuar.\n"
                "A coroa usa um loft de seções conjugadas do vão dos dentes e um padrão circular de cortes.\n"
                "O sem-fim usa um corte por varredura helicoidal."
            )

            # Populate the initial results.
            update_calculated_display(inputs)

        except Exception:
            ui = adsk.core.Application.get().userInterface
            ui.messageBox(f"Não foi possível iniciar a janela:\n{traceback.format_exc()}")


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
            direction = "Left" if (dir_item and dir_item.selectedItem and "Hélice à Esquerda" in dir_item.selectedItem.name) else "Right"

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
                    "A validação falhou. A geração foi interrompida.\n\n"
                    + "\n".join(f"· {e}" for e in v_errors)
                    + ("\n\nAvisos:\n" + "\n".join(f"· {w}" for w in v_warnings) if v_warnings else "")
                )
                return
            if v_warnings:
                ui.messageBox(
                    "A geração pode continuar com estes avisos:\n\n"
                    + "\n".join(f"· {w}" for w in v_warnings)
                )

            # Get the active design.
            design = adsk.fusion.Design.cast(app.activeProduct)
            if not design:
                ui.messageBox("Execute este comando no espaço de trabalho Design.")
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
                        body.name = f"Coroa_m{m_mm}_z{z2}"
                    return root_comp

                body = w_builder.build_worm(root_comp, params)
                if body is None:
                    return root_comp

                name = f"SemFim_m{m_mm}_z{z1}"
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
                        "O sem-fim foi gerado, mas não pôde ser inserido no componente raiz na posição de montagem "
                        "(BRepBodies.add exige uma BaseFeature válida). "
                        "Escolha Somente Sem-fim ou crie um novo design em branco e tente de novo."
                    )
                return root_comp

            def _no_joint_message(prefix=""):
                return (
                    prefix
                    + "O sem-fim e a coroa foram gerados e posicionados na distância entre centros selecionada.\n\n"
                    + "O documento atual é {} e não comporta vários componentes. "
                      "As peças foram posicionadas sem juntas rotativas nem vínculo de movimento.\n\n"
                      "As peças estão em eixos cruzados a 90°. O sem-fim está em x = a, com o topo do filete alinhado ao vão da coroa. "
                      "Para criar juntas móveis, crie um design em branco e execute o gerador novamente.".format(
                          doc_intent.describe(doc_kind)
                      )
                )

            def _abort_message(what, exc_text):
                return (
                    "O documento {} deveria aceitar componentes filhos, mas a criação de {} falhou.\n"
                    "Erro original: {}\n\n"
                    "Verifique o estado do documento "
                    "ou crie um novo design em branco e tente de novo.".format(
                        doc_intent.describe(doc_kind), what, exc_text
                    )
                )

            def _fail_detail():
                return new_component_failed[1] if len(new_component_failed) > 1 else "Desconhecido"

            nome = 'Engrenagem Sem-fim m{0} z{1}-{2}'.format(m_mm, z1, z2)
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
                                "Não foi possível criar a transformação de montagem do sem-fim (setWithCoordinateSystem retornou False)."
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
                        f"Coroa_m{m_mm}_z{z2}", adsk.core.Matrix3D.create()
                    )
                    if wheel_occ is None:
                        # ---- Assembly design: Stop if component creation fails ----
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente da coroa", _fail_detail()))
                        # Other or unknown intent: Build in the root component.
                        _build_into_root("WHEEL")
                        _build_into_root("WORM", mat_trans)
                        ui.messageBox(_no_joint_message())
                        return
                    g_builder.build_worm_wheel(wheel_comp, params, quality)

                    worm_occ, worm_comp = _new_sub_component(
                        f"SemFim_m{m_mm}_z{z1}", mat_trans
                    )
                    if worm_occ is None:
                        # The wheel component exists but the worm component failed. Document intent and state disagree.
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente do sem-fim", _fail_detail()))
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
                        jo_wheel.name = "Origem da Junta Rotativa da Coroa"
                        jo_wheel.isLightBulbOn = False

                        geo_root_wheel = adsk.fusion.JointGeometry.createByPoint(root_comp.originConstructionPoint)
                        jo_root_wheel_in = root_comp.jointOrigins.createInput(geo_root_wheel)
                        jo_root_wheel_in.zAxisEntity = root_comp.zConstructionAxis
                        jo_root_wheel_in.xAxisEntity = root_comp.xConstructionAxis
                        jo_root_wheel = root_comp.jointOrigins.add(jo_root_wheel_in)
                        jo_root_wheel.name = "Eixo de Montagem da Coroa"
                        jo_root_wheel.isLightBulbOn = False

                        jo_wheel_proxy = jo_wheel.createForAssemblyContext(wheel_occ)
                        wheel_j_in = joints.createInput(jo_wheel_proxy, jo_root_wheel)
                        wheel_j_in.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                        wheel_joint = joints.add(wheel_j_in)
                        wheel_joint.name = "Junta Rotativa da Coroa"

                        # 2) Worm revolute joint:
                        # Place the local joint origin in worm_comp on its cylindrical Z axis.
                        # Place the matching root origin at x = a with global Y as the rotation axis.
                        geo_worm = adsk.fusion.JointGeometry.createByPoint(worm_comp.originConstructionPoint)
                        jo_worm_in = worm_comp.jointOrigins.createInput(geo_worm)
                        jo_worm_in.zAxisEntity = worm_comp.zConstructionAxis
                        jo_worm_in.xAxisEntity = worm_comp.xConstructionAxis
                        jo_worm = worm_comp.jointOrigins.add(jo_worm_in)
                        jo_worm.name = "Origem da Junta Rotativa do Sem-fim"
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
                        jo_root_worm.name = "Eixo de Montagem do Sem-fim"
                        jo_root_worm.isLightBulbOn = False

                        jo_worm_proxy = jo_worm.createForAssemblyContext(worm_occ)
                        worm_j_in = joints.createInput(jo_worm_proxy, jo_root_worm)
                        worm_j_in.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                        worm_joint = joints.add(worm_j_in)
                        worm_joint.name = "Junta Rotativa do Sem-fim"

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
                        ml_link.name = f"Transmissão Sem-fim_{params['ratio_i']:.1f} para 1"
                    except Exception as e_joint:
                        ui.messageBox(f"Aviso sobre a junta rotativa:\n{traceback.format_exc()}")

                    ui.messageBox(
                        f"Conjunto de engrenagem sem-fim gerado.\n\n"
                        f"Distância entre centros a: {params['center_distance_a']:.2f} mm\n"
                        f"Relação i: {params['ratio_i']:.2f}:1 (z2 / z1 = {z2} / {z1})\n"
                        f"Ângulo de avanço γ: {params['lead_angle_gamma_deg']:.2f}°\n"
                        f"Sentido da hélice: {'à direita' if direction == 'Right' else 'à esquerda'}\n"
                        f"Fase de montagem: {worm_phase_deg:.1f}° (topo do filete alinhado ao vão da coroa)\n"
                        f"Verificação de autotravamento: {params['self_locking_status']}\n\n"
                        f"Juntas rotativas e vínculo de movimento criados. Uma volta de 360° do sem-fim gira a coroa em "
                        f"{360.0 * z1 / float(z2):.4f}°.\n"
                        f"Arraste o sem-fim ou clique com o botão direito no vínculo de movimento no Navegador para animar."
                    )

                elif "Somente Sem-fim" in target_mode:
                    # Part designs also require a single generated part to be built in the root component.
                    if doc_intent.strategy_for(doc_kind, False) == doc_intent.STRATEGY_PART_NO_JOINTS:
                        _build_into_root("WORM")
                        ui.messageBox(
                            "Sem-fim gerado.\n\n"
                            f"Diâmetro de topo da1: {params['worm_tip_diameter_da1']:.2f} mm\n"
                            f"Comprimento da rosca b1: {params['worm_length_b1']:.2f} mm\n"
                            f"Ângulo de avanço γ: {params['lead_angle_gamma_deg']:.2f}°\n"
                            f"Sentido da hélice: {'à direita' if direction == 'Right' else 'à esquerda'}\n\n"
                            "O documento {} contém o sem-fim como sólido no componente raiz, "
                            "sem componente separado nem juntas de montagem.".format(
                                doc_intent.describe(doc_kind)
                            )
                        )
                        return

                    worm_occ, worm_comp = _new_sub_component(
                        f"SemFim_m{m_mm}_z{z1}", adsk.core.Matrix3D.create()
                    )
                    if worm_occ is None:
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente do sem-fim", _fail_detail()))
                        _build_into_root("WORM")
                    else:
                        w_builder.build_worm(worm_comp, params)
                    ui.messageBox(
                        f"Sem-fim gerado.\n\n"
                        f"Diâmetro de topo da1: {params['worm_tip_diameter_da1']:.2f} mm\n"
                        f"Comprimento da rosca b1: {params['worm_length_b1']:.2f} mm\n"
                        f"Ângulo de avanço γ: {params['lead_angle_gamma_deg']:.2f}°\n"
                        f"Sentido da hélice: {'à direita' if direction == 'Right' else 'à esquerda'}"
                    )

                else:
                    # Wheel Only
                    if doc_intent.strategy_for(doc_kind, False) == doc_intent.STRATEGY_PART_NO_JOINTS:
                        _build_into_root("WHEEL")
                        ui.messageBox(
                            "Coroa gerada.\n\n"
                            f"Diâmetro da garganta da2: {params['wheel_throat_diameter_da2']:.2f} mm\n"
                            f"Largura da face b2: {params['wheel_face_width_b2']:.2f} mm\n"
                            f"Dentes z2: {z2}\n\n"
                            "O documento {} contém a coroa como sólido no componente raiz, "
                            "sem componente separado nem juntas de montagem.".format(
                                doc_intent.describe(doc_kind)
                            )
                        )
                        return

                    wheel_occ, wheel_comp = _new_sub_component(
                        f"Coroa_m{m_mm}_z{z2}", adsk.core.Matrix3D.create()
                    )
                    if wheel_occ is None:
                        if doc_kind == doc_intent.ASSEMBLY:
                            raise RuntimeError(_abort_message("componente da coroa", _fail_detail()))
                        _build_into_root("WHEEL")
                    else:
                        g_builder.build_worm_wheel(wheel_comp, params, quality)
                    ui.messageBox(
                        f"Coroa gerada.\n\n"
                        f"Diâmetro da garganta da2: {params['wheel_throat_diameter_da2']:.2f} mm\n"
                        f"Largura da face b2: {params['wheel_face_width_b2']:.2f} mm\n"
                        f"Dentes z2: {z2}"
                    )

        except Exception:
            ui.messageBox(f"A geração falhou:\n{traceback.format_exc()}")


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
        direction = "Left" if (dir_item and dir_item.selectedItem and "Hélice à Esquerda" in dir_item.selectedItem.name) else "Right"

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
            calc_box.formattedText = "<font color='red'>O módulo deve ser positivo e o fator de diâmetro q deve ser maior que 2.4.</font>"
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
                    "<font color='red'><b>Falha no cálculo ao vivo:</b> "
                    f"{type(exc).__name__}: {exc}</font><br>"
                    "<font color='#cc8800'>Verifique as faixas e unidades dos campos.</font>"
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
            ui.messageBox(f"Não foi possível iniciar o add-in:\n{traceback.format_exc()}")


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
            ui.messageBox(f"Não foi possível parar o add-in:\n{traceback.format_exc()}")
