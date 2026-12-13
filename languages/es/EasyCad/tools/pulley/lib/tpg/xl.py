# -*- coding: utf-8 -*-
"""Canal trapezoidal da correia XL (passo 5,08 mm = 0,200").

Modelo NOMINAL de referência (não é um canal certificado de fabricante):
  - passo 5,080 mm, linha primitiva (PLD) 0,254 mm  -> Ø externo = Ø primitivo - 0,508
  - flancos retos, ângulo total do canal 50° (25° por lado)
  - abertura do canal no Ø externo = 2,67 mm (dente da correia 2,57 mm + folga)
  - profundidade do canal = 1,40 mm (dente da correia 1,27 mm + folga)
  - raio de concordância do fundo = 0,40 mm; arredondamento do topo do dente = 0,25 mm
Retorna um GT.GTResult com profile_chain (linhas e arcos tangentes) para o
mesmo caminho de desenho já usado pela família GT.
"""

import math

from . import geometry as G
from . import gt as GT

SPEC = {
    'pitch': 5.080,
    'pld': 0.254,
    'half_angle_deg': 25.0,
    'opening': 2.67,
    'depth': 1.40,
    'r_bottom': 0.40,
    'r_tip': 0.25,
}
SOURCE = 'Perfil trapezoidal XL (0,200") — dimensiones nominales de referencia'
NOTE = ('Canal trapezoidal nominal para correa XL. Dimensiones de referencia: '
        'compruebe con el plano de su fabricante antes de fabricar.')


def _arc(center, r, start, end, name):
    """Arco menor que 180° de start até end (sentido deduzido)."""
    sa = math.atan2(start[1] - center[1], start[0] - center[0])
    ea = math.atan2(end[1] - center[1], end[0] - center[0])
    cross = (start[0] - center[0]) * (end[1] - center[1]) - (start[1] - center[1]) * (end[0] - center[0])
    ccw = cross > 0
    bx = (start[0] - center[0]) + (end[0] - center[0])
    by = (start[1] - center[1]) + (end[1] - center[1])
    bl = math.hypot(bx, by)
    mid = (center[0] + r * bx / bl, center[1] + r * by / bl)
    return G.Arc(center, r, start, end, mid, sa, ea, ccw, name)


def solve_groove(teeth, spec=None):
    spec = dict(SPEC if spec is None else spec)
    result = GT.GTResult(ok=False, model='XL', source=SOURCE, standard_note=NOTE,
                         approximation_tolerance=0.0, generation_method='trapezoidal_nominal',
                         profile_chain=[])
    try:
        count = int(teeth)
        if float(teeth) != count or not 6 <= count <= 200:
            raise ValueError('El número de dientes para XL debe ser un entero entre 6 y 200.')
        pitch, pld = spec['pitch'], spec['pld']
        phi = math.radians(spec['half_angle_deg'])
        sp, cp = math.sin(phi), math.cos(phi)
        rb, rt = spec['r_bottom'], spec['r_tip']
        pr = pitch * count / (2.0 * math.pi)
        Ro = pr - pld
        yb = Ro - spec['depth']
        if yb <= 1.0:
            raise ValueError('Pocos dientes: el fondo del canal queda casi en el centro.')
        w2 = spec['opening'] / 2.0
        y_o = math.sqrt(Ro * Ro - w2 * w2)
        h = y_o - yb
        xq = w2 - h * math.tan(phi)             # canto teórico do fundo
        # Concordância do fundo (lado direito)
        cxr = xq - rb * (1.0 - sp) / cp
        if cxr <= 0.0:
            raise ValueError('El fondo del canal es demasiado estrecho para el radio de acuerdo.')
        c_r = (cxr, yb + rb)
        b_r = (cxr, yb)
        t_r = (cxr + rb * cp, yb + rb - rb * sp)   # tangência com o flanco
        # Arredondamento do topo (lado direito): centro a Ro-rt da origem, rt do flanco
        u = (sp, cp)
        nm = (cp, -sp)
        a = (xq + rt * nm[0], yb + rt * nm[1])
        bq = a[0] * u[0] + a[1] * u[1]
        cq = a[0] ** 2 + a[1] ** 2 - (Ro - rt) ** 2
        disc = bq * bq - cq
        if disc < 0:
            raise ValueError('No se pudo calcular el redondeo de la punta del diente.')
        t = -bq + math.sqrt(disc)
        f_r = (a[0] + t * u[0], a[1] + t * u[1])
        tf_r = (xq + t * u[0], yb + t * u[1])
        fl = math.hypot(*f_r)
        to_r = (f_r[0] * Ro / fl, f_r[1] * Ro / fl)
        if tf_r[1] <= t_r[1]:
            raise ValueError('Radios de acuerdo demasiado grandes para la profundidad del canal.')

        pitch_angle = 2.0 * math.pi / count
        ang_to = math.atan2(to_r[1], to_r[0])           # ângulo polar do ponto direito
        half = math.pi / 2.0 - ang_to                   # meio-ângulo do canal (até o topo)
        land = pitch_angle - 2.0 * half
        if land <= 1e-6:
            raise ValueError('Pocos dientes: los canales vecinos se superponen.')

        def mx(p):
            return (-p[0], p[1])

        # Cadeia local do canal (eixo +y), da direita para a esquerda (anti-horário)
        local = [
            ('arc', f_r, rt, to_r, tf_r, 'Redondeo de la punta (D)'),
            ('line', tf_r, t_r, 'Flanco derecho'),
            ('arc', c_r, rb, t_r, b_r, 'Fondo (D)'),
            ('line', b_r, mx(b_r), 'Fondo del canal'),
            ('arc', mx(c_r), rb, mx(b_r), mx(t_r), 'Fondo (I)'),
            ('line', mx(t_r), mx(tf_r), 'Flanco izquierdo'),
            ('arc', mx(f_r), rt, mx(tf_r), mx(to_r), 'Redondeo de la punta (I)'),
        ]
        chain = []
        for i in range(count):
            rot = i * pitch_angle
            for item in local:
                if item[0] == 'line':
                    chain.append(G.Line(G._rot(item[1], rot), G._rot(item[2], rot), item[3]))
                else:
                    _, c, r, s_, e_, nm_ = item
                    chain.append(_arc(G._rot(c, rot), r, G._rot(s_, rot), G._rot(e_, rot), nm_))
            s_pt = G._rot(mx(to_r), rot)
            e_pt = G._rot(to_r, (i + 1) * pitch_angle)
            sa = math.atan2(s_pt[1], s_pt[0])
            mid_a = sa + land / 2.0
            chain.append(G.Arc((0.0, 0.0), Ro, s_pt, e_pt,
                               (Ro * math.cos(mid_a), Ro * math.sin(mid_a)),
                               sa, sa + land, True, 'Tooth Tip Outside Arc'))
        # Pontos coincidentes (sem folga)
        for k in range(len(chain)):
            chain[(k + 1) % len(chain)].start = chain[k].end

        result.ok = True
        result.message = NOTE
        result.pitch, result.teeth = pitch, count
        result.clearance, result.od_drop, result.r_tip = 0.0, 2.0 * pld, rt
        result.pitch_radius, result.outer_radius = pr, Ro
        result.pitch_angle, result.groove_lowest = pitch_angle, yb
        result.groove_depth, result.hb, result.h_pd = spec['depth'], spec['depth'], pld
        result.belt_half_width = 0.0
        result.belt_tip_lowest = yb
        result.groove_half_width, result.tip_width = w2, Ro * land
        result.exit_right, result.exit_left = (w2, y_o), (-w2, y_o)
        result.tip_out_right, result.tip_out_left = result.exit_right, result.exit_left
        result.theoretical_sharp_right, result.theoretical_sharp_left = result.exit_right, result.exit_left
        result.theoretical_slot_width = 2.0 * w2
        result.profile_chain = chain
        result.sampling_mode = 'tolerance'
        result.samples_per_tooth = 7
        result.has_flank, result.tip_fillet = True, rt
        result.nominal_belt_spec = dict(spec)
        result.belt = {'model': 'XL', 'source': SOURCE, 'spec': dict(spec)}
        result.belt_points = []
    except (ValueError, TypeError, OverflowError, ZeroDivisionError) as error:
        result.message = str(error)
        result.profile_chain = []
    return result
