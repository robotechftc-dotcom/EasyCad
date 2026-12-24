#Author-AI
# Crédito al generador original de engranaje cónico: R. Marchese (vía FusionKit, de Jeremy, MIT).
# Adaptado por Robotech FTC 26914 (traducción, agujero hexagonal y espesor). Licencia MIT: vea la carpeta "licenses".
#Description-Genera un par de engranajes cónicos rectos (piñón y corona) engranados con ejes a 90°.

import adsk.core, adsk.fusion, adsk.cam, traceback
import math
import rt_agrupar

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



def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui  = app.userInterface

        cmdDef = ui.commandDefinitions.itemById('cmdBevelGearGenerator')
        if cmdDef:
            cmdDef.deleteMe()

        cmdDef = ui.commandDefinitions.addButtonDefinition('cmdBevelGearGenerator', 'Generador de Engranaje Cónico (90°)', 'Genera un par de engranajes cónicos rectos con radio de pie, desplazamiento de perfil y holgura.', '')

        onCommandCreated = BevelGearCommandCreatedHandler()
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
        cmdDef = ui.commandDefinitions.itemById('cmdBevelGearGenerator')
        if cmdDef:
            cmdDef.deleteMe()
    except:
        pass

def blank_min_radius(m, z, delta, Re, b, x, ha_star, c_star):
    """Menor raio de material (cm) ao redor do eixo: raiz na extremidade interna."""
    hf = m * (ha_star + c_star - x)
    po_x = Re * math.sin(delta)
    ratio = (Re - b) / Re
    return ratio * (po_x - hf * math.cos(delta))


def update_radii_info(inputs):
    """Mostra raios primitivos e distância do cone (mm) enquanto os campos mudam."""
    try:
        m = inputs.itemById('module').value * 10.0
        z1 = inputs.itemById('teeth1').value
        z2 = inputs.itemById('teeth2').value
        r1, r2 = m * z1 / 2.0, m * z2 / 2.0
        re = math.hypot(r1, r2)
        d1 = math.degrees(math.atan2(z1, z2))
        inputs.itemById('radiiInfo').text = '\n'.join([
            'Radio primitivo del piñón: {0:.3f} mm  (Ø {1:.3f})'.format(r1, 2 * r1),
            'Radio primitivo de la corona: {0:.3f} mm  (Ø {1:.3f})'.format(r2, 2 * r2),
            'Distancia del cono Re: {0:.3f} mm'.format(re),
            'Ángulos de cono: piñón {0:.2f}°  /  corona {1:.2f}°'.format(d1, 90.0 - d1)] + _bore_lines(inputs, m, z1, z2))
    except:
        pass


def _bore_lines(inputs, m, z1, z2):
    out = []
    try:
        b = inputs.itemById('faceWidth').value * 10.0
        ha = inputs.itemById('addendumFactor').value
        c = inputs.itemById('clearanceFactor').value
        Re = m * math.hypot(z1, z2) / 2.0
        for n, titulo, z, x_id, delta in (
                ('1', 'piñón', z1, 'shift1', math.atan2(z1, z2)),
                ('2', 'coroa', z2, 'shift2', math.atan2(z2, z1))):
            kind = inputs.itemById('boreType' + n).selectedItem.name
            if kind == 'Sin agujero':
                continue
            dia = inputs.itemById('boreDia' + n).value * 10.0
            fit = inputs.itemById('boreFit' + n).value * 10.0
            rb = bore_radius_cm(kind, dia / 10.0, fit) * 10.0
            rmin = blank_min_radius(m, z, delta, Re, b, inputs.itemById(x_id).value, ha, c)
            line = 'Radio del agujero del {0}: {1:.3f} mm'.format(titulo, rb)
            if rb >= rmin - 0.5:
                line += '  (ATENCIÓN: demasiado grande; máx. ≈ {0:.2f} mm)'.format(max(rmin - 0.5, 0))
            out.append(line)
    except:
        pass
    return out


class BevelInputChangedHandler(adsk.core.InputChangedEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        try:
            iid = args.input.id
            if iid in ('boreType1', 'boreType2'):
                n = iid[-1]
                args.inputs.itemById('boreDia' + n).isVisible = (args.inputs.itemById(iid).selectedItem.name == 'Redondo')
                args.inputs.itemById('boreFit' + n).isVisible = (args.inputs.itemById(iid).selectedItem.name != 'Sin agujero')
        except:
            pass
        update_radii_info(args.inputs)


class BevelGearCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def __init__(self):
        super().__init__()
    
    def notify(self, args):
        try:
            cmd = args.command
            inputs = cmd.commandInputs
            
            # --- Build the dialog ---
            inputs.addValueInput('module', 'Módulo (m)', 'mm', adsk.core.ValueInput.createByReal(2.0 / 10.0)) 
            inputs.addIntegerSpinnerCommandInput('teeth1', 'Dientes del Piñón (z1)', 5, 500, 1, 15)
            inputs.addIntegerSpinnerCommandInput('teeth2', 'Dientes de la Corona (z2)', 5, 500, 1, 30)
            inputs.addValueInput('faceWidth', 'Ancho de Cara (b)', 'mm', adsk.core.ValueInput.createByReal(12.0 / 10.0))
            inputs.addValueInput('pressureAngle', 'Ángulo de Presión (α)', 'deg', adsk.core.ValueInput.createByReal(math.radians(20.0)))
            
            inputs.addValueInput('shift1', 'Desplazamiento de Perfil del Piñón (x1)', '', adsk.core.ValueInput.createByReal(0.0))
            inputs.addValueInput('shift2', 'Desplazamiento de Perfil de la Corona (x2)', '', adsk.core.ValueInput.createByReal(0.0))
            
            inputs.addValueInput('backlash', 'Juego entre Dientes (j)', 'mm', adsk.core.ValueInput.createByReal(0.1 / 10.0))
            inputs.addValueInput('addendumFactor', 'Coeficiente de Addendum (ha*)', '', adsk.core.ValueInput.createByReal(1.0))
            inputs.addValueInput('clearanceFactor', 'Coeficiente de Holgura en el Pie (c*)', '', adsk.core.ValueInput.createByReal(0.25))
            inputs.addValueInput('rootFillet', 'Radio de Redondeo del Pie (Rf)', 'mm', adsk.core.ValueInput.createByReal(0.3 / 10.0))

            for n, titulo in (('1', 'Piñón'), ('2', 'Corona')):
                dd = inputs.addDropDownCommandInput('boreType' + n, 'Agujero del ' + titulo, adsk.core.DropDownStyles.TextListDropDownStyle)
                for i, name in enumerate(BORE_ITEMS):
                    dd.listItems.add(name, i == 1)
                inputs.addValueInput('boreDia' + n, 'Diámetro del Agujero - ' + titulo, 'mm', adsk.core.ValueInput.createByReal(0.5))
                inputs.addValueInput('boreFit' + n, 'Holgura del agujero (+ flojo, - apretado) - ' + titulo, 'mm', adsk.core.ValueInput.createByReal(0.0))

            info = inputs.addTextBoxCommandInput('radiiInfo', 'Radios (mm)', '', 5, True)
            info.isFullWidth = True
            update_radii_info(inputs)
            onChanged = BevelInputChangedHandler()
            cmd.inputChanged.add(onChanged)
            _handlers.append(onChanged)

            onExecute = BevelGearCommandExecuteHandler()
            cmd.execute.add(onExecute)
            _handlers.append(onExecute)
        except:
            if adsk.core.Application.get().userInterface:
                adsk.core.Application.get().userInterface.messageBox('Error en la interfaz:\n{}'.format(traceback.format_exc()))

class BevelGearCommandExecuteHandler(adsk.core.CommandEventHandler):
    def __init__(self):
        super().__init__()
    
    def notify(self, args):
        try:
            app = adsk.core.Application.get()
            ui  = app.userInterface
            design = app.activeProduct
            root_comp = design.rootComponent

            inputs = args.command.commandInputs

            # --- Read parameters ---
            mod = inputs.itemById('module').value 
            z1 = inputs.itemById('teeth1').value
            z2 = inputs.itemById('teeth2').value
            b = inputs.itemById('faceWidth').value
            alpha = inputs.itemById('pressureAngle').value 
            x1 = inputs.itemById('shift1').value
            x2 = inputs.itemById('shift2').value
            backlash = inputs.itemById('backlash').value 
            ha_star = inputs.itemById('addendumFactor').value
            c_star = inputs.itemById('clearanceFactor').value
            root_fillet_r = inputs.itemById('rootFillet').value 
            bore1 = (inputs.itemById('boreType1').selectedItem.name, inputs.itemById('boreDia1').value, inputs.itemById('boreFit1').value * 10.0)
            bore2 = (inputs.itemById('boreType2').selectedItem.name, inputs.itemById('boreDia2').value, inputs.itemById('boreFit2').value * 10.0)

            if any(k != 'Sin agujero' and abs(v) > 2.0 for k, _, v in (bore1, bore2)):
                ui.messageBox('La holgura del agujero debe estar entre -2 y 2 mm.')
                return

            # Calculate the pitch cone angles.
            delta1 = math.atan(z1 / z2)
            delta2 = math.atan(z2 / z1)
            Re = mod * math.sqrt(z1**2 + z2**2) / 2.0

            if b >= Re:
                ui.messageBox('El ancho de cara (b) debe ser menor que la distancia externa del cono (Re ≈ {:.2f} mm).'.format(Re*10))
                return

            # Create the parent component for the gear pair.
            mat_origin = adsk.core.Matrix3D.create()

            with rt_agrupar.Peca(design, "Conjunto de Engranajes Cónicos (m={})".format(mod*10), pai=root_comp) as peca:
                group_comp = peca.comp
                # Generate the pinion along -Z, with the mesh point flipped underneath.
                mat_pinion = adsk.core.Matrix3D.create()
                mat_pinion.setToRotation(math.pi, adsk.core.Vector3D.create(1,0,0), adsk.core.Point3D.create(0,0,0))
                self.create_single_bevel_gear(group_comp, "Piñón (z={})".format(z1), mat_pinion, mod, z1, delta1, Re, b, alpha, x1, backlash, ha_star, c_star, root_fillet_r, bore1)

                # Rotate the gear 90 degrees so the axes meet at a right angle.
                mat_gear = adsk.core.Matrix3D.create()
                mat_gear.setToRotation(math.pi/2, adsk.core.Vector3D.create(0,1,0), adsk.core.Point3D.create(0,0,0))
                self.create_single_bevel_gear(group_comp, "Corona (z={})".format(z2), mat_gear, mod, z2, delta2, Re, b, alpha, x2, backlash, ha_star, c_star, root_fillet_r, bore2)

        except:
            if adsk.core.Application.get().userInterface:
                adsk.core.Application.get().userInterface.messageBox('Error en la ejecución:\n{}'.format(traceback.format_exc()))

    def create_single_bevel_gear(self, parent_comp, name, transform, m, z, delta, Re, b, alpha, x, backlash, ha_star, c_star, rf, bore=('Sin agujero', 0.0, 0.0)):
        try:
            comp = parent_comp.occurrences.addNewComponent(transform).component
            comp.name = name
            solta = False
        except Exception:    # documento "Peça": cria no componente principal e move depois
            comp, solta = parent_comp, True
        n_esbocos, n_planos = comp.sketches.count, comp.constructionPlanes.count

        # Calculate the geometry.
        ha = m * (ha_star + x)
        hf = m * (ha_star + c_star - x)
        Ri = Re - b
        ratio = Ri / Re

        # _x is the radial coordinate and _y is the axial height.
        Po_x, Po_y = Re * math.sin(delta), Re * math.cos(delta)
        
        To_x, To_y = Po_x + ha * math.cos(delta), Po_y - ha * math.sin(delta)
        Ro_x, Ro_y = Po_x - hf * math.cos(delta), Po_y + hf * math.sin(delta)
        
        Ti_x, Ti_y = Po_x * ratio + (ha * ratio) * math.cos(delta), Po_y * ratio - (ha * ratio) * math.sin(delta)
        Ri_x, Ri_y = Po_x * ratio - (hf * ratio) * math.cos(delta), Po_y * ratio + (hf * ratio) * math.sin(delta)

        # ==========================================
        # 1. Revolve the blank using the corrected 2D coordinates.
        # ==========================================
        sk_blank = comp.sketches.add(comp.xZConstructionPlane)
        lines = sk_blank.sketchCurves.sketchLines
        
        p1 = adsk.core.Point3D.create(0, Ro_y, 0)
        p2 = adsk.core.Point3D.create(Ro_x, Ro_y, 0)
        p3 = adsk.core.Point3D.create(To_x, To_y, 0)
        p4 = adsk.core.Point3D.create(Ti_x, Ti_y, 0)
        p5 = adsk.core.Point3D.create(Ri_x, Ri_y, 0)
        p6 = adsk.core.Point3D.create(0, Ri_y, 0)

        l1 = lines.addByTwoPoints(p1, p2)
        l2 = lines.addByTwoPoints(l1.endSketchPoint, p3)
        l3 = lines.addByTwoPoints(l2.endSketchPoint, p4)
        l4 = lines.addByTwoPoints(l3.endSketchPoint, p5)
        l5 = lines.addByTwoPoints(l4.endSketchPoint, p6)
        l6 = lines.addByTwoPoints(l5.endSketchPoint, l1.startSketchPoint)

        prof_blank = sk_blank.profiles.item(0)
        revolves = comp.features.revolveFeatures
        rev_input = revolves.createInput(prof_blank, comp.zConstructionAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rev_input.setAngleExtent(False, adsk.core.ValueInput.createByReal(math.pi * 2))
        body = revolves.add(rev_input).bodies.item(0)

        # ==========================================
        # 2. Create the cutter plane for the equivalent virtual gear.
        # ==========================================
        pitch_line = lines.addByTwoPoints(adsk.core.Point3D.create(0,0,0), adsk.core.Point3D.create(Po_x, Po_y, 0))
        pitch_line.isConstruction = True
        
        path = comp.features.createPath(pitch_line)
        plane_input = comp.constructionPlanes.createInput()
        plane_input.setByDistanceOnPath(path, adsk.core.ValueInput.createByReal(1.0))
        cut_plane = comp.constructionPlanes.add(plane_input)

        # ==========================================
        # 3. Sketch the tooth space of the virtual spur gear.
        # ==========================================
        sk_cut = comp.sketches.add(cut_plane)
        sk_cut.isComputeDeferred = True

        zv = z / math.cos(delta)
        rv = Re * math.tan(delta)
        rbv = rv * math.cos(alpha)
        rav = rv + ha
        
        # Extend the cut at the root to avoid zero-thickness geometry.
        rfv = rv - hf - (0.05 * m) 
        rext = rav + (0.5 * m) 

        # Use the API transforms to map 2D profile points to 3D and project them onto the cutter plane.
        Po_3d = sk_blank.sketchToModelSpace(adsk.core.Point3D.create(Po_x, Po_y, 0))
        Cv_3d = sk_blank.sketchToModelSpace(adsk.core.Point3D.create(0, Re / math.cos(delta), 0))
        
        po_2d = sk_cut.modelToSketchSpace(Po_3d)
        cv_2d = sk_cut.modelToSketchSpace(Cv_3d)

        theta_sym = math.atan2(po_2d.y - cv_2d.y, po_2d.x - cv_2d.x)
        
        inv_alpha = math.tan(alpha) - alpha
        theta_t_half = (math.pi / (2 * zv)) + (2 * x * math.tan(alpha) / zv) - (backlash / (2 * rv))
        theta_g_half = (math.pi / zv) - theta_t_half

        pts_left, pts_right = [], []
        num_pts = 10
        
        for i in range(num_pts + 1):
            r = rfv + (rext - rfv) * (i / num_pts)
            
            if r <= rbv:
                theta_gap_r = theta_g_half - inv_alpha
            else:
                alpha_r = math.acos(rbv / r)
                inv_r = math.tan(alpha_r) - alpha_r
                theta_gap_r = theta_g_half + (inv_r - inv_alpha)

            angle_l = theta_sym + theta_gap_r
            pts_left.append(adsk.core.Point3D.create(cv_2d.x + r*math.cos(angle_l), cv_2d.y + r*math.sin(angle_l), 0))
            
            angle_r = theta_sym - theta_gap_r
            pts_right.append(adsk.core.Point3D.create(cv_2d.x + r*math.cos(angle_r), cv_2d.y + r*math.sin(angle_r), 0))

        splines = sk_cut.sketchCurves.sketchFittedSplines
        coll_l, coll_r = adsk.core.ObjectCollection.create(), adsk.core.ObjectCollection.create()
        for p in pts_left: coll_l.add(p)
        for p in pts_right: coll_r.add(p)
        
        spline_l = splines.add(coll_l)
        spline_r = splines.add(coll_r)

        cut_lines = sk_cut.sketchCurves.sketchLines
        cut_arcs = sk_cut.sketchCurves.sketchArcs
        
        top_line = cut_lines.addByTwoPoints(spline_l.endSketchPoint, spline_r.endSketchPoint)
        
        mid_root_pt = adsk.core.Point3D.create(cv_2d.x + rfv * math.cos(theta_sym), cv_2d.y + rfv * math.sin(theta_sym), 0)
        root_arc = cut_arcs.addByThreePoints(spline_r.startSketchPoint, mid_root_pt, spline_l.startSketchPoint)

        if rf > 0.001:
            try: cut_arcs.addFillet(spline_l, spline_l.startSketchPoint.geometry, root_arc, spline_l.startSketchPoint.geometry, rf)
            except: pass
            try: cut_arcs.addFillet(spline_r, spline_r.startSketchPoint.geometry, root_arc, spline_r.startSketchPoint.geometry, rf)
            except: pass

        sk_cut.isComputeDeferred = False
        
        prof_cut = None
        max_area = 0
        for i in range(sk_cut.profiles.count):
            prof = sk_cut.profiles.item(i)
            if prof.areaProperties().area > max_area:
                max_area = prof.areaProperties().area
                prof_cut = prof

        # ==========================================
        # 4. Loft-cut the tooth space to the cone apex.
        # ==========================================
        # Use the blank sketch origin at the start of pitch_line as the loft tip.
        apex_pt = pitch_line.startSketchPoint

        lofts = comp.features.loftFeatures
        loft_input = lofts.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
        loft_input.loftSections.add(prof_cut)
        loft_input.loftSections.add(apex_pt) 
        
        # Explicitly select the blank as the body to cut.
        loft_input.participantBodies = [body]

        loft_feat = lofts.add(loft_input)

        # ==========================================
        # 5. Pattern the cut around the axis to form all teeth.
        # ==========================================
        patterns = comp.features.circularPatternFeatures
        loft_coll = adsk.core.ObjectCollection.create()
        loft_coll.add(loft_feat)
        
        pat_input = patterns.createInput(loft_coll, comp.zConstructionAxis)
        pat_input.quantity = adsk.core.ValueInput.createByReal(z)
        # Use the optimized compute mode to avoid Boolean failures.
        pat_input.patternComputeOption = adsk.fusion.PatternComputeOptions.OptimizedPatternCompute
        patterns.add(pat_input)

        # ==========================================
        # 5b. Furo central (corte passante ao longo do eixo).
        # ==========================================
        bore_kind, bore_dia, bore_fit = bore
        if bore_kind != 'Sin agujero':
            rmin = blank_min_radius(m, z, delta, Re, b, x, ha_star, c_star)
            if bore_kind == 'Redondo' and bore_dia + bore_fit / 10.0 <= 0.05:
                adsk.core.Application.get().userInterface.messageBox('Diámetro de agujero no válido en "{}"; creado sin agujero.'.format(name))
            elif bore_radius_cm(bore_kind, bore_dia, bore_fit) >= rmin - 0.05:
                adsk.core.Application.get().userInterface.messageBox('El agujero es demasiado grande para "{}" (debe quedar pared). Creado sin agujero.'.format(name))
            else:
                sk_bore = comp.sketches.add(comp.xYConstructionPlane)
                sk_bore.name = 'Agujero'
                draw_bore(sk_bore, 0.0, 0.0, bore_kind, bore_dia, bore_fit)
                if sk_bore.profiles.count > 0:
                    perfis = adsk.core.ObjectCollection.create()    # o Hub tem vários furos
                    for i in range(sk_bore.profiles.count):
                        perfis.add(sk_bore.profiles.item(i))
                    cut_in = comp.features.extrudeFeatures.createInput(perfis, adsk.fusion.FeatureOperations.CutFeatureOperation)
                    cut_in.setSymmetricExtent(adsk.core.ValueInput.createByReal(2 * Re + 1), False)
                    cut_in.participantBodies = [body]
                    comp.features.extrudeFeatures.add(cut_in)

        # ==========================================
        # 6. Hide the sketches and construction planes.
        # ==========================================
        for i in range(n_esbocos, comp.sketches.count):
            comp.sketches.item(i).isLightBulbOn = False
        for i in range(n_planos, comp.constructionPlanes.count):
            comp.constructionPlanes.item(i).isLightBulbOn = False
        if solta:
            body.name = name
            corpos = adsk.core.ObjectCollection.create()
            corpos.add(body)
            mover = comp.features.moveFeatures.createInput2(corpos)
            mover.defineAsFreeMove(transform)
            comp.features.moveFeatures.add(mover)
