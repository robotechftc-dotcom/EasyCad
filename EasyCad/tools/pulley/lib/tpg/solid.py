# -*- coding: utf-8 -*-
"""Extrusão da polia em sólido (parte dentada + flanges opcionais)."""

import math

import adsk.core
import adsk.fusion

from . import geometry as G
from . import bore as BORE

MM = 0.1
FLANGE_THICKNESS_MM = 1.5     # espessura de cada flange
FLANGE_EXTRA_DIA_MM = 4.0     # Ø do flange = Ø externo + este valor
FLANGE_CHAMFER_MM = 1.3       # chanfro interno na borda externa de cada flange


def _expected_area_mm2(res, opts):
    pts = G.sample_chain(G.closed_chain(res), 0.01)
    area = abs(G.polygon_area(pts))
    return area - BORE.bore_area_mm2(opts.get('bore_kind'), opts.get('bore_dia_mm', 0.0), opts.get('bore_fit_mm', 0.0))


def _pick_profile(sketch, target_mm2):
    best, best_err = None, None
    for i in range(sketch.profiles.count):
        prof = sketch.profiles.item(i)
        area_mm2 = prof.areaProperties().area * 100.0     # cm² -> mm²
        err = abs(area_mm2 - target_mm2)
        if best is None or err < best_err:
            best, best_err = prof, err
    return best


def build_solid(component, out, res, opts):
    """Cria o corpo sólido a partir do esboço gerado. Devolve lista de mensagens."""
    msgs = []
    sketch = out['sketch']
    cx, cy = out['center']
    height_cm = float(opts.get('height_mm', 0.0)) * MM
    if height_cm <= 1e-6:
        return ['Espessura 0: foi criado apenas o esboço.']

    prof = _pick_profile(sketch, _expected_area_mm2(res, opts))
    if prof is None:
        return ['Não foi possível encontrar o perfil fechado para extrudar.']

    feats = component.features.extrudeFeatures
    ext_in = feats.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext_in.setDistanceExtent(False, adsk.core.ValueInput.createByReal(height_cm))
    body_feat = feats.add(ext_in)
    body = body_feat.bodies.item(0)
    try:
        body.name = 'Polia {0} z={1}'.format(opts.get('model', 'XL'), res.teeth)
    except Exception:
        pass

    if opts.get('flange'):
        t_cm = FLANGE_THICKNESS_MM * MM
        r_cm = (res.outer_radius + FLANGE_EXTRA_DIA_MM / 2.0) * MM
        # Esboço dos flanges no mesmo plano do esboço principal.
        ref = sketch.referencePlane
        fs = component.sketches.add(ref)
        fs.name = sketch.name + ' - Flange'
        center_world = sketch.sketchToModelSpace(adsk.core.Point3D.create(cx * MM, cy * MM, 0))
        c = fs.modelToSketchSpace(center_world)
        c = adsk.core.Point3D.create(c.x, c.y, 0)
        fs.sketchCurves.sketchCircles.addByCenterRadius(c, r_cm)
        kind = opts.get('bore_kind')
        if kind and kind != 'Sem furo':
            BORE.draw_bore(fs, c.x / MM, c.y / MM, kind, opts.get('bore_dia_mm', 0.0), opts.get('bore_fit_mm', 0.0))
        fl_target = math.pi * (r_cm / MM) ** 2 - BORE.bore_area_mm2(kind, opts.get('bore_dia_mm', 0.0), opts.get('bore_fit_mm', 0.0))
        fprof = _pick_profile(fs, fl_target)
        if fprof is None:
            msgs.append('Não foi possível criar os flanges.')
        else:
            # Flange inferior (do plano do esboço para trás)
            f1 = feats.createInput(fprof, adsk.fusion.FeatureOperations.JoinFeatureOperation)
            f1.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-t_cm))
            f1.participantBodies = [body]
            feats.add(f1)
            # Flange superior (acima da parte dentada)
            f2 = feats.createInput(fprof, adsk.fusion.FeatureOperations.JoinFeatureOperation)
            f2.startExtent = adsk.fusion.OffsetStartDefinition.create(
                adsk.core.ValueInput.createByReal(height_cm))
            f2.setDistanceExtent(False, adsk.core.ValueInput.createByReal(t_cm))
            f2.participantBodies = [body]
            feats.add(f2)
            try:
                _chamfer_inner_rims(component, body, fs, center_world, r_cm, height_cm)
            except Exception as err:
                msgs.append('Os flanges foram criados, mas o chanfro interno falhou: {0}'.format(err))
        fs.isLightBulbOn = False
    try:
        sketch.isLightBulbOn = False
    except Exception:
        pass
    return msgs


def _chamfer_inner_rims(component, body, fsketch, center_world, r_cm, height_cm):
    """Chanfro (FLANGE_CHAMFER_MM) na aresta externa da face interna de cada flange
    (as faces voltadas para a parte dentada, em 0 e em 'espessura')."""
    nx = fsketch.xDirection.crossProduct(fsketch.yDirection)
    nx.normalize()
    edges = adsk.core.ObjectCollection.create()
    for i in range(body.edges.count):
        e = body.edges.item(i)
        g = e.geometry
        if not isinstance(g, adsk.core.Circle3D) and not hasattr(g, 'radius'):
            continue
        try:
            if abs(g.radius - r_cm) > 1e-4:
                continue
            d = adsk.core.Vector3D.create(g.center.x - center_world.x,
                                          g.center.y - center_world.y,
                                          g.center.z - center_world.z)
            s_off = d.x * nx.x + d.y * nx.y + d.z * nx.z
        except Exception:
            continue
        if abs(s_off) < 1e-4 or abs(s_off - height_cm) < 1e-4:
            edges.add(e)
    if edges.count == 0:
        raise RuntimeError('arestas dos flanges não encontradas')
    ch = component.features.chamferFeatures
    ci = ch.createInput2()
    ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(
        edges, adsk.core.ValueInput.createByReal(FLANGE_CHAMFER_MM * MM), True)
    ch.add(ci)
