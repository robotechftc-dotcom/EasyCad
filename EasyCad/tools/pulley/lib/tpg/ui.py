# -*- coding: utf-8 -*-
"""
Command dialog and parameter inputs
======================

The controls are organized by tab:

    Basic     Profile family, size, tooth count, and custom pitch
    Groove    Fillet radius, flank angle, clearance, outside diameter reduction, and groove depth
    Output    Sketch name, replacement, construction curves, text, and polyline fallback
    Results   Live calculation summary

Calculate derived values live and let the user override reference dimensions.
"""

import math
import os
import csv

import adsk.core
import adsk.fusion

from . import geometry as G
from . import profiles as P
from . import gt as GT
from . import xl as XL
from . import bore as BORE

# Input IDs
ID_PROFILE = 'profile_family'
ID_MODEL = 'profile_model'
ID_TEETH = 'teeth'
ID_TEETH_LIST = 'teeth_list'
ID_PITCH = 'pitch'
ID_PITCH_AUTO = 'pitch_auto'
ID_TARGET_PLANE = 'target_plane'
ID_CENTER_POINT = 'center_point'
ID_RBT = 'r_bt_ratio'
ID_THETA = 'theta_deg'
ID_CLEAR = 'clearance'
ID_ODDROP = 'od_drop'
ID_DEPTH = 'depth_ratio'
ID_TIP_FILLET = 'tip_fillet'
ID_GT_SAMPLING = 'gt_sampling_mode'
ID_GT_SAMPLES = 'gt_samples_per_tooth'
ID_GT_TOLERANCE = 'gt_tolerance'
ID_GT_HINT = 'gt_sampling_hint'
ID_COMPACT_GT = 'compact_gt'
ID_RADII = 'pulley_radii'
ID_HEIGHT = 'pulley_height'
ID_BORE = 'bore_type'
ID_BORE_DIA = 'bore_dia'
ID_BORE_FIT = 'bore_fit'
ID_FLANGE = 'flange'
ID_SKETCH_NAME = 'sketch_name'
ID_REPLACE = 'replace'
ID_PITCH_CIRCLE = 'draw_pitch_circle'
ID_ROOT_CIRCLE = 'draw_root_circle'
ID_OUTER_CIRCLE = 'draw_outer_circle'
ID_MOUTH_LINE = 'draw_mouth_line'
ID_CENTER_LINE = 'draw_center_line'
ID_LABELS = 'draw_labels'
ID_FALLBACK = 'sampled_fallback'
ID_SUMMARY = 'summary'
ID_WARN = 'warn'
ID_STATS = 'stats'

_sep_i = [0]


def _sid(tag):
    _sep_i[0] += 1
    return '{0}_{1}'.format(tag, _sep_i[0])


def _set_value_input(inp, expr_str, float_val=None):
    """Set a Fusion ValueCommandInput safely.
    In Fusion the value property is read-only. Set expression instead.
    Also support direct assignment to value in the test stub.
    """
    if inp is None:
        return
    try:
        inp.expression = str(expr_str)
    except Exception:
        pass
    if float_val is not None:
        try:
            inp.value = float_val
        except Exception:
            pass


class Dialog(object):
    """Command dialog state and controls."""

    def __init__(self, design):
        self.design = design
        self.inputs = None
        self.el = {}              # id -> CommandInput
        self.is_dark = True
        self._suppress = False    # Suppress recursive inputChanged events.
        self.units = 'mm'
        self.last_result = None
        self.last_error = ''

    # ------------------------------------------------------------------
    # Build the dialog
    # ------------------------------------------------------------------

    def create(self, inputs):
        self.inputs = inputs
        self._detect_theme()
        self._suppress = True
        try:
            self._build(inputs)
        finally:
            self._suppress = False
        self.update(read_only=False)

    def _detect_theme(self):
        try:
            th = adsk.core.Application.get().preferences.generalPreferences \
                .activeUserInterfaceTheme
            self.is_dark = (th == adsk.core.UserInterfaceThemes
                            .DarkBlueUserInterfaceTheme)
        except Exception:
            self.is_dark = True

    # -- Tabs ------------------------------------------------------------

    def _build(self, inputs):
        tab1 = inputs.addTabCommandInput(_sid('tab'), 'Básico')
        t1 = tab1.children
        self._build_basic(t1)

        tab2 = inputs.addTabCommandInput(_sid('tab'), 'Canal')
        self._build_groove(tab2.children)

        tab3 = inputs.addTabCommandInput(_sid('tab'), 'Saída')
        self._build_output(tab3.children)

        tab4 = inputs.addTabCommandInput(_sid('tab'), 'Resultados')
        self._build_result(tab4.children)

    # -- Basic Parameters -----------------------------------------------

    def _build_basic(self, inp):
        # Two-level family and size selectors.
        def _add_filter_safe(sel_input, filter_name):
            try:
                sel_input.addSelectionFilter(filter_name)
            except Exception:
                pass

        inp.addSeparatorCommandInput(_sid('sep'))

        fams = P.family_ids()
        dd = inp.addDropDownCommandInput(ID_PROFILE, 'Família de Perfil',
                                         adsk.core.DropDownStyles.TextListDropDownStyle)
        for i, fid in enumerate(fams):
            f = P.family(fid)
            label = f['name'] if f['implemented'] else '{0} (Indisponível)'.format(f['name'])
            dd.listItems.add(label, i == 0)
        self.el[ID_PROFILE] = dd
        self._families = fams

        dd2 = inp.addDropDownCommandInput(ID_MODEL, 'Tamanho',
                                          adsk.core.DropDownStyles.TextListDropDownStyle)
        self._fill_models(dd2, fams[0])
        self.el[ID_MODEL] = dd2

        self.el[ID_PITCH_AUTO] = inp.addBoolValueInput(
            ID_PITCH_AUTO, 'Passo Automático (pelo Tamanho)', True, '', True)
        self.el[ID_PITCH] = inp.addValueInput(
            ID_PITCH, 'Passo p', 'mm',
            adsk.core.ValueInput.createByString('5.0 mm'))
        self.el[ID_PITCH].isEnabled = False

        self.el[ID_TEETH] = inp.addIntegerSpinnerCommandInput(
            ID_TEETH, 'Dentes z', 6, 400, 1, 20)

        inp.addTextBoxCommandInput(
            _sid('hint'), '',
            'Informe um número inteiro de dentes. Desative o Passo Automático para digitar um passo personalizado.',
            2, True)

        self.el[ID_RADII] = inp.addTextBoxCommandInput(ID_RADII, 'Raios (mm)', '', 6, True)
        self.el[ID_RADII].isFullWidth = True

        inp.addSeparatorCommandInput(_sid('sep'))
        self.el[ID_HEIGHT] = inp.addValueInput(
            ID_HEIGHT, 'Espessura da Polia (0 = só esboço)', 'mm',
            adsk.core.ValueInput.createByString('10 mm'))
        bore_dd = inp.addDropDownCommandInput(
            ID_BORE, 'Furo Central', adsk.core.DropDownStyles.TextListDropDownStyle)
        for i, name in enumerate(BORE.BORE_ITEMS):
            bore_dd.listItems.add(name, i == 1)
        self.el[ID_BORE] = bore_dd
        self.el[ID_BORE_DIA] = inp.addValueInput(
            ID_BORE_DIA, 'Diâmetro do Furo', 'mm',
            adsk.core.ValueInput.createByString('5 mm'))
        self.el[ID_BORE_FIT] = inp.addValueInput(
            ID_BORE_FIT, 'Folga do Furo (+ solta, - aperta)', 'mm',
            adsk.core.ValueInput.createByString('0 mm'))
        self.el[ID_FLANGE] = inp.addBoolValueInput(
            ID_FLANGE, 'Com borda (flange) nos dois lados', True, '', False)

    def _fill_models(self, dd, fid):
        dd.listItems.clear()
        ids = P.model_ids(fid)
        f = P.family(fid)
        if not ids:
            # List the declared sizes for unsupported families without enabling selection.
            dd.listItems.add('(Não há solucionador de geometria para esta família.)', True)
            dd.isEnabled = False
            return
        dd.isEnabled = True
        for i, mid in enumerate(ids):
            dd.listItems.add(mid, i == 0)

    # -- Groove Geometry ------------------------------------------------

    def _build_groove(self, inp):
        sampling = inp.addDropDownCommandInput(
            ID_GT_SAMPLING, 'Modo de Amostragem GT', adsk.core.DropDownStyles.TextListDropDownStyle)
        sampling.listItems.add('Automático por Limite de Erro', True)
        sampling.listItems.add('Pontos Fixos por Dente', False)
        self.el[ID_GT_SAMPLING] = sampling
        self.el[ID_GT_SAMPLES] = inp.addIntegerSpinnerCommandInput(
            ID_GT_SAMPLES, 'Pontos por Dente', 9, 513, 2, 33)
        self.el[ID_GT_TOLERANCE] = inp.addValueInput(
            ID_GT_TOLERANCE, 'Limite de Erro da Curva GT', 'mm',
            adsk.core.ValueInput.createByString('0.001 mm'))
        self.el[ID_GT_HINT] = inp.addTextBoxCommandInput(
            ID_GT_HINT, '', 'Use um número ímpar que inclua as duas extremidades e o fundo do canal. No modo de curva suave, os pontos amostrados '
            'guiam o ajuste. Mais pontos dão uma aproximação mais fina do perfil teórico.', 2, True)
        inp.addTextBoxCommandInput(
            _sid('hint'), 'Geometria do Canal',
            'Alterar as dimensões HTD cria um perfil personalizado. '
            'As dimensões nominais são fornecidas como referência para o modelo.', 3, True)

        mid = self.current_model()
        p = P.pitch_mm(mid) if mid else 3.0
        spec = G.get_htd_spec(p)

        self.el[ID_RBT] = inp.addValueInput(
            ID_RBT, 'Razão do Raio do Fundo do Canal r_b/p', '',
            adsk.core.ValueInput.createByReal(spec['rb'] / p))
        inp.addTextBoxCommandInput(
            _sid('h'), '', 'Usa as dimensões de cada passo padrão. Um passo personalizado escala as dimensões de referência do 5M.', 2, True)

        self.el[ID_THETA] = inp.addValueInput(
            ID_THETA, 'Ângulo do Perfil do Canal 2β (Referência)', 'deg',
            adsk.core.ValueInput.createByString('{0:g} deg'.format(spec.get('beta', 7.0) * 2.0)))
        inp.addTextBoxCommandInput(
            _sid('h'), '', 'O padrão calcula a largura do canal. Um ângulo manual é usado como digitado e rejeitado se não tiver solução.', 2, True)

        self.el[ID_CLEAR] = inp.addValueInput(
            ID_CLEAR, 'Razão de Folga por Lado c/p', '',
            adsk.core.ValueInput.createByReal(G.HTD['clearance']))
        inp.addTextBoxCommandInput(
            _sid('h'), '',
            'O padrão é 0,00. Ajuste a folga extra por lado para usinagem ou ajuste.', 1, True)

        self.el[ID_ODDROP] = inp.addValueInput(
            ID_ODDROP, 'Razão de Redução do Diâmetro Externo 2δ/p', '',
            adsk.core.ValueInput.createByReal(spec['u'] * 2.0 / p))
        inp.addTextBoxCommandInput(
            _sid('h'), '',
            'Diâmetro externo = diâmetro primitivo − 2δ. Valores padrão de 2δ: 2M 0,508, 3M 0,762 (frequentemente 0,760), 5M 1,144, 8M 1,372 mm.', 2, True)

        self.el[ID_DEPTH] = inp.addValueInput(
            ID_DEPTH, 'Razão da Profundidade do Canal h/p', '',
            adsk.core.ValueInput.createByReal(0.0))
        inp.addTextBoxCommandInput(
            _sid('h'), '',
            'Use 0 para adotar a profundidade de canal de referência.', 1, True)

        self.el[ID_TIP_FILLET] = inp.addValueInput(
            ID_TIP_FILLET, 'Raio de Arredondamento do Topo do Dente r_t', 'mm',
            adsk.core.ValueInput.createByString('{0:.2f} mm'.format(spec.get('rt', 0.10 * p))))
        inp.addTextBoxCommandInput(
            _sid('h'), '',
            'O padrão é a dimensão de referência. O solucionador mantém o raio pedido se a geometria for inviável.', 2, True)

    # -- Output Options -------------------------------------------------

    def _build_output(self, inp):
        self.el[ID_SKETCH_NAME] = inp.addStringValueInput(
            ID_SKETCH_NAME, 'Nome do Esboço', 'Polia Sincronizadora')
        self.el[ID_REPLACE] = inp.addBoolValueInput(
            ID_REPLACE, 'Substituir Esboço de Mesmo Nome', True, '', False)

        inp.addSeparatorCommandInput(_sid('sep'))
        self.el[ID_PITCH_CIRCLE] = inp.addBoolValueInput(
            ID_PITCH_CIRCLE, 'Adicionar Círculo Primitivo (Construção)', True, '', True)
        self.el[ID_ROOT_CIRCLE] = inp.addBoolValueInput(
            ID_ROOT_CIRCLE, 'Adicionar Círculo de Raiz (Construção)', True, '', True)
        self.el[ID_OUTER_CIRCLE] = inp.addBoolValueInput(
            ID_OUTER_CIRCLE, 'Adicionar Círculo Externo (Construção)', True, '', False)
        self.el[ID_MOUTH_LINE] = inp.addBoolValueInput(
            ID_MOUTH_LINE, 'Adicionar Linha da Largura Nominal do Canal (Construção)', True, '', True)
        self.el[ID_CENTER_LINE] = inp.addBoolValueInput(
            ID_CENTER_LINE, 'Adicionar Linhas de Centro do Canal (Construção)', True, '', True)
        self.el[ID_LABELS] = inp.addBoolValueInput(
            ID_LABELS, 'Adicionar Texto de Dimensões', True, '', False)

        inp.addSeparatorCommandInput(_sid('sep'))
        self.el[ID_FALLBACK] = inp.addBoolValueInput(
            ID_FALLBACK, 'Usar Polilinhas se os Arcos Exatos Falharem', True, '', True)
        self.el[ID_COMPACT_GT] = inp.addBoolValueInput(
            ID_COMPACT_GT, 'Curvas GT Suaves (Recomendado)', True, '', True)
        inp.addTextBoxCommandInput(
            _sid('h'), '', 'Ajusta splines ao perfil conjugado para evitar extrusões facetadas pelos pontos amostrados. '
            'Desative para usar polilinhas. Se a criação da spline falhar com a opção ativa, a geração é interrompida.', 3, True)

    # -- Results and Preview --------------------------------------------

    def _build_result(self, inp):
        inp.addTextBoxCommandInput(
            _sid('h'), 'Resultados do Cálculo',
            'O solucionador de geometria atualiza estes valores conforme você altera os campos.', 2, True)

        self.el[ID_SUMMARY] = inp.addTextBoxCommandInput(
            ID_SUMMARY, '', '', 8, True)
        self.el[ID_SUMMARY].isFullWidth = True
        self.el[ID_STATS] = inp.addTextBoxCommandInput(
            ID_STATS, '', '', 3, True)
        self.el[ID_STATS].isFullWidth = True
        self.el[ID_WARN] = inp.addTextBoxCommandInput(
            ID_WARN, '', '', 3, True)
        self.el[ID_WARN].isFullWidth = True

        # This dialog has no image preview.
        # Earlier versions used ImageCommandInput, which failed on some Fusion versions
        # with "invalid argument imageFile" and prevented the dialog from opening.
        # Display the results as numeric text.
        inp.addSeparatorCommandInput(_sid('sep'))
        inp.addTextBoxCommandInput(
            _sid('h'), '',
            'Depois de gerar, encontre o esboço no Navegador. Use os valores exibidos para conferir as dimensões.', 1, True)

    # ------------------------------------------------------------------
    # Read parameters
    # ------------------------------------------------------------------

    def current_family(self):
        """Return the selected profile family ID.

        Read isSelected from listItems. selectedItem.index
        varies across Fusion versions.
        """
        dd = self.el[ID_PROFILE]
        items = dd.listItems
        for i in range(items.count):
            it = items.item(i)
            if it.isSelected and i < len(self._families):
                return self._families[i]
        return self._families[0]

    def current_model(self):
        fid = self.current_family()
        ids = P.model_ids(fid)
        if not ids:
            return None
        dd = self.el[ID_MODEL]
        items = dd.listItems
        for i in range(items.count):
            it = items.item(i)
            if it.isSelected and it.name in ids:
                return it.name
        return ids[0]

    def current_bore(self):
        items = self.el[ID_BORE].listItems
        for i in range(items.count):
            if items.item(i).isSelected:
                return items.item(i).name
        return BORE.BORE_ITEMS[1]

    def read(self):
        """Read all inputs and return a parameter dictionary."""
        fid = self.current_family()
        mid = self.current_model()
        pitch_mm = None
        if mid:
            pitch_mm = P.pitch_mm(mid)

        pitch_auto = self.el[ID_PITCH_AUTO].value
        if not pitch_auto:
            pitch_mm = self.el[ID_PITCH].value * 10.0      # cm -> mm

        # Fusion stores angular values in radians regardless of the displayed unit.
        raw_theta = self.el[ID_THETA].value
        if isinstance(raw_theta, str):
            s = raw_theta.lower().replace('deg', '').replace('度', '').strip()
            theta_deg = float(s)
        else:
            theta_deg = math.degrees(float(raw_theta))

        # Read the selected placement plane and center point entities.
        def _get_selection_entity(inp):
            if inp is not None and getattr(inp, 'selectionCount', 0) > 0:
                try:
                    return inp.selection(0).entity
                except Exception:
                    return None
            return None

        target_plane = _get_selection_entity(self.el.get(ID_TARGET_PLANE))
        center_point = _get_selection_entity(self.el.get(ID_CENTER_POINT))

        tip_fillet_val = self.el[ID_TIP_FILLET].value
        if isinstance(tip_fillet_val, (int, float)):
            tip_fillet_mm = float(tip_fillet_val) * 10.0   # cm -> mm
        else:
            tip_fillet_mm = 0.25

        return {
            'family': fid,
            'model': mid,
            'pitch': pitch_mm,
            'teeth': int(self.el[ID_TEETH].value),
            'target_plane': target_plane,
            'center_point': center_point,
            'r_bt_ratio': self.el[ID_RBT].value,
            'theta_deg': theta_deg,
            'clearance_ratio': self.el[ID_CLEAR].value,
            'od_drop_ratio': self.el[ID_ODDROP].value,
            'depth_ratio': self.el[ID_DEPTH].value,
            'tip_fillet': tip_fillet_mm,
            'height_mm': self.el[ID_HEIGHT].value * 10.0,
            'bore_kind': self.current_bore(),
            'bore_dia_mm': self.el[ID_BORE_DIA].value * 10.0,
            'bore_fit_mm': self.el[ID_BORE_FIT].value * 10.0,
            'flange': self.el[ID_FLANGE].value,
            'sketch_name': self.el[ID_SKETCH_NAME].value,
            'replace': self.el[ID_REPLACE].value,
            'draw_pitch_circle': self.el[ID_PITCH_CIRCLE].value,
            'draw_root_circle': self.el[ID_ROOT_CIRCLE].value,
            'draw_outer_circle': self.el[ID_OUTER_CIRCLE].value,
            'draw_mouth_line': self.el[ID_MOUTH_LINE].value if ID_MOUTH_LINE in self.el else False,
            'draw_center_line': self.el[ID_CENTER_LINE].value if ID_CENTER_LINE in self.el else False,
            'labels': self.el[ID_LABELS].value,
            'sampled_fallback': self.el[ID_FALLBACK].value,
            'gt_sampling_mode': ('point_count' if
                                self.el[ID_GT_SAMPLING].listItems.item(1).isSelected
                                else 'tolerance'),
            'gt_samples_per_tooth': int(self.el[ID_GT_SAMPLES].value),
            'gt_tolerance': self.el[ID_GT_TOLERANCE].value * 10.0,
            'compact_gt': self.el[ID_COMPACT_GT].value,
        }

    # ------------------------------------------------------------------
    # Solve geometry
    # ------------------------------------------------------------------

    def solve(self, p=None):
        """Solve for the current parameters and return (result, error)."""
        if p is None:
            p = self.read()
        pitch = p['pitch']
        if not pitch or pitch <= 0:
            return None, 'O passo deve ser maior que zero.'
        fid = p['family']
        if not P.is_implemented(fid):
            return None, ('Não há solucionador de geometria para a família de perfil {0}.\n'
                          'Os perfis aceitos incluem as dimensões nominais HTD e canais GT teóricos de passo pequeno.'
                          .format((P.family(fid) or {}).get('name', fid)))
        if fid == 'XL':
            res = XL.solve_groove(p['teeth'])
            if not res.ok:
                return None, res.message
            res.target_plane, res.center_point = p.get('target_plane'), p.get('center_point')
            return res, ''
        if fid == 'GT':
            if pitch != P.pitch_mm(p['model']):
                return None, 'O solucionador GT exige o passo do fabricante para o tamanho selecionado.'
            fixed_count = p.get('gt_sampling_mode') == 'point_count'
            key = (p['model'], p['teeth'],
                   0.001 if fixed_count else p.get('gt_tolerance', 0.001),
                   p.get('gt_samples_per_tooth', 33) if fixed_count else None)
            if key != getattr(self, '_gt_cache_key', None):
                res = GT.solve_groove(*key)
                self._gt_cache_key, self._gt_cache_result = key, res
            res = self._gt_cache_result
            if not res.ok:
                return None, res.message
            if p.get('compact_gt', True):
                try:
                    GT.prepare_smooth_profile(res)
                except (ValueError, ArithmeticError) as error:
                    return None, 'Não foi possível calcular as curvas suaves: {0}'.format(error)
            res.target_plane, res.center_point = p.get('target_plane'), p.get('center_point')
            return res, ''
        try:
            spec = G.get_htd_spec(pitch)
            r_bt_ratio = p['r_bt_ratio']
            od_drop_val = p['od_drop_ratio'] * pitch
            flank_angle_deg = p['theta_deg']
            # Use the absolute reference dimensions while the parameters match their defaults.
            std_rbt = spec['rb'] / pitch
            std_oddrop = spec['u'] * 2.0
            std_theta = spec.get('beta', 7.0) * 2.0
            if abs(r_bt_ratio - std_rbt) < 1e-10:
                r_bt_ratio = None
            if abs(od_drop_val - std_oddrop) < 1e-10:
                od_drop_val = None
            if abs(flank_angle_deg - std_theta) < 1e-8:
                flank_angle_deg = None

            res = G.solve_groove(
                pitch, p['teeth'],
                clearance=p['clearance_ratio'] * pitch,
                r_bt_ratio=r_bt_ratio,
                flank_angle_deg=flank_angle_deg,
                od_drop=od_drop_val,
                depth_ratio=None if p.get('depth_ratio') == 0 else p.get('depth_ratio'),
                tip_fillet=p.get('tip_fillet'))
        except Exception as err:
            return None, 'O solucionador de geometria falhou: {0}'.format(err)
        if not res.ok:
            return None, res.message
        if res is not None:
            res.target_plane = p.get('target_plane')
            res.center_point = p.get('center_point')
        return res, ''

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------

    def update(self, read_only=True):
        """Refresh dependent controls and the numeric summary."""
        if self._suppress:
            return
        self._suppress = True
        try:
            self._refresh_enabled()
            self._refresh_text()
        finally:
            self._suppress = False

    def _refresh_enabled(self):
        fid = self.current_family()
        if fid != getattr(self, '_last_family', None):
            self._fill_models(self.el[ID_MODEL], fid)
            self._last_family = fid
        implemented = P.is_implemented(fid)
        self.el[ID_MODEL].isEnabled = implemented and bool(P.model_ids(fid))

        gt_mode = fid == 'GT'
        chain_mode = fid in ('GT', 'XL')
        self.el[ID_BORE_DIA].isVisible = (self.current_bore() == 'Redondo')
        self.el[ID_BORE_FIT].isVisible = (self.current_bore() != 'Sem furo')
        fixed_count = self.el[ID_GT_SAMPLING].listItems.item(1).isSelected
        for input_id in (ID_GT_SAMPLING, ID_GT_SAMPLES, ID_GT_TOLERANCE, ID_GT_HINT):
            self.el[input_id].isVisible = gt_mode
        self.el[ID_GT_SAMPLING].isEnabled = gt_mode
        self.el[ID_GT_SAMPLES].isEnabled = gt_mode and fixed_count
        self.el[ID_GT_TOLERANCE].isEnabled = gt_mode and not fixed_count
        self.el[ID_COMPACT_GT].isEnabled = gt_mode
        self.el[ID_FALLBACK].isEnabled = not (gt_mode and self.el[ID_COMPACT_GT].value)
        self.el[ID_PITCH_AUTO].isEnabled = not chain_mode
        if chain_mode:
            self.el[ID_PITCH_AUTO].value = True
        for input_id in (ID_RBT, ID_THETA, ID_CLEAR, ID_ODDROP, ID_DEPTH, ID_TIP_FILLET):
            self.el[input_id].isEnabled = implemented and not chain_mode
        pitch_auto = self.el[ID_PITCH_AUTO].value
        self.el[ID_PITCH].isEnabled = not pitch_auto
        if pitch_auto:
            mid = self.current_model()
            p = P.pitch_mm(mid) if mid else None
            if p:
                _set_value_input(self.el[ID_PITCH], '{0:.2f} mm'.format(p), p / 10.0)

        # Set the tooth count range for the selected size.
        mid = self.current_model()
        m = P.model(fid, mid) if mid else None
        if m:
            zmin = m.get('z_min', 6)
            zmax = m.get('z_max', 400)
            try:
                cur = int(self.el[ID_TEETH].value)
            except Exception:
                cur = 20
            if cur < zmin:
                self.el[ID_TEETH].value = zmin
            elif cur > zmax:
                self.el[ID_TEETH].value = zmax

        # When the size changes, refresh the recommended values for that size.
        if (fid, mid, self.el[ID_PITCH].value) != getattr(self, '_last_spec_key', None):
            p = P.pitch_mm(mid) if pitch_auto and mid else self.el[ID_PITCH].value * 10.0
            if not p:
                try:
                    p = self.el[ID_PITCH].value * 10.0
                except Exception:
                    p = 3.0
            if p and p > 0 and not chain_mode:
                spec = G.get_htd_spec(p)
                _set_value_input(self.el[ID_TIP_FILLET], '{0:.12g} mm'.format(spec['rt']), spec['rt'] / 10.0)
                _set_value_input(self.el[ID_RBT], '{0:.12g}'.format(spec['rb'] / p), spec['rb'] / p)
                _set_value_input(self.el[ID_ODDROP], '{0:.12g}'.format(spec['u'] * 2.0 / p), spec['u'] * 2.0 / p)
                theta_deg = spec.get('beta', 7.0) * 2.0
                _set_value_input(self.el[ID_THETA], '{0:g} deg'.format(theta_deg), math.radians(theta_deg))
            self._last_model_mid = mid
            self._last_spec_key = (fid, mid, self.el[ID_PITCH].value)

    def _refresh_radii(self, res):
        box = self.el.get(ID_RADII)
        if box is None:
            return
        if res is None:
            box.text = 'Não foi possível calcular os raios com estes valores.'
            return
        lines = [
            'Raio primitivo: {0:.3f} mm  (Ø {1:.3f})'.format(res.pitch_radius, res.pitch_diameter),
            'Raio externo da polia: {0:.3f} mm  (Ø {1:.3f})'.format(res.outer_radius, res.outer_diameter),
            'Raio de raiz (fundo do canal): {0:.3f} mm  (Ø {1:.3f})'.format(res.groove_lowest, res.root_diameter),
        ]
        try:
            from . import solid as SOLID
            if self.el[ID_FLANGE].value:
                rf = res.outer_radius + SOLID.FLANGE_EXTRA_DIA_MM / 2.0
                lines.append('Raio do flange: {0:.3f} mm  (Ø {1:.3f})'.format(rf, 2 * rf))
            kind = self.current_bore()
            if kind != 'Sem furo':
                rb = BORE.bore_radius_mm(kind, self.el[ID_BORE_DIA].value * 10.0, self.el[ID_BORE_FIT].value * 10.0)
                lines.append('Raio do furo: {0:.3f} mm'.format(rb))
        except Exception:
            pass
        box.text = '\n'.join(lines)

    def _refresh_text(self):
        res, err = self.solve()
        self.last_result = res
        self.last_error = err
        self._refresh_radii(res)

        if res is None:
            self.el[ID_SUMMARY].text = 'Não foi possível resolver a geometria:\n{0}'.format(err)
            self.el[ID_STATS].text = ''
            self.el[ID_WARN].text = ''
            return

        if self.current_family() == 'XL':
            self.el[ID_SUMMARY].text = '\n'.join(
                '{0} = {1} {2}'.format(*row) for row in _gt_rows(res, self.read())[:9])
            self.el[ID_STATS].text = (
                'Canal trapezoidal nominal XL (flancos retos de 25°, fundo e topo arredondados).\n'
                'Dimensões de referência: confira com o desenho do seu fabricante.\n'
                '{0} segmentos de perfil'.format(len(G.closed_chain(res))))
            self.el[ID_WARN].text = ''
            return

        if self.current_family() == 'GT':
            smooth = bool(res.smooth_curves) and self.el[ID_COMPACT_GT].value
            self.el[ID_SUMMARY].text = '\n'.join(
                '{0} = {1} {2}'.format(*row) for row in _gt_rows(res, self.read())[:10])
            self.el[ID_STATS].text = (
                'Canal conjugado teórico com folga de usinagem zero. Canais de produção podem diferir.\n'
                '{0} pontos de interpolação por dente. Erro máximo da curva: {1:g} mm\n'
                'Saída estimada: {2} curvas de esboço'.format(
                    res.smooth_samples_per_tooth if smooth else res.samples_per_tooth,
                    res.smooth_error_bound if smooth else res.approximation_tolerance,
                    (2 * len(res.smooth_curves) + 1) * res.teeth if smooth else len(G.closed_chain(res))))
            self.el[ID_WARN].text = '\n'.join(res.warnings)
            return

        fit = G.belt_fit(res)
        lines = [
            'Passo p = {0:.4f} mm      Dentes z = {1}'.format(res.pitch, res.teeth),
            'Diâmetro primitivo Dp = {0:.4f} mm'.format(res.pitch_diameter),
            'Diâmetro externo Do = {0:.4f} mm   (= Dp − {1:.4f})'.format(
                res.outer_diameter, res.pitch_diameter - res.outer_diameter),
            'Diâmetro de raiz Dr = {0:.4f} mm'.format(res.root_diameter),
            'Profundidade do canal h = {0:.4f} mm      Largura do canal s = {1:.4f} mm'.format(
                res.groove_depth, 2.0 * res.groove_half_width),
            'Largura do topo do dente = {0:.4f} mm      Passo circular = {1:.4f} mm'.format(
                res.tip_width, res.pitch),
            'Raio do fundo do canal R = {0:.4f} mm      Ângulo do perfil 2β ≈ {1:.1f}° (referência)'.format(
                res.bottom_arc.radius, res.theta_deg),
            'Arredondamento do topo r_t = {0:.4f} mm      Deslocamento da linha primitiva δ = {1:.4f} mm'.format(
                res.r_tip if res.r_tip is not None else 0.0,
                (res.pitch_diameter - res.outer_diameter) / 2.0),
        ]
        self.el[ID_SUMMARY].text = '\n'.join(lines)

        per_t = len(G.closed_chain(res)) // res.teeth
        self.el[ID_STATS].text = (
            'Folga nominal do topo do dente: {0:.5f} mm (extra: {1:.5f} mm)\n'
            'A conformidade total do perfil e o engrenamento dinâmico não foram verificados.\n'
            'Segmentos do perfil = {2} (= {3} × dentes)'.format(
                fit['tip_gap'], res.clearance,
                per_t * res.teeth, per_t))

        warns = list(res.warnings) + [w[1] for w in fit['warnings']]
        if warns:
            self.el[ID_WARN].text = 'Avisos:\n' + '\n'.join(
                '• ' + w for w in warns[:4])
        else:
            self.el[ID_WARN].text = ''

    # ------------------------------------------------------------------
    # Validate
    # ------------------------------------------------------------------

    def validate(self):
        """Return (ok, message) after checking input ranges."""
        for inp in self.el.values():
            if getattr(inp, 'isEnabled', True) and not getattr(inp, 'isValidExpression', True):
                return False, 'Expressão de parâmetro inválida: {0}'.format(inp.name)
        p = self.read()
        if not p['sketch_name'] or not p['sketch_name'].strip():
            return False, 'Informe um nome para o esboço.'

        pitch = p.get('pitch')
        if pitch is None or pitch <= 0:
            return False, 'O passo deve ser maior que 0 mm.'
        if pitch > 200.0:
            return False, 'O passo excede 200 mm.'

        teeth = p.get('teeth', 0)
        if teeth < 3:
            return False, 'São necessários pelo menos 3 dentes.'
        if teeth > 1000:
            return False, 'O número de dentes excede 1000.'

        if p['family'] in ('GT', 'XL'):
            res, err = self.solve(p)
            if res is None:
                return False, err
            return self._check_bore(p, res)

        clearance = p.get('clearance_ratio', 0.0)
        if clearance < 0:
            return False, 'A razão de folga por lado não pode ser negativa.'
        if clearance > 1.0:
            return False, 'A folga por lado é grande demais. Use uma razão entre 0,0 e 0,3.'

        od_drop = p.get('od_drop_ratio', 0.0)
        if od_drop < 0:
            return False, 'A razão de redução do diâmetro externo não pode ser negativa.'
        if od_drop > 2.0:
            return False, 'A redução do diâmetro externo é grande demais.'

        r_bt_ratio = p.get('r_bt_ratio')
        if r_bt_ratio is not None and r_bt_ratio < 0:
            return False, 'A razão do raio do fundo do canal não pode ser negativa.'

        theta_deg = p.get('theta_deg', 14.0)
        if theta_deg <= 0 or theta_deg >= 90:
            return False, 'O ângulo do perfil do canal deve estar entre 0° e 90°.'

        tip_fillet = p.get('tip_fillet', 0.0)
        if tip_fillet < 0:
            return False, 'O raio de arredondamento do topo do dente não pode ser negativo.'

        res, err = self.solve(p)
        if res is None:
            return False, err

        return self._check_bore(p, res)

    def _check_bore(self, p, res):
        if p.get('height_mm', 0.0) < 0:
            return False, 'A espessura não pode ser negativa.'
        kind = p.get('bore_kind')
        if kind and kind != 'Sem furo':
            dia = p.get('bore_dia_mm', 0.0)
            fit = p.get('bore_fit_mm', 0.0)
            if abs(fit) > 2.0:
                return False, 'A folga do furo deve ficar entre -2 e 2 mm.'
            if kind == 'Redondo' and dia + fit <= 0.5:
                return False, 'O diâmetro do furo deve ser maior que 0.'
            if BORE.bore_radius_mm(kind, dia, fit) >= res.groove_lowest - 1.0:
                return False, ('O furo é grande demais para esta polia (precisa sobrar parede abaixo do fundo do canal, '
                               'Ø de raiz = {0:.2f} mm). Aumente os dentes ou reduza o furo.'.format(res.root_diameter))
        return True, ''


# ---------------------------------------------------------------------------
# Summary for the Fusion Text Commands window and design attributes
# ---------------------------------------------------------------------------

def summary_text(result, opts, messages):
    """Create a plain-text generation summary for display and design attributes."""
    if getattr(result, 'profile_chain', None) is not None:
        lines = ['Gerador de Polia Sincronizadora — Resumo da Geração']
        lines.extend('{0}: {1} {2}'.format(*row) for row in _gt_rows(result, opts))
        lines.append('Parâmetros')
        lines.extend('  {0} = {1}'.format(k, opts[k]) for k in sorted(opts))
        lines.extend(str(m) for m in messages)
        return '\n'.join(lines)
    fit = G.belt_fit(result)
    lines = []
    lines.append('Gerador de Polia Sincronizadora — Resumo da Geração')
    lines.append('=' * 46)
    lines.append('Família de perfil  : {0}'.format(opts.get('family', '')))
    lines.append('Tamanho           : {0}'.format(opts.get('model', '')))
    lines.append('Passo p            : {0:.4f} mm'.format(result.pitch))
    lines.append('Nº de dentes z     : {0}'.format(result.teeth))
    lines.append('-' * 46)
    lines.append('Diâm. primitivo Dp: {0:.4f} mm'.format(result.pitch_diameter))
    lines.append('Diâm. externo Do  : {0:.4f} mm'.format(result.outer_diameter))
    lines.append('Diâm. de raiz Dr  : {0:.4f} mm'.format(result.root_diameter))
    lines.append('Prof. do canal h  : {0:.4f} mm'.format(result.groove_depth))
    lines.append('Larg. topo dente  : {0:.4f} mm'.format(result.tip_width))
    lines.append('-' * 46)
    lines.append('R topo dente corr.: {0:.4f} mm'.format(result.r_bt))
    lines.append('R flanco dente c. : {0:.4f} mm'.format(result.r_bf))
    lines.append('R fundo do canal  : {0:.4f} mm'.format(
        result.bottom_arc.radius if result.bottom_arc else 0.0))
    lines.append('Arred. topo rt    : {0:.4f} mm'.format(
        result.r_tip if result.r_tip is not None else 0.0))
    lines.append('Ângulo do canal   : ≈{0:.1f}° (referência)'.format(result.theta_deg))
    lines.append('-' * 46)
    lines.append('Folga por lado    : {0:.4f} mm'.format(result.clearance))
    lines.append('Folga do topo     : {0:.5f} mm'.format(fit['tip_gap']))
    lines.append('Comparação        : Raiz +{0:.5f}, deslocamento do centro {1:.5f}, R do flanco +{2:.5f}'
                 .format(fit['bottom_excess'], fit['center_shift'],
                         fit['flank_radius_excess']))
    lines.append('Escopo da checagem: Apenas dimensões nominais. Interferência total do perfil e engrenamento dinâmico não foram verificados.')
    for warning in result.warnings:
        lines.append('Aviso             : ' + warning)
    lines.append('-' * 46)
    lines.append('Parâmetros')
    for k in sorted(opts.keys()):
        lines.append('  {0:<18}= {1}'.format(k, opts[k]))
    if messages:
        lines.append('-' * 46)
        lines.append('Detalhes do Processamento')
        for m in messages:
            lines.append('  ' + m)
    return '\n'.join(lines)


def param_rows(result, opts):
    """Return rows for CSV and table exports."""
    if getattr(result, 'profile_chain', None) is not None:
        return _gt_rows(result, opts)
    fit = G.belt_fit(result)
    rows = [
        ('Família de Perfil', opts.get('family', ''), ''),
        ('Tamanho', opts.get('model', ''), ''),
        ('Passo', '{0:.6f}'.format(result.pitch), 'mm'),
        ('Dentes', str(result.teeth), ''),
        ('Diâmetro Primitivo', '{0:.6f}'.format(result.pitch_diameter), 'mm'),
        ('Diâmetro Externo', '{0:.6f}'.format(result.outer_diameter), 'mm'),
        ('Diâmetro de Raiz', '{0:.6f}'.format(result.root_diameter), 'mm'),
        ('Profundidade do Canal', '{0:.6f}'.format(result.groove_depth), 'mm'),
        ('Abertura do Canal', '{0:.6f}'.format(2.0 * result.groove_half_width), 'mm'),
        ('Largura do Topo do Dente', '{0:.6f}'.format(result.tip_width), 'mm'),
        ('Raio do Topo do Dente da Correia', '{0:.6f}'.format(result.r_bt), 'mm'),
        ('Raio do Flanco do Dente da Correia', '{0:.6f}'.format(result.r_bf), 'mm'),
        ('Raio do Fundo do Canal', '{0:.6f}'.format(
            result.bottom_arc.radius if result.bottom_arc else 0.0), 'mm'),
        ('Raio do Flanco do Canal', '{0:.6f}'.format(
            result.flank_arc.radius if result.flank_arc else 0.0), 'mm'),
        ('Folga por Lado', '{0:.6f}'.format(result.clearance), 'mm'),
        ('Folga do Topo do Dente', '{0:.6f}'.format(fit['tip_gap']), 'mm'),
        ('Diferença do Raio do Fundo do Canal', '{0:.6f}'.format(fit['bottom_excess']), 'mm'),
        ('Deslocamento do Centro do Fundo do Canal', '{0:.6f}'.format(fit['center_shift']), 'mm'),
        ('Excesso do Arco do Flanco', '{0:.6f}'.format(fit['flank_radius_excess']), 'mm'),
        ('Ângulo do Flanco', '{0:.4f}'.format(result.theta_deg), 'deg'),
        ('Raio de Arredondamento do Topo do Dente', '{0:.6f}'.format(result.r_tip), 'mm'),
        ('Razão de Redução do Diâmetro Externo', '{0:.6f}'.format(result.od_drop / result.pitch), ''),
        ('Razão do Raio do Topo do Dente', '{0:.6f}'.format(result.r_bt_ratio), ''),
        ('Escopo da Checagem', 'Comparação de dimensões nominais. O engrenamento completo não foi verificado.', ''),
    ]
    return rows


def _gt_rows(result, opts):
    """Report GT solver results using GT-specific metrics."""
    smooth = bool(result.smooth_curves) and opts.get('compact_gt', True)
    return [
        ('Família de Perfil', 'GT Conjugado Teórico' if opts.get('family', 'GT') == 'GT' else 'XL Trapezoidal (nominal)', ''),
        ('Tamanho', opts.get('model', ''), ''),
        ('Passo', '{0:.6f}'.format(result.pitch), 'mm'),
        ('Dentes', str(result.teeth), ''),
        ('Diâmetro Primitivo', '{0:.6f}'.format(result.pitch_diameter), 'mm'),
        ('Diâmetro Externo', '{0:.6f}'.format(result.outer_diameter), 'mm'),
        ('Diâmetro de Raiz', '{0:.6f}'.format(result.root_diameter), 'mm'),
        ('Profundidade do Canal', '{0:.6f}'.format(result.groove_depth), 'mm'),
        ('Comprimento do Arco Externo do Topo do Dente', '{0:.6f}'.format(result.tip_width), 'mm'),
        ('Diferencial da Linha Primitiva', '{0:.6f}'.format(result.od_drop / 2.0), 'mm'),
        ('Folga de Usinagem', '0 (Modelo Teórico)', 'mm'),
        ('Modo de Amostragem', 'Número Fixo de Pontos' if result.sampling_mode == 'point_count' else 'Automático por Limite de Erro', ''),
        ('Tipo de Curva', 'NURBS Cúbica Contínua C2' if smooth else 'Polilinha Amostrada', ''),
        ('Pontos de Interpolação por Dente', result.smooth_samples_per_tooth if smooth else result.samples_per_tooth, ''),
        ('Erro Máximo da Curva', '{0:.9f}'.format(
            result.smooth_error_bound if smooth else result.approximation_tolerance), 'mm'),
        ('Segmentos de Polilinha e Arco Externo', len(G.closed_chain(result)), ''),
        ('Método de Cálculo', str(result.standard_note), ''),
        ('Referência', str(result.source), ''),
        ('Limites do Escopo', 'Perfil teórico, sem tolerâncias de produção nem compensação de deformação dinâmica.', ''),
    ]


def write_csv(path, rows):
    """Export the parameter table as CSV with a UTF-8 BOM for Excel."""
    with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
        writer = csv.writer(fh)
        writer.writerow(('Parâmetro', 'Valor', 'Unidade'))
        writer.writerows(rows)
    return path
