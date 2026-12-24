# -*- coding: utf-8 -*-
"""Correias sincronizadoras.

"Gerador de correias": desenho (esboço 2D) da correia abraçando duas polias.
"Correia personalizada": correia redonda (anel) com sólido, para imprimir em TPU.
As funções de geometria não dependem do Fusion (medidas em mm).
"""
import math

# passo, pld (linha primitiva até o fundo do dente), altura e largura do dente, espessura total
PROFILES = {
    'GT2 2 mm': (2.0, 0.254, 0.75, 1.60, 1.38),
    'GT2 3 mm': (3.0, 0.381, 1.14, 2.39, 2.40),
    'HTD 3M': (3.0, 0.381, 1.17, 1.90, 2.40),
    'HTD 5M': (5.0, 0.5715, 2.06, 3.25, 3.80),
    'XL': (5.08, 0.254, 1.27, 2.57, 2.30),        # trapezoidal, 50 graus (ISO 5296)
}
# dente GT2 igual ao da polia do EasyCad: metade direita em arcos (centro x, centro fundo, raio, ângulo inicial e final)
GT_ARCS = {
    'GT2 2 mm': [(0.8, 0.15, 0.15, -90.0, -166.6632), (-0.318985, -0.11528, 1.0, 13.3368, 44.2070),
                 (0.0, 0.195, 0.555, 44.2070, 90.0)],
    'GT2 3 mm': [(1.195, 0.25, 0.25, -90.0, -168.2960), (-0.538200, -0.109049, 1.52, 11.7040, 36.5551),
                 (0.0, 0.29, 0.85, 36.5551, 90.0)],
}
# largura da ponta dos dentes retos; os outros perfis são arredondados
TIP_WIDTH = {'XL': 1.386}
MIN_PULLEY = 10
MAX_BELT = 400

T = {'min_pulley': 'La polea necesita al menos {0} dientes.', 'max_belt': 'Máximo de {0} dientes en la correa.', 'too_short': 'Los dientes no alcanzan: la correa es demasiado corta. Use al menos {0} dientes.', 'min_round': 'La correa redonda necesita al menos {0} dientes.', 'min_width': 'Use un ancho de al menos 2 mm.', 'no_design': 'Abra un documento de diseño.', 'no_profile': 'No se pudo cerrar el contorno de la correa.', 'width_flat': 'Ancho de la correa (0 = solo el dibujo)', 'flat_name': 'Correa {0} {1}d', 'round_name': 'Correa TPU {0} {1}d', 'profile': 'Perfil', 'z1': 'Dientes de la polea 1', 'z2': 'Dientes de la polea 2', 'teeth': 'Dientes de la correa', 'width': 'Ancho', 'clearance': 'Holgura en los dientes', 'info_flat': 'Distancia entre centros: {0:.2f} mm', 'info_round': 'Diámetro exterior: {0:.1f} mm'}


class BeltError(ValueError):
    pass


def length(r1, r2, c):
    """Comprimento primitivo da correia aberta em duas polias."""
    d = r1 - r2
    return 2.0 * math.sqrt(c * c - d * d) + math.pi * (r1 + r2) + 2.0 * d * math.asin(d / c)


def layout(profile, z1, z2, teeth):
    """Distância entre centros para os dentes pedidos; BeltError se não der."""
    pitch, pld = PROFILES[profile][:2]
    if min(z1, z2) < MIN_PULLEY:
        raise BeltError(T['min_pulley'].format(MIN_PULLEY))
    if teeth > MAX_BELT:
        raise BeltError(T['max_belt'].format(MAX_BELT))
    r1, r2 = z1 * pitch / (2 * math.pi), z2 * pitch / (2 * math.pi)
    closest = (r1 - pld) + (r2 - pld) + 0.5          # polias quase encostando
    need = teeth * pitch
    if length(r1, r2, closest) > need + 1e-9:
        smallest = int(math.ceil(length(r1, r2, closest) / pitch - 1e-9))
        raise BeltError(T['too_short'].format(smallest))
    lo, hi = closest, need
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if length(r1, r2, mid) < need:
            lo = mid
        else:
            hi = mid
    return r1, r2, (lo + hi) / 2.0


class Path:
    """Linha primitiva fechada, anti-horária: ponto e normal para fora em função do comprimento s.
    r1 em (0, 0), r2 em (c, 0). Com c = 0 e r1 = r2 é um círculo."""

    def __init__(self, r1, r2, c):
        self.r1, self.r2, self.c = r1, r2, c
        self.beta = math.asin((r1 - r2) / c) if c > 0 else 0.0
        a = math.pi / 2 - self.beta                   # ângulo do ponto de tangência de cima
        self.a = a
        self.straight = math.sqrt(c * c - (r1 - r2) ** 2) if c > 0 else 0.0
        self.arc2 = 2 * a * r2                        # volta na polia 2 (de -a até +a)
        self.arc1 = (2 * math.pi - 2 * a) * r1        # volta na polia 1 (de +a até 2π - a)
        self.total = self.arc2 + self.arc1 + 2 * self.straight

    def at(self, s):
        s %= self.total
        a, r1, r2, c = self.a, self.r1, self.r2, self.c
        if s < self.arc2:
            t = -a + s / r2
            n = (math.cos(t), math.sin(t))
            return (c + r2 * n[0], r2 * n[1]), n
        s -= self.arc2
        if s < self.straight:                         # trecho de cima, da polia 2 para a 1
            n = (math.cos(a), math.sin(a))
            f = s / self.straight
            p2, p1 = (c + r2 * n[0], r2 * n[1]), (r1 * n[0], r1 * n[1])
            return (p2[0] + (p1[0] - p2[0]) * f, p2[1] + (p1[1] - p2[1]) * f), n
        s -= self.straight
        if s < self.arc1:
            t = a + s / r1
            n = (math.cos(t), math.sin(t))
            return (r1 * n[0], r1 * n[1]), n
        s -= self.arc1
        n = (math.cos(-a), math.sin(-a))              # trecho de baixo, da polia 1 para a 2
        f = s / self.straight
        p1, p2 = (r1 * n[0], r1 * n[1]), (c + r2 * n[0], r2 * n[1])
        return (p1[0] + (p2[0] - p1[0]) * f, p1[1] + (p2[1] - p1[1]) * f), n

    def offset(self, s, d):
        """Ponto a d mm para fora da linha primitiva (negativo = para dentro)."""
        p, n = self.at(s)
        return (p[0] + n[0] * d, p[1] + n[1] * d)


def gt_half(profile):
    """Arcos (início, meio, fim) da metade direita do dente: do vale até a ponta, em (x, fundo)."""
    out = []
    for cx, cy, r, a0, a1 in GT_ARCS[profile]:
        out.append(tuple((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
                         for a in (a0, (a0 + a1) / 2.0, a1)))
    return out


def inner_segments(path, profile, teeth, clearance=0.0):
    """Contorno interno dentado como lista de arcos (início, meio, fim), já fechada."""
    pitch, pld, height, width, _ = PROFILES[profile]
    step = path.total / teeth
    w = width - clearance
    land = -pld
    segments = []
    for k in range(teeth):
        s = k * step
        a, b = s + (step - w) / 2.0, s + (step + w) / 2.0
        next_a = s + step + (step - w) / 2.0
        if profile in GT_ARCS:
            right, k_x, center = gt_half(profile), w / width, s + step / 2.0

            def at(q, side):
                return path.offset(center + side * q[0] * k_x, land - q[1])

            for p, m, q in right:                     # lado esquerdo: do vale até a ponta
                segments.append((at(p, -1), at(m, -1), at(q, -1)))
            for p, m, q in right[::-1]:               # lado direito: da ponta até o vale
                segments.append((at(q, 1), at(m, 1), at(p, 1)))
        elif profile in TIP_WIDTH:                      # trapézio: flanco, ponta e flanco retos
            tip = TIP_WIDTH[profile] - clearance
            pts = [path.offset(a, land), path.offset(s + (step - tip) / 2.0, land - height),
                   path.offset(s + (step + tip) / 2.0, land - height), path.offset(b, land)]
            for p, q in zip(pts, pts[1:]):
                segments.append((p, ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0), q))
        else:
            segments.append((path.offset(a, land), path.offset(s + step / 2.0, land - height), path.offset(b, land)))
        segments.append((path.offset(b, land), path.offset((b + next_a) / 2.0, land), path.offset(next_a, land)))
    return segments


def back_offset(profile):
    """Distância da linha primitiva até as costas da correia."""
    _, pld, height, _, total = PROFILES[profile]
    return total - height - pld


# ---------------------------------------------------------------------------
# Fusion
# ---------------------------------------------------------------------------
try:
    import adsk.core
    import adsk.fusion
except ImportError:          # testes fora do Fusion
    adsk = None


def _draw(sketch, path, profile, teeth, clearance):
    def p3(p):
        return adsk.core.Point3D.create(p[0] / 10.0, p[1] / 10.0, 0)

    curves = sketch.sketchCurves
    sketch.isComputeDeferred = True
    first = last = None
    segments = inner_segments(path, profile, teeth, clearance)
    for i, (a, m, b) in enumerate(segments):
        start = last.endSketchPoint if last else p3(a)
        end = first.startSketchPoint if i == len(segments) - 1 else p3(b)
        chord = math.hypot(b[0] - a[0], b[1] - a[1])
        sag = abs((b[0] - a[0]) * (m[1] - a[1]) - (b[1] - a[1]) * (m[0] - a[0])) / max(chord, 1e-9)
        if sag < 1e-3:
            last = curves.sketchLines.addByTwoPoints(start, end)
        else:
            last = curves.sketchArcs.addByThreePoints(start, p3(m), end)
            # o Fusion pode inverter o sentido do arco: continua pela ponta certa
            if last.startSketchPoint.geometry.distanceTo(p3(b)) < last.endSketchPoint.geometry.distanceTo(p3(b)):
                last = _Flipped(last)
        first = first or last
    off = back_offset(profile)
    if path.c == 0:
        curves.sketchCircles.addByCenterRadius(p3((0, 0)), (path.r1 + off) / 10.0)
    else:
        r1, r2, c, a = path.r1 + off, path.r2 + off, path.c, path.a
        n = (math.cos(a), math.sin(a))
        top2, top1 = (c + r2 * n[0], r2 * n[1]), (r1 * n[0], r1 * n[1])
        arc2 = curves.sketchArcs.addByThreePoints(p3((top2[0], -top2[1])), p3((c + r2, 0)), p3(top2))
        arc1 = curves.sketchArcs.addByThreePoints(p3(top1), p3((-r1, 0)), p3((top1[0], -top1[1])))
        for u, v in ((top2, top1), ((top1[0], -top1[1]), (top2[0], -top2[1]))):
            ends = [q for arc in (arc1, arc2) for q in (arc.startSketchPoint, arc.endSketchPoint)]
            near = lambda w: min(ends, key=lambda q: q.geometry.distanceTo(p3(w)))
            curves.sketchLines.addByTwoPoints(near(u), near(v))
    sketch.isComputeDeferred = False


class _Flipped:
    """Arco guardado ao contrário: troca início e fim."""

    def __init__(self, arc):
        self.startSketchPoint, self.endSketchPoint = arc.endSketchPoint, arc.startSketchPoint


def _design():
    design = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    if design is None:
        raise BeltError(T['no_design'])
    return design


def build_flat(z1, z2, teeth, profile, width=0.0):
    """Gerador de correias: correia em volta das duas polias (largura 0 = só o esboço)."""
    if width != 0.0 and width < 2.0:
        raise BeltError(T['min_width'])
    r1, r2, c = layout(profile, z1, z2, teeth)
    design = _design()
    with _group(design, T['flat_name'].format(profile, teeth)) as peca:
        sketch = peca.comp.sketches.add(peca.comp.xYConstructionPlane)
        sketch.name = T['flat_name'].format(profile, teeth)
        _draw(sketch, Path(r1, r2, c), profile, teeth, 0.0)
        for x in (0.0, c):
            sketch.sketchPoints.add(adsk.core.Point3D.create(x / 10.0, 0, 0))
        if width:
            _extrude(peca.comp, sketch, width, sketch.name)
    return c


def build_round(teeth, profile, width, clearance):
    """Correia personalizada: anel dentado extrudado na largura pedida."""
    pitch, pld, height = PROFILES[profile][:3]
    radius = teeth * pitch / (2 * math.pi)
    if teeth < 2 * MIN_PULLEY:
        raise BeltError(T['min_round'].format(2 * MIN_PULLEY))
    if teeth > MAX_BELT:
        raise BeltError(T['max_belt'].format(MAX_BELT))
    if width < 2.0:
        raise BeltError(T['min_width'])
    design = _design()
    name = T['round_name'].format(profile, teeth)
    with _group(design, name) as peca:
        sketch = peca.comp.sketches.add(peca.comp.xYConstructionPlane)
        sketch.name = name
        _draw(sketch, Path(radius, radius, 0.0), profile, teeth, clearance)
        _extrude(peca.comp, sketch, width, name)
    return 2 * (radius + back_offset(profile))


def _extrude(component, sketch, width, name):
    """Extruda o anel entre os dentes e as costas da correia."""
    ring = [p for p in sketch.profiles if p.profileLoops.count == 2]
    if not ring:
        raise BeltError(T['no_profile'])
    feature = component.features.extrudeFeatures.addSimple(
        ring[0], adsk.core.ValueInput.createByReal(width / 10.0),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    feature.bodies.item(0).name = name


def _group(design, name):
    import sys
    return sys.modules['rt_agrupar'].Peca(design, name)


_handlers = []


def _on(event, base, function):
    class Handler(base):
        def __init__(self):
            super().__init__()

        def notify(self, args):
            try:
                function(args)
            except Exception:
                import traceback
                adsk.core.Application.get().userInterface.messageBox(traceback.format_exc())

    handler = Handler()
    event.add(handler)
    _handlers.append(handler)


def _read(inputs, flat):
    profile = inputs.itemById('profile').selectedItem.name
    teeth = inputs.itemById('teeth').value
    if flat:
        return (inputs.itemById('z1').value, inputs.itemById('z2').value, teeth, profile,
                inputs.itemById('width').value * 10.0)
    return teeth, profile, inputs.itemById('width').value * 10.0, inputs.itemById('clearance').value * 10.0


def _created(flat):
    def created(args):
        command = args.command
        command.isExecutedWhenPreEmpted = False
        inputs = command.commandInputs
        drop = inputs.addDropDownCommandInput('profile', T['profile'], adsk.core.DropDownStyles.TextListDropDownStyle)
        for name in PROFILES:
            drop.listItems.add(name, name == 'HTD 5M')
        if flat:
            inputs.addIntegerSpinnerCommandInput('z1', T['z1'], MIN_PULLEY, 200, 1, 20)
            inputs.addIntegerSpinnerCommandInput('z2', T['z2'], MIN_PULLEY, 200, 1, 40)
            inputs.addIntegerSpinnerCommandInput('teeth', T['teeth'], 10, MAX_BELT, 1, 80)
            inputs.addValueInput('width', T['width_flat'], 'mm', adsk.core.ValueInput.createByReal(0.9))
        else:
            inputs.addIntegerSpinnerCommandInput('teeth', T['teeth'], 2 * MIN_PULLEY, MAX_BELT, 1, 80)
            inputs.addValueInput('width', T['width'], 'mm', adsk.core.ValueInput.createByReal(0.9))
            inputs.addValueInput('clearance', T['clearance'], 'mm', adsk.core.ValueInput.createByReal(0.015))
        inputs.addTextBoxCommandInput('info', '', '', 3, True).isFullWidth = True

        def message(inputs):
            """Texto do resultado e se dá para gerar."""
            try:
                if flat:
                    z1, z2, teeth, profile, width = _read(inputs, True)
                    if width != 0.0 and width < 2.0:
                        return T['min_width'], False
                    return T['info_flat'].format(layout(profile, z1, z2, teeth)[2]), True
                else:
                    teeth, profile = _read(inputs, False)[:2]
                    return T['info_round'].format(teeth * PROFILES[profile][0] / math.pi + 2 * back_offset(profile)), True
            except BeltError as error:
                return str(error), False

        inputs.itemById('info').text = message(inputs)[0]

        def changed(a):
            if a.input.id != 'info':
                all_inputs = a.firingEvent.sender.commandInputs
                all_inputs.itemById('info').text = message(all_inputs)[0]

        def validate(a):
            a.areInputsValid = message(a.firingEvent.sender.commandInputs)[1]

        def execute(a):
            values = _read(a.firingEvent.sender.commandInputs, flat)
            try:
                (build_flat if flat else build_round)(*values)
            except BeltError as error:
                adsk.core.Application.get().userInterface.messageBox(str(error))
                return
            adsk.core.Application.get().activeViewport.fit()

        _on(command.inputChanged, adsk.core.InputChangedEventHandler, changed)
        _on(command.validateInputs, adsk.core.ValidateInputsEventHandler, validate)
        _on(command.execute, adsk.core.CommandEventHandler, execute)

    return created


def register(command_definition, flat):
    _on(command_definition.commandCreated, adsk.core.CommandCreatedEventHandler, _created(flat))
