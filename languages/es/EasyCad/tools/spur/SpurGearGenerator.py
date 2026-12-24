# Author: Jeremy (FusionKit, MIT)
# Adaptado por Robotech FTC 26914 (traducción, agujero hexagonal y espesor). Licencia MIT: vea la carpeta "licenses".
#Description-Dibuja un perfil de engranaje evolvente optimizado (con origen, holgura y redondeo de punta).

import adsk.core, adsk.fusion, adsk.cam, traceback
import math
import rt_agrupar

# Keep event handler references alive.
_handlers = []

# ---- Furos (redondo / hexagonal com círculos nos vértices) ----
HUB = 'Hub goBILDA'
REX = 'REX 8 mm'        # eixo goBILDA: redondo de 8 mm cortado por um sextavado de 7 mm
HUB_CENTER_DIA_MM = 14.0     # furo central
HUB_HOLE_DIA_MM = 4.15       # 4 furos dos parafusos
HUB_HOLE_OFFSET_MM = 8.0     # quadrado de 16 x 16 mm (11,314 mm do centro)
HUB_RADIUS_MM = math.hypot(HUB_HOLE_OFFSET_MM, HUB_HOLE_OFFSET_MM) + HUB_HOLE_DIA_MM / 2.0
BORE_ITEMS = ['Sin agujero', 'Redondo', 'Hexagonal 5 mm', 'Hexagonal 7 mm', 'Hexagonal 3/8"', 'Hexagonal 1/2"', REX, HUB]
BORE_HEX_AF_MM = {'Hexagonal 5 mm': 5.0, 'Hexagonal 7 mm': 7.0, 'Hexagonal 3/8"': 9.525, 'Hexagonal 1/2"': 12.7}
BORE_RELIEF_DIA_MM = 0.8


def bore_radius_cm(kind, dia_cm, folga_mm=0.0):
    """Maior raio (cm) ocupado pelo furo, a partir do centro."""
    if kind == 'Redondo':
        return (dia_cm + folga_mm / 10.0) / 2.0
    if kind in BORE_HEX_AF_MM:
        af = (BORE_HEX_AF_MM[kind] + folga_mm) / 10.0
        return af / math.sqrt(3.0) + BORE_RELIEF_DIA_MM / 20.0
    if kind == REX:
        return (8.0 + folga_mm) / 20.0
    if kind == HUB:
        return (HUB_RADIUS_MM + folga_mm / 2.0) / 10.0
    return 0.0


def _draw_rex(sketch, pt, folga_mm=0.0):
    """Perfil REX: 6 faces planas (7 mm entre faces) com os cantos arredondados em 8 mm."""
    R, flat = 4.0 + folga_mm / 2.0, 3.5 + folga_mm / 2.0
    if flat <= R * math.cos(math.radians(30)):    # folga bem negativa: os cantos redondos somem, vira hexágono
        rv = flat / math.cos(math.radians(30))
        v = [(rv * math.cos(math.radians(60 * k + 30)), rv * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        lines = sketch.sketchCurves.sketchLines
        first = lines.addByTwoPoints(pt(*v[0]), pt(*v[1]))
        last = first
        for k in range(2, 6):
            last = lines.addByTwoPoints(last.endSketchPoint, pt(*v[k]))
        lines.addByTwoPoints(last.endSketchPoint, first.startSketchPoint)
        return
    half = math.degrees(math.acos(flat / R))      # meia abertura de cada face plana
    arcs = []
    for k in range(6):
        a0, a1 = math.radians(60 * k + half), math.radians(60 * k + 60 - half)
        mid = math.radians(60 * k + 30)
        arcs.append(sketch.sketchCurves.sketchArcs.addByThreePoints(
            pt(R * math.cos(a0), R * math.sin(a0)), pt(R * math.cos(mid), R * math.sin(mid)),
            pt(R * math.cos(a1), R * math.sin(a1))))
    for k in range(6):
        sketch.sketchCurves.sketchLines.addByTwoPoints(
            arcs[k].endSketchPoint, arcs[(k + 1) % 6].startSketchPoint)


def draw_bore(sketch, cx, cy, kind, dia_cm, folga_mm=0.0):
    """Desenha o furo. Hexagonal: ponta para cima (medida entre faces), círculos R0,4 nos vértices
    com círculos de alívio nos vértices."""
    P3 = adsk.core.Point3D.create
    def pt(x, y=None):
        return P3(cx + x * 0.1, cy + y * 0.1, 0)

    if kind == 'Redondo':
        sketch.sketchCurves.sketchCircles.addByCenterRadius(pt(0, 0), (dia_cm + folga_mm / 10.0) / 2.0)
        return
    if kind == HUB:
        circles = sketch.sketchCurves.sketchCircles
        circles.addByCenterRadius(pt(0, 0), (HUB_CENTER_DIA_MM + max(folga_mm, 0.0)) / 20.0)
        o = HUB_HOLE_OFFSET_MM
        for x, y in ((o, o), (-o, o), (-o, -o), (o, -o)):
            circles.addByCenterRadius(pt(x, y), (HUB_HOLE_DIA_MM + folga_mm) / 20.0)
        return
    if kind == REX:
        _draw_rex(sketch, pt, folga_mm)
        return
    if kind not in BORE_HEX_AF_MM:
        return
    af = BORE_HEX_AF_MM[kind] + folga_mm
    R = af / math.sqrt(3.0)
    r = BORE_RELIEF_DIA_MM / 2.0
    V = [(R * math.cos(math.radians(90 + 60 * k)), R * math.sin(math.radians(90 + 60 * k))) for k in range(6)]

    def toward(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy)
        return (a[0] + r * dx / d, a[1] + r * dy / d)

    arcs = []
    for k in range(6):
        v = V[k]
        a_in = toward(v, V[(k - 1) % 6])
        b_out = toward(v, V[(k + 1) % 6])
        m = (v[0] + r * v[0] / R, v[1] + r * v[1] / R)
        arcs.append(sketch.sketchCurves.sketchArcs.addByThreePoints(
            pt(*a_in), pt(*m), pt(*b_out)))
    for k in range(6):
        sketch.sketchCurves.sketchLines.addByTwoPoints(
            arcs[k].endSketchPoint, arcs[(k + 1) % 6].startSketchPoint)


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui  = app.userInterface

        # Remove the previous command definition.
        cmdDef = ui.commandDefinitions.itemById('cmdAdvancedGearFillet')
        if cmdDef:
            cmdDef.deleteMe()

        cmdDef = ui.commandDefinitions.addButtonDefinition('cmdAdvancedGearFillet', 'Generador de Engranaje Cilíndrico', 'Genera un perfil de engranaje evolvente con centro opcional, holgura y redondeo de pie y de punta.', '')

        onCommandCreated = GearCommandCreatedHandler()
        cmdDef.commandCreated.add(onCommandCreated)
        _handlers.append(onCommandCreated)

        cmdDef.execute()
        adsk.autoTerminate(False)

    except:
        if ui:
            ui.messageBox('Error:\n{}'.format(traceback.format_exc()))

def stop(context):
    try:
        app = adsk.core.Application.get()
        ui  = app.userInterface
        cmdDef = ui.commandDefinitions.itemById('cmdAdvancedGearFillet')
        if cmdDef:
            cmdDef.deleteMe()
    except:
        if ui:
            ui.messageBox('Error:\n{}'.format(traceback.format_exc()))

class GearCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def __init__(self, herringbone=False):
        super().__init__()
        self.herringbone = herringbone
    
    def notify(self, args):
        try:
            cmd = args.command
            inputs = cmd.commandInputs
            
            # --- Default parameters ---
            defaultModule = 2.0  
            defaultTeeth = 20
            defaultPressureAngle = 20.0 
            defaultShift = 0.0 
            defaultAddendumFactor = 1.0 
            defaultClearanceFactor = 0.25 
            defaultBacklash = 0.1 
            defaultRootFillet = 0.2
            defaultTipFillet = 0.0
            defaultThickness = 10.0

            # --- Build the dialog ---
            
            # 1. Module
            inputs.addValueInput('module', 'Módulo (m)', 'mm', adsk.core.ValueInput.createByReal(defaultModule / 10.0)) 
            
            # 2. Tooth count
            inputs.addIntegerSpinnerCommandInput('teeth', 'Dientes (z)', 3, 500, 1, defaultTeeth)
            
            # 3. Pressure angle
            inputs.addValueInput('pressureAngle', 'Ángulo de Presión (α)', 'deg', adsk.core.ValueInput.createByReal(math.radians(defaultPressureAngle)))
            
            # 4. Profile shift coefficient
            inputs.addValueInput('shift', 'Coeficiente de Desplazamiento de Perfil (x)', '', adsk.core.ValueInput.createByReal(defaultShift))
            
            # 5. Backlash
            inputs.addValueInput('backlash', 'Adelgazamiento del Diente / Juego (j)', 'mm', adsk.core.ValueInput.createByReal(defaultBacklash / 10.0))

            # 6. Addendum coefficient
            inputs.addValueInput('addendumFactor', 'Coeficiente de Addendum (ha*)', '', adsk.core.ValueInput.createByReal(defaultAddendumFactor))
            
            # 7. Clearance coefficient
            inputs.addValueInput('clearanceFactor', 'Coeficiente de Holgura en el Pie (c*)', '', adsk.core.ValueInput.createByReal(defaultClearanceFactor))

            # 8. Root fillet radius
            inputs.addValueInput('rootFillet', 'Radio de Redondeo del Pie (Rf)', 'mm', adsk.core.ValueInput.createByReal(defaultRootFillet / 10.0))
            
            # 9. Tip fillet radius
            inputs.addValueInput('tipFillet', 'Radio de Redondeo de la Punta (Rt)', 'mm', adsk.core.ValueInput.createByReal(defaultTipFillet / 10.0))

            # 10. Thickness (extrusion). 0 keeps only the sketch.
            inputs.addValueInput('thickness', 'Espesor del Engranaje (0 = solo boceto)', 'mm', adsk.core.ValueInput.createByReal(defaultThickness / 10.0))

            if self.herringbone:
                inputs.addValueInput('helixAngle', 'Ángulo de la Hélice (β)', 'deg', adsk.core.ValueInput.createByReal(math.radians(20.0)))
                inputs.addBoolValueInput('mirrored', 'Espejada (mano opuesta, para engranar con la otra)', True, '', False)

            # 11. Bore (furo central)
            dd = inputs.addDropDownCommandInput('boreType', 'Agujero Central', adsk.core.DropDownStyles.TextListDropDownStyle)
            for i, name in enumerate(BORE_ITEMS):
                dd.listItems.add(name, i == 1)
            inputs.addValueInput('boreDia', 'Diámetro del Agujero', 'mm', adsk.core.ValueInput.createByReal(0.5))
            inputs.addValueInput('boreFit', 'Holgura del agujero (+ flojo, - apretado)', 'mm', adsk.core.ValueInput.createByReal(0.0))

            info = inputs.addTextBoxCommandInput('radiiInfo', 'Radios (mm)', '', 5, True)
            info.isFullWidth = True
            update_radii_info(inputs)

            onChanged = GearInputChangedHandler()
            cmd.inputChanged.add(onChanged)
            _handlers.append(onChanged)

            onExecute = GearCommandExecuteHandler(self.herringbone)
            cmd.execute.add(onExecute)
            _handlers.append(onExecute)
        except:
            if adsk.core.Application.get().userInterface:
                adsk.core.Application.get().userInterface.messageBox('Error en la interfaz:\n{}'.format(traceback.format_exc()))

def largest_profile(sketch):
    best, best_area = None, 0.0
    for i in range(sketch.profiles.count):
        prof = sketch.profiles.item(i)
        area = prof.areaProperties().area
        if area > best_area:
            best_area, best = area, prof
    return best


def update_radii_info(inputs):
    """Mostra os raios da engrenagem (mm) conforme os campos mudam."""
    try:
        box = inputs.itemById('radiiInfo')
        m = inputs.itemById('module').value * 10.0
        z = inputs.itemById('teeth').value
        x = inputs.itemById('shift').value
        ha = inputs.itemById('addendumFactor').value
        c = inputs.itemById('clearanceFactor').value
        rp = m * z / 2.0
        rt = rp + m * (ha + x)
        rr = rp - m * (ha + c - x)
        kind = inputs.itemById('boreType').selectedItem.name
        dia = inputs.itemById('boreDia').value * 10.0
        fit = inputs.itemById('boreFit').value * 10.0
        lines = ['Radio primitivo: {0:.3f} mm  (Ø {1:.3f})'.format(rp, 2 * rp),
                 'Radio exterior (punta): {0:.3f} mm  (Ø {1:.3f})'.format(rt, 2 * rt),
                 'Radio de raíz (pie): {0:.3f} mm  (Ø {1:.3f})'.format(rr, 2 * rr)]
        if kind != 'Sin agujero':
            rb = bore_radius_cm(kind, dia / 10.0, fit) * 10.0
            lines.append('Radio del agujero: {0:.3f} mm'.format(rb))
            if rb >= rr - 0.5:
                lines.append('ATENCIÓN: agujero demasiado grande para este engranaje.')
        box.text = '\n'.join(lines)
    except:
        pass


class GearInputChangedHandler(adsk.core.InputChangedEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        try:
            inputs = args.inputs
            if args.input.id == 'boreType':
                inputs.itemById('boreDia').isVisible = (inputs.itemById('boreType').selectedItem.name == 'Redondo')
                inputs.itemById('boreFit').isVisible = (inputs.itemById('boreType').selectedItem.name != 'Sin agujero')
            update_radii_info(inputs)
        except:
            pass

class GearCommandExecuteHandler(adsk.core.CommandEventHandler):
    def __init__(self, herringbone=False):
        super().__init__()
        self.herringbone = herringbone
    
    def notify(self, args):
        try:
            app = adsk.core.Application.get()
            ui  = app.userInterface
            
            design = adsk.fusion.Design.cast(app.activeProduct)
            if not design:
                ui.messageBox('Abra primero un documento de diseño de Fusion.')
                return
            inputs = args.command.commandInputs

            # --- Read geometry parameters ---
            mod = inputs.itemById('module').value 
            z = inputs.itemById('teeth').value
            alpha = inputs.itemById('pressureAngle').value 
            x = inputs.itemById('shift').value
            backlash = inputs.itemById('backlash').value 
            
            ha_star = inputs.itemById('addendumFactor').value
            c_star = inputs.itemById('clearanceFactor').value
            
            root_fillet_r = inputs.itemById('rootFillet').value 
            tip_fillet_r = inputs.itemById('tipFillet').value 
            thickness = inputs.itemById('thickness').value
            bore_kind = inputs.itemById('boreType').selectedItem.name
            bore_dia = inputs.itemById('boreDia').value
            bore_fit = inputs.itemById('boreFit').value * 10.0
            if bore_kind != 'Sin agujero' and abs(bore_fit) > 2.0:
                ui.messageBox('La holgura del agujero debe estar entre -2 y 2 mm.')
                return

            comp = design.activeComponent
            r_root = (mod * z) / 2.0 - mod * (ha_star + c_star - x)
            if bore_kind != 'Sin agujero':
                if bore_kind == 'Redondo' and bore_dia + bore_fit / 10.0 <= 0.05:
                    ui.messageBox('Diámetro de agujero no válido; el engranaje se creará sin agujero.')
                    bore_kind = 'Sin agujero'
                elif bore_radius_cm(bore_kind, bore_dia, bore_fit) >= r_root - 0.05:
                    ui.messageBox('El agujero es demasiado grande para este engranaje (debe quedar pared en el pie del diente). El engranaje se creará sin agujero.')
                    bore_kind = 'Sin agujero'

            nome = ('Engranaje Espina de Pescado z={}' if self.herringbone else 'Engranaje Cilíndrico z={}').format(z)
            with rt_agrupar.Peca(design, nome) as peca:
                comp = peca.comp
                if self.herringbone:
                    self.build_herringbone(comp, ui, inputs, mod, z, alpha, x, backlash, ha_star, c_star,
                                           root_fillet_r, tip_fillet_r, thickness, bore_kind, bore_dia, bore_fit)
                    return

                # --- Novo esboço no plano XY, centro na origem ---
                sketch = comp.sketches.add(comp.xYConstructionPlane)
                sketch.name = 'Engranaje Cilíndrico z={}'.format(z)
                center_geo = adsk.core.Point3D.create(0, 0, 0)

                self.draw_gear(sketch, center_geo, mod, z, alpha, x, backlash, ha_star, c_star, root_fillet_r, tip_fillet_r)

                # Furo central no mesmo esboço (vira anel na extrusão).
                if bore_kind != 'Sin agujero':
                    draw_bore(sketch, 0.0, 0.0, bore_kind, bore_dia, bore_fit)

                # --- Extrude the gear body ---
                if thickness > 0.0001:
                    best = largest_profile(sketch)
                    if best is None:
                        ui.messageBox('El boceto se creó, pero no formó un perfil cerrado para extruir.')
                    else:
                        ext_in = comp.features.extrudeFeatures.createInput(best, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
                        ext_in.setDistanceExtent(False, adsk.core.ValueInput.createByReal(thickness))
                        feat = comp.features.extrudeFeatures.add(ext_in)
                        try:
                            feat.bodies.item(0).name = 'Engranaje Cilíndrico z={}'.format(z)
                        except:
                            pass
                    sketch.isLightBulbOn = False

                return

        except:
            if adsk.core.Application.get().userInterface:
                adsk.core.Application.get().userInterface.messageBox('Error en la ejecución:\n{}'.format(traceback.format_exc()))

    def build_herringbone(self, comp, ui, inputs, mod, z, alpha, x, backlash, ha_star, c_star,
                          root_fillet_r, tip_fillet_r, thickness, bore_kind, bore_dia, bore_fit=0.0):
        """Espinha de peixe: metade inferior por varredura com torção (twist) ao longo de uma
        reta no eixo Z, e a metade superior por espelho no plano do meio. Poucos esboços:
        perfil, trajetória (e furo, se houver) + 1 plano de espelho."""
        if thickness <= 0.0001:
            ui.messageBox('La espina de pescado necesita un espesor mayor que 0.')
            return
        helix = inputs.itemById('helixAngle').value
        mirrored = inputs.itemById('mirrored').value
        sign = -1.0 if mirrored else 1.0
        r_pitch = mod * z / 2.0
        half_t = thickness / 2.0
        twist = sign * half_t * math.tan(helix) / r_pitch          # giro de cada metade (rad)
        made = []

        # 1. Perfil da engrenagem no plano XY
        sk_prof = comp.sketches.add(comp.xYConstructionPlane)
        sk_prof.name = 'Espina de pescado z={} - perfil'.format(z)
        self.draw_gear(sk_prof, adsk.core.Point3D.create(0, 0, 0), mod, z, alpha, x, backlash,
                       ha_star, c_star, root_fillet_r, tip_fillet_r)
        prof = largest_profile(sk_prof)
        if prof is None:
            ui.messageBox('No se pudo formar el perfil cerrado del engranaje.')
            return
        made.append(sk_prof)

        # 2. Trajetória: reta de 0 até a metade da espessura, ao longo de +Z
        sk_path = comp.sketches.add(comp.xZConstructionPlane)
        sk_path.name = 'Espina de pescado z={} - trayectoria'.format(z)
        line = sk_path.sketchCurves.sketchLines.addByTwoPoints(
            adsk.core.Point3D.create(0, 0, 0), adsk.core.Point3D.create(0, half_t, 0))
        if line.worldGeometry.endPoint.z < 0:
            line.deleteMe()
            line = sk_path.sketchCurves.sketchLines.addByTwoPoints(
                adsk.core.Point3D.create(0, 0, 0), adsk.core.Point3D.create(0, -half_t, 0))
        made.append(sk_path)
        path = comp.features.createPath(line)

        # 3. Varredura com torção = metade inferior
        sweeps = comp.features.sweepFeatures
        si = sweeps.createInput(prof, path, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        si.orientation = adsk.fusion.SweepOrientationTypes.PerpendicularOrientationType
        si.twistAngle = adsk.core.ValueInput.createByReal(twist)
        body = sweeps.add(si).bodies.item(0)

        # 4. Espelho no plano do meio = metade superior (hélice oposta, formando o V)
        pin = comp.constructionPlanes.createInput()
        pin.setByOffset(comp.xYConstructionPlane, adsk.core.ValueInput.createByReal(half_t))
        mid_plane = comp.constructionPlanes.add(pin)
        mid_plane.name = 'Plano medio'
        mirrors = comp.features.mirrorFeatures
        bodies = adsk.core.ObjectCollection.create()
        bodies.add(body)
        mi = mirrors.createInput(bodies, mid_plane)
        mi.isCombine = True
        mirrors.add(mi)
        try:
            body.name = 'Engranaje Espina de Pescado z={}{}'.format(z, ' (espejada)' if mirrored else '')
        except:
            pass

        # 5. Furo central (corte passante)
        if bore_kind != 'Sin agujero':
            sk_bore = comp.sketches.add(comp.xYConstructionPlane)
            sk_bore.name = 'Agujero'
            draw_bore(sk_bore, 0.0, 0.0, bore_kind, bore_dia, bore_fit)
            bprof = adsk.core.ObjectCollection.create()    # o Hub tem vários furos
            for i in range(sk_bore.profiles.count):
                bprof.add(sk_bore.profiles.item(i))
            if bprof.count == 0:
                ui.messageBox('El agujero se dibujó, pero no formó un perfil cerrado para el corte.')
            else:
                cut_in = comp.features.extrudeFeatures.createInput(bprof, adsk.fusion.FeatureOperations.CutFeatureOperation)
                # Corte nos dois sentidos, cobrindo toda a espessura da engrenagem.
                cut_in.setTwoSidesDistanceExtent(adsk.core.ValueInput.createByReal(thickness + 0.2),
                                                 adsk.core.ValueInput.createByReal(0.2))
                bodies_cut = adsk.core.ObjectCollection.create()
                for i in range(comp.bRepBodies.count):
                    bodies_cut.add(comp.bRepBodies.item(i))
                cut_in.participantBodies = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count)]
                comp.features.extrudeFeatures.add(cut_in)
            made.append(sk_bore)

        for sk in made:
            sk.isLightBulbOn = False
        mid_plane.isLightBulbOn = False

    def draw_gear(self, sketch, center_pt, mod, z, alpha, x, backlash, ha_star, c_star, root_fillet_r, tip_fillet_r, phase=0.0):
        sketch.isComputeDeferred = True 
        
        splines = sketch.sketchCurves.sketchFittedSplines
        lines = sketch.sketchCurves.sketchLines
        arcs = sketch.sketchCurves.sketchArcs

        # --- A. Basic geometry (cm) ---
        r_pitch = (mod * z) / 2.0
        r_base = r_pitch * math.cos(alpha)
        r_tip = r_pitch + mod * (ha_star + x)
        r_root = r_pitch - mod * (ha_star + c_star - x)

        inv_alpha = math.tan(alpha) - alpha
        
        angle_half_thick_pitch = (math.pi / (2.0 * z)) + (2.0 * x * math.tan(alpha) / z)
        angle_reduction_per_side = (backlash / 2.0) / r_pitch
        angle_half_thick_pitch -= angle_reduction_per_side

        angle_pitch = 2.0 * math.pi / z
        angle_to_root_mid = angle_pitch / 2.0 

        # --- B. Calculate key points for one tooth relative to (0, 0) ---
        
        def get_inv_point(r_curr, is_right):
            if r_curr <= r_base: alpha_r = 0.0
            else: alpha_r = math.acos(r_base / r_curr)
            inv_r = math.tan(alpha_r) - alpha_r
            delta = angle_half_thick_pitch + inv_alpha - inv_r
            angle = (math.pi/2.0) - delta if is_right else (math.pi/2.0) + delta
            return adsk.core.Point3D.create(r_curr * math.cos(angle), r_curr * math.sin(angle), 0)

        base_points_left = []
        base_points_right = []
        num_points = 5 
        start_r_inv = max(r_base, r_root)
        
        for i in range(num_points + 1):
            r_curr = start_r_inv + (r_tip - start_r_inv) * (i / float(num_points))
            base_points_left.append(get_inv_point(r_curr, False))
            base_points_right.append(get_inv_point(r_curr, True))

        pt_tip_mid = adsk.core.Point3D.create(0, r_tip, 0)

        # Undercut logic
        has_undercut = r_base > (r_root + 0.001)
        pt_root_left_undercut = None
        pt_root_right_undercut = None

        if has_undercut:
            p0 = base_points_left[0]
            ang = math.atan2(p0.y, p0.x)
            pt_root_left_undercut = adsk.core.Point3D.create(r_root*math.cos(ang), r_root*math.sin(ang), 0)
            p0 = base_points_right[0]
            ang = math.atan2(p0.y, p0.x)
            pt_root_right_undercut = adsk.core.Point3D.create(r_root*math.cos(ang), r_root*math.sin(ang), 0)

        # Root mid points
        ang_root_mid_l = (math.pi/2.0) + angle_to_root_mid
        pt_root_mid_l = adsk.core.Point3D.create(r_root*math.cos(ang_root_mid_l), r_root*math.sin(ang_root_mid_l), 0)
        ang_root_mid_r = (math.pi/2.0) - angle_to_root_mid
        pt_root_mid_r = adsk.core.Point3D.create(r_root*math.cos(ang_root_mid_r), r_root*math.sin(ang_root_mid_r), 0)

        # --- C. Coordinate transform ---
        def transform_pt(pt, theta):
            c = math.cos(theta)
            s = math.sin(theta)
            x_rot = pt.x * c - pt.y * s
            y_rot = pt.x * s + pt.y * c
            return adsk.core.Point3D.create(x_rot + center_pt.x, y_rot + center_pt.y, 0)

        def transform_points(pts, theta):
            return [transform_pt(p, theta) for p in pts]

        # --- D. Draw each tooth ---
        for i in range(z):
            theta = i * angle_pitch + phase 

            # 1. Transform the coordinates.
            curr_pts_left = transform_points(base_points_left, theta)
            curr_pts_right = transform_points(base_points_right, theta)
            curr_pt_tip = transform_pt(pt_tip_mid, theta)
            
            curr_root_mid_l = transform_pt(pt_root_mid_l, theta)
            curr_root_mid_r = transform_pt(pt_root_mid_r, theta)

            # 2. Draw the involutes.
            coll_l = adsk.core.ObjectCollection.create()
            for p in curr_pts_left: coll_l.add(p)
            spline_l = splines.add(coll_l)

            coll_r = adsk.core.ObjectCollection.create()
            for p in curr_pts_right: coll_r.add(p)
            spline_r = splines.add(coll_r)

            # 3. Draw the tip arc.
            # Save the endpoints as initial guesses for the fillets.
            tip_corner_l = spline_l.endSketchPoint.geometry
            tip_corner_r = spline_r.endSketchPoint.geometry
            
            arc_tip = arcs.addByThreePoints(spline_l.endSketchPoint, curr_pt_tip, spline_r.endSketchPoint)

            # Tip fillets
            if tip_fillet_r > 0.001:
                try:
                    # Left tip fillet
                    arcs.addFillet(spline_l, tip_corner_l, arc_tip, tip_corner_l, tip_fillet_r)
                except: pass

                try:
                    # Right tip fillet
                    arcs.addFillet(spline_r, tip_corner_r, arc_tip, tip_corner_r, tip_fillet_r)
                except: pass

            # 4. Join the root.
            leg_l_end = spline_l.startSketchPoint
            leg_r_end = spline_r.startSketchPoint
            
            obj_for_fillet_l = spline_l 
            obj_for_fillet_r = spline_r

            if has_undercut:
                curr_undercut_l = transform_pt(pt_root_left_undercut, theta)
                curr_undercut_r = transform_pt(pt_root_right_undercut, theta)
                
                line_l = lines.addByTwoPoints(leg_l_end, curr_undercut_l)
                line_r = lines.addByTwoPoints(leg_r_end, curr_undercut_r)
                
                leg_l_end = line_l.endSketchPoint
                leg_r_end = line_r.endSketchPoint
                
                obj_for_fillet_l = line_l 
                obj_for_fillet_r = line_r

            # 5. Draw the root arc.
            ang_start_l = math.atan2(leg_l_end.geometry.y - center_pt.y, leg_l_end.geometry.x - center_pt.x)
            ang_end_l = math.atan2(curr_root_mid_l.y - center_pt.y, curr_root_mid_l.x - center_pt.x)
            
            diff = ang_end_l - ang_start_l
            while diff <= -math.pi: diff += 2*math.pi
            while diff > math.pi: diff -= 2*math.pi
            ang_mid_l = ang_start_l + diff/2.0
            
            pt_mid_arc_l = adsk.core.Point3D.create(
                center_pt.x + r_root*math.cos(ang_mid_l), 
                center_pt.y + r_root*math.sin(ang_mid_l), 0)
            
            arc_root_l = arcs.addByThreePoints(leg_l_end, pt_mid_arc_l, curr_root_mid_l)

            ang_start_r = math.atan2(leg_r_end.geometry.y - center_pt.y, leg_r_end.geometry.x - center_pt.x)
            ang_end_r = math.atan2(curr_root_mid_r.y - center_pt.y, curr_root_mid_r.x - center_pt.x)
            
            diff = ang_end_r - ang_start_r
            while diff <= -math.pi: diff += 2*math.pi
            while diff > math.pi: diff -= 2*math.pi
            ang_mid_r = ang_start_r + diff/2.0
            
            pt_mid_arc_r = adsk.core.Point3D.create(
                center_pt.x + r_root*math.cos(ang_mid_r), 
                center_pt.y + r_root*math.sin(ang_mid_r), 0)
            
            arc_root_r = arcs.addByThreePoints(leg_r_end, pt_mid_arc_r, curr_root_mid_r)

            # 6. Add root fillets.
            if root_fillet_r > 0.001:
                try:
                    arcs.addFillet(obj_for_fillet_l, leg_l_end.geometry, arc_root_l, leg_l_end.geometry, root_fillet_r)
                except: pass 

                try:
                    arcs.addFillet(obj_for_fillet_r, leg_r_end.geometry, arc_root_r, leg_r_end.geometry, root_fillet_r)
                except: pass

        sketch.isComputeDeferred = False