# -*- coding: utf-8 -*-
"""Furos do cubo: redondo livre ou hexagonal (5 / 7 mm entre faces) com
círculos de alívio de 0,8 mm nos 6 vértices. Valores em mm."""

import math

import adsk.core

MM = 0.1
BORE_ITEMS = ['Sin agujero', 'Redondo', 'Hexagonal 5 mm', 'Hexagonal 7 mm']
BORE_HEX_AF_MM = {'Hexagonal 5 mm': 5.0, 'Hexagonal 7 mm': 7.0}
BORE_RELIEF_DIA_MM = 0.8


def bore_radius_mm(kind, dia_mm):
    """Maior raio (mm) ocupado pelo furo a partir do centro."""
    if kind == 'Redondo':
        return dia_mm / 2.0
    if kind in BORE_HEX_AF_MM:
        return BORE_HEX_AF_MM[kind] / math.sqrt(3.0) + BORE_RELIEF_DIA_MM / 2.0
    return 0.0


def bore_area_mm2(kind, dia_mm):
    if kind == 'Redondo':
        return math.pi * (dia_mm / 2.0) ** 2
    if kind in BORE_HEX_AF_MM:
        af = BORE_HEX_AF_MM[kind]
        r = BORE_RELIEF_DIA_MM / 2.0
        return (math.sqrt(3.0) / 2.0) * af * af + 6.0 * (240.0 / 360.0) * math.pi * r * r
    return 0.0


def draw_bore(sketch, cx_mm, cy_mm, kind, dia_mm):
    """Desenha o furo. Hexagonal: ponta para cima (medida entre faces), círculos R0,4 nos vértices
    com círculos de alívio nos vértices."""
    P3 = adsk.core.Point3D.create
    def pt(x, y):
        return P3((cx_mm + x) * MM, (cy_mm + y) * MM, 0)

    if kind == 'Redondo':
        sketch.sketchCurves.sketchCircles.addByCenterRadius(pt(0, 0), dia_mm / 2.0 * MM)
        return
    if kind not in BORE_HEX_AF_MM:
        return
    af = BORE_HEX_AF_MM[kind]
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
