# -*- coding: utf-8 -*-
"""Furos do cubo: redondo livre ou hexagonal (5 / 7 mm entre faces) com
círculos de alívio de 0,8 mm nos 6 vértices. Valores em mm."""

import math

import adsk.core

MM = 0.1
HUB = 'Hub goBILDA'
REX = 'REX 8 mm'        # eixo goBILDA: redondo de 8 mm cortado por um sextavado de 7 mm
HUB_CENTER_DIA_MM = 14.0     # furo central
HUB_HOLE_DIA_MM = 4.15       # 4 furos dos parafusos
HUB_HOLE_OFFSET_MM = 8.0     # quadrado de 16 x 16 mm (11,314 mm do centro)
HUB_RADIUS_MM = math.hypot(HUB_HOLE_OFFSET_MM, HUB_HOLE_OFFSET_MM) + HUB_HOLE_DIA_MM / 2.0
BORE_ITEMS = ['Sin agujero', 'Redondo', 'Hexagonal 5 mm', 'Hexagonal 7 mm', 'Hexagonal 3/8"', 'Hexagonal 1/2"', REX, HUB]
BORE_HEX_AF_MM = {'Hexagonal 5 mm': 5.0, 'Hexagonal 7 mm': 7.0, 'Hexagonal 3/8"': 9.525, 'Hexagonal 1/2"': 12.7}
BORE_RELIEF_DIA_MM = 0.8


def bore_radius_mm(kind, dia_mm, folga_mm=0.0):
    """Maior raio (mm) ocupado pelo furo a partir do centro."""
    if kind == 'Redondo':
        return (dia_mm + folga_mm) / 2.0
    if kind in BORE_HEX_AF_MM:
        return (BORE_HEX_AF_MM[kind] + folga_mm) / math.sqrt(3.0) + BORE_RELIEF_DIA_MM / 2.0
    if kind == REX:
        return 4.0 + folga_mm / 2.0
    if kind == HUB:
        return HUB_RADIUS_MM + folga_mm / 2.0
    return 0.0


def bore_area_mm2(kind, dia_mm, folga_mm=0.0):
    if kind == 'Redondo':
        return math.pi * ((dia_mm + folga_mm) / 2.0) ** 2
    if kind in BORE_HEX_AF_MM:
        af = BORE_HEX_AF_MM[kind] + folga_mm
        r = BORE_RELIEF_DIA_MM / 2.0
        return (math.sqrt(3.0) / 2.0) * af * af + 6.0 * (240.0 / 360.0) * math.pi * r * r
    if kind == REX:
        R, flat = 4.0 + folga_mm / 2.0, 3.5 + folga_mm / 2.0
        if flat <= R * math.cos(math.pi / 6):      # virou hexágono
            return 2.0 * math.sqrt(3.0) * flat * flat
        half = math.acos(flat / R)     # círculo de 8 mm menos as 6 calotas
        return math.pi * R * R - 6.0 * R * R * (half - math.sin(2.0 * half) / 2.0)
    if kind == HUB:
        return math.pi * (((HUB_CENTER_DIA_MM + max(folga_mm, 0.0)) / 2.0) ** 2
                          + 4.0 * ((HUB_HOLE_DIA_MM + folga_mm) / 2.0) ** 2)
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


def draw_bore(sketch, cx_mm, cy_mm, kind, dia_mm, folga_mm=0.0):
    """Desenha o furo. Hexagonal: ponta para cima (medida entre faces), círculos R0,4 nos vértices
    com círculos de alívio nos vértices."""
    P3 = adsk.core.Point3D.create
    def pt(x, y):
        return P3((cx_mm + x) * MM, (cy_mm + y) * MM, 0)

    if kind == 'Redondo':
        sketch.sketchCurves.sketchCircles.addByCenterRadius(pt(0, 0), (dia_mm + folga_mm) / 2.0 * MM)
        return
    if kind == HUB:
        circles = sketch.sketchCurves.sketchCircles
        circles.addByCenterRadius(pt(0, 0), (HUB_CENTER_DIA_MM + max(folga_mm, 0.0)) / 2.0 * MM)
        o = HUB_HOLE_OFFSET_MM
        for x, y in ((o, o), (-o, o), (-o, -o), (o, -o)):
            circles.addByCenterRadius(pt(x, y), (HUB_HOLE_DIA_MM + folga_mm) / 2.0 * MM)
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
