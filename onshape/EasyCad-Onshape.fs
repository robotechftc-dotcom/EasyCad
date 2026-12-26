FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// EasyCad para Onshape 1.0 - Robotech FTC 26914 - licença MIT
// https://github.com/WinTechLib/EasyCad
// Cole este arquivo inteiro numa aba Feature Studio vazia. Guia: onshape/README.md

// ===== COMUM =====

// Engrenagem cilíndrica evolvente com furos REV / goBILDA e folga para impressão 3D.

export enum EasyModulo
{
    annotation { "Name" : "MOD 0,75 (REV plastico)" }
    M075,
    annotation { "Name" : "MOD 0,8 (goBILDA e REV metal)" }
    M080,
    annotation { "Name" : "MOD 1" }
    M100,
    annotation { "Name" : "20DP (REV FRC)" }
    DP20,
    annotation { "Name" : "Personalizado" }
    OUTRO
}

export enum EasyFuro
{
    annotation { "Name" : "Sem furo" }
    NENHUM,
    annotation { "Name" : "Redondo" }
    REDONDO,
    annotation { "Name" : "Hexagonal 5 mm" }
    HEX5,
    annotation { "Name" : "Hexagonal 7 mm" }
    HEX7,
    annotation { "Name" : "Hexagonal 3/8\"" }
    HEX38,
    annotation { "Name" : "Hexagonal 1/2\"" }
    HEX12,
    annotation { "Name" : "REX 8 mm (goBILDA)" }
    REX8,
    annotation { "Name" : "Hub goBILDA" }
    HUB
}

export const FACES_HEX = {
        (EasyFuro.HEX5) : 5 * millimeter,
        (EasyFuro.HEX7) : 7 * millimeter,
        (EasyFuro.HEX38) : 9.525 * millimeter,
        (EasyFuro.HEX12) : 12.7 * millimeter
    };
export const RAIO_ALIVIO = 0.4 * millimeter; // alívio nos cantos do hexágono

export const LIM_DENTES = { (unitless) : [6, 40, 400] } as IntegerBoundSpec;
export const LIM_MODULO = { (unitless) : [0.2, 2, 20] } as RealBoundSpec;
export const LIM_ESPESSURA = { (millimeter) : [0.2, 10, 500] } as LengthBoundSpec;
export const LIM_DIAMETRO = { (millimeter) : [0.5, 5, 500] } as LengthBoundSpec;
export const LIM_FOLGA = { (millimeter) : [-2, 0, 2] } as LengthBoundSpec;
export const LIM_JOGO = { (millimeter) : [0, 0.1, 2] } as LengthBoundSpec;
export const LIM_RAIO = { (millimeter) : [0, 0.2, 10] } as LengthBoundSpec;
export const LIM_RAIO_TOPO = { (millimeter) : [0, 0, 10] } as LengthBoundSpec;
export const LIM_ADDENDUM = { (unitless) : [0.3, 1, 1.5] } as RealBoundSpec;
export const LIM_FOLGA_PE = { (unitless) : [0, 0.25, 0.6] } as RealBoundSpec;
export const LIM_HELICE = { (degree) : [5, 20, 45] } as AngleBoundSpec;
export const LIM_ANGULO = { (degree) : [10, 20, 35] } as AngleBoundSpec;
export const LIM_DESLOC = { (unitless) : [-1, 0, 1] } as RealBoundSpec;

export function polar(r is ValueWithUnits, a is ValueWithUnits) returns Vector
{
    return vector(r * cos(a), r * sin(a));
}

export function mm(v is ValueWithUnits) returns string
{
    return replace(toString(roundToPrecision(v / millimeter, 2)), "\\.", ",");
}

/** Maior raio ocupado pelo furo, a partir do centro. */
export function raioDoFuro(furo is EasyFuro, diametro is ValueWithUnits, folga is ValueWithUnits) returns ValueWithUnits
{
    if (furo == EasyFuro.NENHUM)
        return 0 * millimeter;
    if (furo == EasyFuro.REDONDO)
        return (diametro + folga) / 2;
    if (furo == EasyFuro.REX8)
        return (8 * millimeter + folga) / 2;
    if (furo == EasyFuro.HUB)
        return max(8 * sqrt(2) * millimeter + (4.15 * millimeter + folga) / 2, 7 * millimeter + max(folga, 0 * millimeter) / 2);
    return (FACES_HEX[furo] + folga) / sqrt(3) + RAIO_ALIVIO;
}

/** Desenha o furo no centro do esboço. A folga vale para o diâmetro inteiro (ou de face a face). */
export function desenhaFuro(sk is Sketch, furo is EasyFuro, diametro is ValueWithUnits, folga is ValueWithUnits)
{
    const centro = vector(0, 0) * millimeter;
    if (furo == EasyFuro.NENHUM)
        return;
    if (furo == EasyFuro.REDONDO)
    {
        skCircle(sk, "furo", { "center" : centro, "radius" : (diametro + folga) / 2 });
        return;
    }
    if (furo == EasyFuro.HUB)
    {
        // o centro de 14 mm só cresce: folga negativa serve para rosca nos 4 parafusos
        skCircle(sk, "furo", { "center" : centro, "radius" : 7 * millimeter + max(folga, 0 * millimeter) / 2 });
        for (var k = 0; k < 4; k += 1)
            skCircle(sk, "parafuso" ~ k, {
                        "center" : polar(8 * sqrt(2) * millimeter, (45 + 90 * k) * degree),
                        "radius" : (4.15 * millimeter + folga) / 2 });
        return;
    }
    if (furo == EasyFuro.REX8)
    {
        const R = 4 * millimeter + folga / 2;
        const face = 3.5 * millimeter + folga / 2;
        const vertice = face / cos(30 * degree);
        if (vertice <= R) // folga bem negativa: os cantos redondos somem
        {
            for (var k = 0; k < 6; k += 1)
                skLineSegment(sk, "face" ~ k, {
                            "start" : polar(vertice, (60 * k + 30) * degree),
                            "end" : polar(vertice, (60 * k + 90) * degree) });
            return;
        }
        const meia = acos(face / R);
        for (var k = 0; k < 6; k += 1)
        {
            const a = 60 * k * degree;
            skLineSegment(sk, "face" ~ k, { "start" : polar(R, a - meia), "end" : polar(R, a + meia) });
            skArc(sk, "canto" ~ k, {
                        "start" : polar(R, a + meia),
                        "mid" : polar(R, a + 30 * degree),
                        "end" : polar(R, a + 60 * degree - meia) });
        }
        return;
    }
    // hexágono de ponta para cima, com alívio redondo nos 6 cantos
    const Rh = (FACES_HEX[furo] + folga) / sqrt(3);
    for (var k = 0; k < 6; k += 1)
    {
        const v = polar(Rh, (90 + 60 * k) * degree);
        const antes = polar(Rh, (30 + 60 * k) * degree);
        const depois = polar(Rh, (150 + 60 * k) * degree);
        skArc(sk, "canto" ~ k, {
                    "start" : v + RAIO_ALIVIO * normalize(antes - v),
                    "mid" : v + RAIO_ALIVIO * normalize(v),
                    "end" : v + RAIO_ALIVIO * normalize(depois - v) });
        skLineSegment(sk, "face" ~ k, {
                    "start" : v + RAIO_ALIVIO * normalize(depois - v),
                    "end" : depois + RAIO_ALIVIO * normalize(v - depois) });
    }
}

/** Confere se o furo cabe antes do fundo dos dentes (raio "fundo"), com 0,5 mm de parede. */
export function verificaFuro(definition is map, fundo is ValueWithUnits)
{
    if (definition.furo == EasyFuro.NENHUM)
        return;
    if (definition.furo == EasyFuro.REDONDO && definition.diametro + definition.folga < 0.2 * millimeter)
        throw regenError("O furo ficou pequeno demais. Aumente o diâmetro ou a folga.", ["diametro", "folga"]);
    const maior = raioDoFuro(definition.furo, definition.diametro, definition.folga);
    if (maior > fundo - 0.5 * millimeter)
        throw regenError("O furo não cabe: ele ocupa " ~ mm(2 * maior) ~ " mm e o fundo dos dentes tem " ~ mm(2 * fundo) ~ " mm. Aumente os dentes ou troque o furo.", ["furo", "dentes"]);
}

/**
 * Geometria do dente evolvente. z pode ser fracionário (engrenagem virtual da cônica).
 * meia(r) é a meia largura angular do dente no raio r (evolvente acima da base, reta radial abaixo).
 */
export function calculaDente(m is ValueWithUnits, z is number, d is map) returns map
{
    const alfa = d.pressao;
    const x = d.deslocamento;
    const rp = m * z / 2;
    const rb = rp * cos(alfa);
    const rt = rp + m * (d.addendum + x);
    const rr = rp - m * (d.addendum + d.folgaPe - x);
    const inv = function(a) { return (tan(a) - a / radian) * radian; };
    const meiaNoPrimitivo = (PI / (2 * z) + 2 * x * tan(alfa) / z - d.jogo / (2 * rp)) * radian;
    const meia = function(r)
        {
            const a = r > rb ? acos(rb / r) : 0 * radian;
            return meiaNoPrimitivo + inv(alfa) - inv(a);
        };
    if (rr <= 0 * millimeter)
        throw regenError("Dentes de menos para este deslocamento de perfil.", ["dentes"]);
    if (meia(rt) <= 0 * radian)
        throw regenError("O dente ficou pontudo. Aumente os dentes ou diminua a folga entre dentes ou o deslocamento.", ["dentes"]);
    if (meia(max(rb, rr)) >= PI / z * radian)
        throw regenError("Os dentes se encostam no pé. Diminua o deslocamento de perfil.", ["deslocamento"]);

    // arredondamento no pé: arco tangente ao dente e ao círculo do pé; diminui se não couber no vão
    var rf = d.raioPe;
    var ri = rr; // raio onde o dente começa, acima do arredondamento
    var ac = meia(rr); // ângulo do centro do arredondamento
    while (rf > 0.005 * millimeter)
    {
        const K = rr * rr + 2 * rr * rf;
        ri = K > rb * rb ? sqrt(rb * rb + (sqrt(rf * rf + K - rb * rb) - rf) ^ 2) : sqrt(K);
        const af = ri > rb ? acos(rb / ri) : 0 * radian;
        ac = meia(ri) + atan2(rf * cos(af), ri + rf * sin(af));
        if (ac <= PI / z * radian && ri < rp)
            break;
        rf = rf * 0.9;
    }
    if (rf <= 0.005 * millimeter)
    {
        rf = 0 * millimeter;
        ri = rr;
        ac = meia(rr);
    }
    // arredondamento no topo do dente
    var rft = d.raioTopo;
    var rs = rt;
    var at = meia(rt);
    while (rft > 0.005 * millimeter)
    {
        const q = rft * rft + rt * rt - 2 * rt * rft - rb * rb;
        if (q > 0 * millimeter ^ 2)
        {
            rs = sqrt(rb * rb + (rft + sqrt(q)) ^ 2);
            const a = acos(rb / rs);
            at = meia(rs) - atan2(rft * cos(a), rs - rft * sin(a));
            if (at > 0 * radian && rs > max(ri, rb) && rs < rt)
                break;
        }
        rft = rft * 0.9;
    }
    if (rft <= 0.005 * millimeter)
    {
        rft = 0 * millimeter;
        rs = rt;
        at = meia(rt);
    }
    return { "rp" : rp, "rb" : rb, "rt" : rt, "rr" : rr, "meia" : meia, "rf" : rf, "ri" : ri, "ac" : ac, "rft" : rft, "rs" : rs, "at" : at };
}

/** Pontos do flanco (raio, meia largura angular), do pé até o raio final. */
export function flanco(g is map, final is ValueWithUnits) returns array
{
    const meia = g.meia;
    const ini = max(g.ri, g.rb);
    const N = 8;
    var out = [];
    for (var k = 0; k <= N; k += 1)
    {
        const r = ini + (final - ini) * (k / N) ^ 2;
        out = append(out, [r, meia(r)]);
    }
    return out;
}

/** Arco tangente de p até q em volta do centro c (menos de 180 graus). */
export function arcoTangente(sk is Sketch, nome is string, c is Vector, p is Vector, q is Vector, r is ValueWithUnits)
{
    skArc(sk, nome, { "start" : p, "mid" : c + r * normalize(normalize(p - c) + normalize(q - c)), "end" : q });
}

/** Contorno completo da engrenagem no esboço. */
export function desenhaDentes(sk is Sketch, g is map, z is number)
{
    const meia = g.meia;
    const passo = 2 * PI / z * radian;
    const pts = flanco(g, g.rs);
    const temReta = g.rb - g.ri > 0.001 * millimeter;
    for (var i = 0; i < z; i += 1)
    {
        const eixo = 90 * degree + i * passo;
        for (var lado in [1, -1])
        {
            const n = i ~ (lado == 1 ? "a" : "b");
            const pontos = mapArray(pts, function(p) { return polar(p[0], eixo + lado * p[1]); });
            skFitSpline(sk, "evolvente" ~ n, { "points" : pontos });
            const comeco = polar(g.ri, eixo + lado * meia(g.ri));
            if (temReta)
                skLineSegment(sk, "reta" ~ n, { "start" : comeco, "end" : pontos[0] });
            if (g.rf > 0 * millimeter)
                arcoTangente(sk, "pe" ~ n, polar(g.rr + g.rf, eixo + lado * g.ac), comeco, polar(g.rr, eixo + lado * g.ac), g.rf);
            if (g.rft > 0 * millimeter)
                arcoTangente(sk, "canto" ~ n ~ "t", polar(g.rt - g.rft, eixo + lado * g.at), pontos[size(pontos) - 1], polar(g.rt, eixo + lado * g.at), g.rft);
        }
        skArc(sk, "topo" ~ i, { "start" : polar(g.rt, eixo + g.at), "mid" : polar(g.rt, eixo), "end" : polar(g.rt, eixo - g.at) });
        if (passo / 2 - g.ac > 1e-6 * radian)
            skArc(sk, "fundo" ~ i, { "start" : polar(g.rr, eixo + g.ac), "mid" : polar(g.rr, eixo + passo / 2), "end" : polar(g.rr, eixo + passo - g.ac) });
    }
}

export function moduloEscolhido(d is map) returns ValueWithUnits
{
    const modulos = { (EasyModulo.M075) : 0.75, (EasyModulo.M080) : 0.8, (EasyModulo.M100) : 1, (EasyModulo.DP20) : 1.27, (EasyModulo.OUTRO) : d.modulo };
    return modulos[d.padrao] * millimeter;
}

/** Corta o furo num corpo pronto, de "inicio" até "fim" ao longo da normal do plano. */
export function cortaFuro(context is Context, id is Id, p is Plane, inicio is ValueWithUnits, fim is ValueWithUnits, corpo is Query, d is map)
{
    if (d.furo == EasyFuro.NENHUM)
        return;
    const sk = newSketchOnPlane(context, id + "esboco", { "sketchPlane" : plane(p.origin + inicio * p.normal, p.normal, p.x) });
    desenhaFuro(sk, d.furo, d.diametro, d.folga);
    skSolve(sk);
    opExtrude(context, id + "corte", { "entities" : qSketchRegion(id + "esboco"), "direction" : p.normal, "endBound" : BoundingType.BLIND, "endDepth" : fim - inicio });
    opBoolean(context, id + "fura", { "tools" : qCreatedBy(id + "corte", EntityType.BODY), "targets" : corpo, "operationType" : BooleanOperationType.SUBTRACTION });
    opDeleteBodies(context, id + "limpa", { "entities" : qCreatedBy(id + "esboco", EntityType.BODY) });
}

export predicate camposDoModulo(definition is map)
{
    annotation { "Name" : "Modulo", "Default" : EasyModulo.M080 }
    definition.padrao is EasyModulo;
    if (definition.padrao == EasyModulo.OUTRO)
    {
        annotation { "Name" : "Modulo (mm)" }
        isReal(definition.modulo, LIM_MODULO);
    }
}

export predicate camposDoFuro(definition is map)
{
    annotation { "Name" : "Furo central", "Default" : EasyFuro.REX8 }
    definition.furo is EasyFuro;
    if (definition.furo == EasyFuro.REDONDO)
    {
        annotation { "Name" : "Diametro do furo" }
        isLength(definition.diametro, LIM_DIAMETRO);
    }
    if (definition.furo != EasyFuro.NENHUM)
    {
        annotation { "Name" : "Folga do furo (+ solta, - aperta)" }
        isLength(definition.folga, LIM_FOLGA);
    }
}

export predicate campoCentro(definition is map)
{
    annotation { "Name" : "Centro (opcional)", "MaxNumberOfPicks" : 1,
                "Description" : "Ponto de esboco ou mate connector. Vazio = origem, no plano Top.",
                "Filter" : (EntityType.VERTEX && SketchObject.YES) || BodyType.MATE_CONNECTOR }
    definition.centro is Query;
}

export predicate camposAvancados(definition is map)
{
    annotation { "Name" : "Angulo de pressao" }
    isAngle(definition.pressao, LIM_ANGULO);
    annotation { "Name" : "Folga entre dentes" }
    isLength(definition.jogo, LIM_JOGO);
    annotation { "Name" : "Raio no pe do dente" }
    isLength(definition.raioPe, LIM_RAIO);
    annotation { "Name" : "Raio no topo do dente" }
    isLength(definition.raioTopo, LIM_RAIO_TOPO);
    annotation { "Name" : "Altura do topo (addendum)" }
    isReal(definition.addendum, LIM_ADDENDUM);
    annotation { "Name" : "Folga no pe (c)" }
    isReal(definition.folgaPe, LIM_FOLGA_PE);
}

export const PADRAO_DENTE = { "padrao" : EasyModulo.M080, "modulo" : 2, "pressao" : 20 * degree, "jogo" : 0.1 * millimeter, "raioPe" : 0.2 * millimeter,
        "raioTopo" : 0 * millimeter, "addendum" : 1, "folgaPe" : 0.25, "deslocamento" : 0 };
export const PADRAO_FURO = { "furo" : EasyFuro.REX8, "diametro" : 5 * millimeter, "folga" : 0 * millimeter, "centro" : qNothing(), "inverter" : false };

/** Varre um perfil em hélice sem deformar: ele só sobe e gira em volta do eixo. */
export function varreEmHelice(context is Context, id is Id, d is map)
{
    const e = d.eixo;
    fCylinder(context, id + "guia", { "bottomCenter" : e.origin - d.altura * e.direction, "topCenter" : e.origin + 2 * d.altura * e.direction, "radius" : d.raio });
    opHelix(context, id + "helice", { "direction" : e.direction, "axisStart" : e.origin, "startPoint" : d.inicio,
                "interval" : [0, d.altura / d.passo], "clockwise" : d.direita, "helicalPitch" : d.passo, "spiralPitch" : 0 * millimeter });
    opSweep(context, id + "varre", { "profiles" : d.perfil, "path" : qCreatedBy(id + "helice", EntityType.EDGE),
                "lockFaces" : qGeometry(qCreatedBy(id + "guia", EntityType.FACE), GeometryType.CYLINDER) });
    opDeleteBodies(context, id + "limpa", { "entities" : qUnion([qCreatedBy(id + "guia", EntityType.BODY), qCreatedBy(id + "helice", EntityType.BODY)]) });
}

// ---------------------------------------------------------------------------
// Polia sincronizadora e gerador de correias
// ---------------------------------------------------------------------------

export enum EasyPerfil
{
    annotation { "Name" : "GT2 2 mm" }
    GT2,
    annotation { "Name" : "GT2 3 mm" }
    GT3,
    annotation { "Name" : "HTD 3M" }
    HTD3,
    annotation { "Name" : "HTD 5M" }
    HTD5,
    annotation { "Name" : "XL (5,08 mm)" }
    XL
}

// medidas em mm. min = menos dentes possíveis na polia; pld = linha primitiva até o topo do dente da polia
// canal: profundidade, raio do fundo, raio do topo, abertura. correia: altura, largura e ponta do dente, espessura total
export const PERFIS = {
        (EasyPerfil.GT2) : { "nome" : "GT2 2 mm", "passo" : 2, "pld" : 0.254, "min" : 12, "alt" : 0.75, "larg" : 1.6, "total" : 1.38,
            "arcos" : [[0.8, 0.15, 0.15, -90, -166.6632], [-0.318985, -0.11528, 1, 13.3368, 44.207], [0, 0.195, 0.555, 44.207, 90]] },
        (EasyPerfil.GT3) : { "nome" : "GT2 3 mm", "passo" : 3, "pld" : 0.381, "min" : 14, "alt" : 1.14, "larg" : 2.39, "total" : 2.4,
            "arcos" : [[1.195, 0.25, 0.25, -90, -168.296], [-0.5382, -0.109049, 1.52, 11.704, 36.5551], [0, 0.29, 0.85, 36.5551, 90]] },
        (EasyPerfil.HTD3) : { "nome" : "HTD 3M", "passo" : 3, "pld" : 0.381, "min" : 9, "alt" : 1.17, "larg" : 1.9, "total" : 2.4,
            "canal" : [1.28, 0.91, 0.3, 1.9] },
        (EasyPerfil.HTD5) : { "nome" : "HTD 5M", "passo" : 5, "pld" : 0.572, "min" : 10, "alt" : 2.06, "larg" : 3.25, "total" : 3.8,
            "canal" : [2.16, 1.56, 0.5, 3.25] },
        (EasyPerfil.XL) : { "nome" : "XL", "passo" : 5.08, "pld" : 0.254, "min" : 10, "alt" : 1.27, "larg" : 2.57, "ponta" : 1.386, "total" : 2.3,
            "canal" : [1.4, 0.4, 0.25, 2.67] }
    };
export const FLANGE_ESPESSURA = 1.5 * millimeter;
export const FLANGE_ABA = 2 * millimeter; // quanto o flange passa do diâmetro externo
export const FLANGE_CHANFRO = 1.3 * millimeter;

export const LIM_POLIA = { (unitless) : [9, 20, 200] } as IntegerBoundSpec;
export const LIM_POLIA2 = { (unitless) : [9, 40, 200] } as IntegerBoundSpec;
export const LIM_CORREIA = { (unitless) : [10, 80, 400] } as IntegerBoundSpec;
export const LIM_LARGURA = { (millimeter) : [2, 9, 100] } as LengthBoundSpec;
export const LIM_FOLGA_DENTE = { (millimeter) : [0, 0, 0.6] } as LengthBoundSpec;

export function planoDoCentro(context is Context, centro is Query) returns Plane
{
    if (isQueryEmpty(context, centro))
        return plane(vector(0, 0, 0) * millimeter, vector(0, 0, 1), vector(1, 0, 0));
    if (!isQueryEmpty(context, qBodyType(centro, BodyType.MATE_CONNECTOR)))
        return plane(evMateConnector(context, { "mateConnector" : centro }));
    var p = evOwnerSketchPlane(context, { "entity" : centro });
    p.origin = evVertexPoint(context, { "vertex" : centro });
    return p;
}

/** Meio canal reto (HTD e XL), do diâmetro externo até o fundo: arcos [centro, raio, início, fim] e retas [início, fim]. */
export function meioCanalReto(p is map, Ro is number) returns array
{
    const yb = Ro - p.canal[0];
    const rb = p.canal[1];
    const rt = p.canal[2];
    const w = p.canal[3] / 2;
    var ang = 25 * degree; // XL: flancos de 50 graus
    var c = vector(0, yb + rb);
    if (p.ponta != undefined)
    {
        const yq = sqrt(Ro * Ro - w * w);
        c[0] = w - (yq - yb) * tan(ang) - rb * (1 - sin(ang)) / cos(ang);
    }
    const resolve = function(a)
        {
            const d = vector(sin(a), cos(a));
            const n = vector(cos(a), -sin(a));
            const q = c + rb * n;
            const o = q + rt * n;
            const b = dot(o, d);
            const t = -b + sqrt(max(0, b * b - dot(o, o) + (Ro - rt) ^ 2));
            return { "fundo" : q, "flanco" : q + t * d, "topo" : o + t * d };
        };
    if (p.ponta == undefined) // HTD: acha o ângulo que dá a largura nominal do canal
    {
        var lo = 0.1;
        var hi = 60;
        for (var i = 0; i < 40; i += 1)
        {
            const meio = (lo + hi) / 2;
            if (resolve(meio * degree).flanco[0] < w)
                lo = meio;
            else
                hi = meio;
        }
        ang = lo * degree;
    }
    const s = resolve(ang);
    var out = [{ "c" : s.topo, "r" : rt, "p" : s.topo * (Ro / norm(s.topo)), "q" : s.flanco },
        { "p" : s.flanco, "q" : s.fundo },
        { "c" : c, "r" : rb, "p" : s.fundo, "q" : vector(c[0], yb) }];
    if (c[0] > 1e-6)
        out = append(out, { "p" : vector(c[0], yb), "q" : vector(0, yb) });
    return out;
}

/** Ponto do canal GT gerado pelo dente da correia (arco a, ângulo g em graus) rolando na polia de raio R. */
export function envolvente(a is array, g is number, R is number, pld is number) returns Vector
{
    const k = pld + a[1];
    const co = cos(g * degree);
    const se = sin(g * degree);
    const q = k * co / se;
    const t = (q - a[0]) / R * radian;
    const x = q + a[2] * co;
    const y = R - k - a[2] * se;
    return vector(x * cos(t) - y * sin(t), x * sin(t) + y * cos(t));
}

/** Cruzamento dos segmentos pq e ab, ou undefined. */
export function cruzamento(p is Vector, q is Vector, a is Vector, b is Vector)
{
    const d = (q[0] - p[0]) * (b[1] - a[1]) - (q[1] - p[1]) * (b[0] - a[0]);
    if (abs(d) < 1e-15)
        return undefined;
    const s = ((a[0] - p[0]) * (b[1] - a[1]) - (a[1] - p[1]) * (b[0] - a[0])) / d;
    const t = ((a[0] - p[0]) * (q[1] - p[1]) - (a[1] - p[1]) * (q[0] - p[0])) / d;
    if (s < -1e-9 || s > 1 + 1e-9 || t < -1e-9 || t > 1 + 1e-9)
        return undefined;
    return p + s * (q - p);
}

/** Meio canal GT, do diâmetro externo até o fundo: lista de curvas (pontos). undefined se não existir. */
export function meioCanalGT(p is map, R is number)
{
    const Ro = R - p.pld;
    const N = 24;
    var ramos = [];
    var dobrou = false;
    for (var j = 0; j < 3; j += 1)
    {
        const a = p.arcos[j];
        const k = p.pld + a[1];
        const vivo = function(g)
            {
                const s = sin(g * degree);
                return j == 0 ? (-a[2] * s - k * (k + a[2] * s) / (R * s * s) > 0) : (R * s * s - k - a[2] * s > 0);
            };
        var ini = a[3];
        var fim = a[4];
        const boaPonta = j == 0 ? ini : fim;
        const outraPonta = j == 0 ? fim : ini;
        if (!vivo(boaPonta))
        {
            if (j == 0)
                return undefined;
            continue;
        }
        if (!vivo(outraPonta))
        {
            var bom = boaPonta;
            var ruim = outraPonta;
            for (var i = 0; i < 30; i += 1)
            {
                const meio = (bom + ruim) / 2;
                if (vivo(meio))
                    bom = meio;
                else
                    ruim = meio;
            }
            if (j == 0)
            {
                fim = bom;
                dobrou = true;
            }
            else
                ini = bom;
        }
        var pts = [];
        for (var i = 0; i <= N; i += 1)
            pts = append(pts, envolvente(a, ini + (fim - ini) * i / N, R, p.pld));
        ramos = append(ramos, pts);
    }
    if (!dobrou)
        return ramos;
    const raiz = ramos[0];
    // o arredondamento da borda encontra o flanco
    for (var c = 1; c < size(ramos); c += 1)
        for (var i = 0; i < N; i += 1)
            for (var j = 0; j < N; j += 1)
            {
                const x = cruzamento(raiz[j], raiz[j + 1], ramos[c][i], ramos[c][i + 1]);
                if (x != undefined)
                    return concatenateArrays([[append(subArray(raiz, 0, j + 1), x),
                                    concatenateArrays([[x], subArray(ramos[c], i + 1)])], subArray(ramos, c + 1)]);
            }
    // polias bem pequenas: o flanco sai direto no diâmetro externo
    for (var c = 1; c < size(ramos); c += 1)
        for (var i = 0; i < N; i += 1)
        {
            const h0 = norm(ramos[c][i]);
            const h1 = norm(ramos[c][i + 1]);
            if (h0 >= Ro && Ro > h1)
            {
                const x = ramos[c][i] + (h0 - Ro) / (h0 - h1) * (ramos[c][i + 1] - ramos[c][i]);
                return concatenateArrays([[concatenateArrays([[x * (Ro / norm(x))], subArray(ramos[c], i + 1)])], subArray(ramos, c + 1)]);
            }
        }
    return undefined;
}

/** Desenha o contorno da polia. Devolve false se o canal não existir para esse número de dentes. */
export function desenhaPolia(sk is Sketch, p is map, z is number) returns boolean
{
    const R = p.passo * z / (2 * PI);
    const Ro = R - p.pld;
    var pecas;
    if (p.arcos != undefined)
    {
        const curvas = meioCanalGT(p, R);
        if (curvas == undefined)
            return false;
        pecas = [];
        for (var c in curvas)
        {
            const n = size(c) - 1;
            const k = min(n, 8);
            var pts = [];
            for (var i = 0; i <= k; i += 1)
                pts = append(pts, c[round(i * n / k)]);
            pecas = append(pecas, { "pts" : pts });
        }
    }
    else
        pecas = meioCanalReto(p, Ro);

    const borda = pecas[0].pts != undefined ? pecas[0].pts[0] : pecas[0].p;
    const meia = atan2(borda[0], borda[1]);
    const passo = 360 * degree / z;
    if (passo - 2 * meia <= 0 * degree)
        return false;
    for (var i = 0; i < z; i += 1)
    {
        const co = cos(i * passo);
        const se = sin(i * passo);
        for (var lado in [1, -1])
        {
            const gira = function(v) { return vector(lado * v[0] * co - v[1] * se, lado * v[0] * se + v[1] * co) * millimeter; };
            for (var k = 0; k < size(pecas); k += 1)
            {
                const s = pecas[k];
                const n = i ~ (lado == 1 ? "a" : "b") ~ k;
                if (s.pts != undefined)
                    skFitSpline(sk, "canal" ~ n, { "points" : mapArray(s.pts, gira) });
                else if (s.c != undefined)
                    skArc(sk, "canal" ~ n, { "start" : gira(s.p),
                                "mid" : gira(s.c + s.r * normalize(normalize(s.p - s.c) + normalize(s.q - s.c))),
                                "end" : gira(s.q) });
                else
                    skLineSegment(sk, "canal" ~ n, { "start" : gira(s.p), "end" : gira(s.q) });
            }
        }
        const a0 = 90 * degree + i * passo;
        skArc(sk, "topo" ~ i, { "start" : polar(Ro * millimeter, a0 + meia),
                    "mid" : polar(Ro * millimeter, a0 + passo / 2),
                    "end" : polar(Ro * millimeter, a0 + passo - meia) });
    }
    return true;
}

/** Comprimento da correia em volta de duas polias (raios primitivos e distância em mm). */
export function comprimentoCorreia(r1 is number, r2 is number, c is number) returns number
{
    const d = r1 - r2;
    return 2 * sqrt(c * c - d * d) + PI * (r1 + r2) + 2 * d * (asin(d / c) / radian);
}

/** Lado dentado da correia. ponto(s, d) dá a posição no comprimento s, a d mm para fora da linha primitiva. */
export function desenhaDentesCorreia(sk is Sketch, p is map, n is number, passo is number, folga is number, ponto is function)
{
    const liga = function(nome, u, m, v)
        {
            const corda = v - u;
            if (abs(corda[0] * (m[1] - u[1]) - corda[1] * (m[0] - u[0])) < 1e-3 * norm(corda))
                skLineSegment(sk, nome, { "start" : u * millimeter, "end" : v * millimeter });
            else
                skArc(sk, nome, { "start" : u * millimeter, "mid" : m * millimeter, "end" : v * millimeter });
        };

    const w = p.larg - folga;
    const vale = -p.pld;
    
    for (var k = 0; k < n; k += 1)
    {
        const meio = (k + 0.5) * passo;
        if (p.arcos != undefined)
        {
            for (var j = 0; j < 3; j += 1)
            {
                const q = p.arcos[j];
                for (var lado in [-1, 1])
                {
                    const em = function(g)
                        {
                            return ponto(meio + lado * (q[0] + q[2] * cos(g * degree)) * w / p.larg, vale - q[1] - q[2] * sin(g * degree));
                        };
                    liga("dente" ~ k ~ "_" ~ j ~ (lado == 1 ? "b" : "a"), em(q[3]), em((q[3] + q[4]) / 2), em(q[4]));
                }
            }
        }
        else if (p.ponta != undefined)
        {
            const t = p.ponta - folga;
            const v = [ponto(meio - w / 2, vale), ponto(meio - t / 2, vale - p.alt), ponto(meio + t / 2, vale - p.alt), ponto(meio + w / 2, vale)];
            for (var j = 0; j < 3; j += 1)
                skLineSegment(sk, "dente" ~ k ~ "_" ~ j, { "start" : v[j] * millimeter, "end" : v[j + 1] * millimeter });
        }
        else
            liga("dente" ~ k, ponto(meio - w / 2, vale), ponto(meio, vale - p.alt), ponto(meio + w / 2, vale));
        liga("vale" ~ k, ponto(meio + w / 2, vale), ponto(meio + passo / 2, vale), ponto(meio + passo - w / 2, vale));
    }
}

// ===== ENGRENAGENS =====

// ---------------------------------------------------------------------------
// Engrenagem cônica (par a 90 graus)
// ---------------------------------------------------------------------------

export enum EasyParCone
{
    annotation { "Name" : "Pinhao e coroa" }
    PAR,
    annotation { "Name" : "So o pinhao" }
    PINHAO,
    annotation { "Name" : "So a coroa" }
    COROA
}

const LIM_CONE1 = { (unitless) : [5, 15, 200] } as IntegerBoundSpec;
const LIM_CONE2 = { (unitless) : [5, 30, 200] } as IntegerBoundSpec;
const LIM_FACE = { (millimeter) : [1, 12, 300] } as LengthBoundSpec;

/**
 * Uma engrenagem cônica: apice do cone, eixo (do apice para as costas) e contato (direção radial onde ela toca a outra).
 * dente = true deixa um dente no contato; false deixa um vão.
 */
function criaCone(context is Context, id is Id, d is map)
{
    const m = d.m;
    const Re = d.Re;
    const delta = d.delta;
    const co = cos(delta);
    const se = sin(delta);
    const ha = m * (d.addendum + d.deslocamento);
    const hf = m * (d.addendum + d.folgaPe - d.deslocamento);
    const razao = (Re - d.face) / Re;
    const minimo = razao * (Re * se - hf * co);
    if (d.furo != EasyFuro.NENHUM && raioDoFuro(d.furo, d.diametro, d.folga) > minimo - 0.5 * millimeter)
        throw regenError("O furo não cabe " ~ d.onde ~ ": ele ocupa " ~ mm(2 * raioDoFuro(d.furo, d.diametro, d.folga)) ~ " mm e o miolo tem " ~ mm(2 * max(minimo, 0 * millimeter)) ~
                " mm. Aumente os dentes ou o módulo, diminua a face ou troque o furo.", [d.campo]);

    // bloco: contorno (raio, altura no eixo) girado em volta do eixo
    const topo = vector(Re * se + ha * co, Re * co - ha * se);
    const pe = vector(Re * se - hf * co, Re * co + hf * se);
    const zero = 0 * millimeter;
    const v = [vector(zero, pe[1]), pe, topo, razao * topo, razao * pe, vector(zero, razao * pe[1])];
    const sb = newSketchOnPlane(context, id + "bloco", { "sketchPlane" : plane(d.apice, cross(d.contato, d.eixo), d.contato) });
    for (var i = 0; i < 6; i += 1)
        skLineSegment(sb, "l" ~ i, { "start" : v[i], "end" : v[(i + 1) % 6] });
    skSolve(sb);
    const eixo = line(d.apice, d.eixo);
    opRevolve(context, id + "gira", { "entities" : qSketchRegion(id + "bloco"), "axis" : eixo, "angleForward" : 360 * degree });
    const corpo = qCreatedBy(id + "gira", EntityType.BODY);

    // vão do dente: engrenagem reta virtual (Tredgold), desenhada em duas escalas e ligada em direção ao ápice
    var dd = d;
    dd.folgaPe = d.folgaPe + 0.05; // corta um pouco abaixo do pé para não sobrar lasca
    dd.raioTopo = zero;
    const zv = d.z / co;
    const g = calculaDente(m, zv, dd);
    const meia = g.meia;
    const contato = d.dente ? rotationMatrix3d(d.eixo, 180 * degree / d.z) * d.contato : d.contato;
    const P = se * contato + co * d.eixo; // geratriz do cone primitivo
    const U = co * contato - se * d.eixo; // para fora do dente
    const pts = flanco(g, g.rt + 0.5 * m);
    const vao = PI / zv * radian;
    var secoes = [];
    for (var s in [1.03, 0.85 * razao])
    {
        const sid = id + ("secao" ~ size(secoes));
        const sk = newSketchOnPlane(context, sid, { "sketchPlane" : plane(d.apice + s * Re * P, P, U) });
        const em = function(r, a) { return s * vector(r * cos(a) - g.rp, r * sin(a)); };
        var pontas = [];
        for (var lado in [1, -1])
        {
            const n = lado == 1 ? "a" : "b";
            const curva = mapArray(pts, function(q) { return em(q[0], lado * (vao - q[1])); });
            skFitSpline(sk, "flanco" ~ n, { "points" : curva });
            const comeco = em(g.ri, lado * (vao - meia(g.ri)));
            if (g.rb - g.ri > 0.001 * millimeter)
                skLineSegment(sk, "reta" ~ n, { "start" : comeco, "end" : curva[0] });
            if (g.rf > zero)
                arcoTangente(sk, "pe" ~ n, em(g.rr + g.rf, lado * (vao - g.ac)), comeco, em(g.rr, lado * (vao - g.ac)), s * g.rf);
            pontas = append(pontas, curva[size(curva) - 1]);
        }
        skArc(sk, "fundo", { "start" : em(g.rr, vao - g.ac), "mid" : em(g.rr, 0 * radian), "end" : em(g.rr, g.ac - vao) });
        skLineSegment(sk, "topo", { "start" : pontas[0], "end" : pontas[1] });
        skSolve(sk);
        secoes = append(secoes, qSketchRegion(sid));
    }
    opLoft(context, id + "vao", { "profileSubqueries" : secoes, "bodyType" : ToolBodyType.SOLID });
    var giros = [];
    var nomes = [];
    for (var i = 1; i < d.z; i += 1)
    {
        giros = append(giros, rotationAround(eixo, 360 * degree * i / d.z));
        nomes = append(nomes, "v" ~ i);
    }
    opPattern(context, id + "vaos", { "entities" : qCreatedBy(id + "vao", EntityType.BODY), "transforms" : giros, "instanceNames" : nomes });
    opBoolean(context, id + "corta", { "operationType" : BooleanOperationType.SUBTRACTION, "targets" : corpo,
                "tools" : qUnion([qCreatedBy(id + "vao", EntityType.BODY), qCreatedBy(id + "vaos", EntityType.BODY)]) });
    cortaFuro(context, id + "furo", plane(d.apice, d.eixo, d.contato), -1 * millimeter, pe[1] + 1 * millimeter, corpo, d);
    opDeleteBodies(context, id + "limpa", { "entities" : qUnion([qCreatedBy(id + "bloco", EntityType.BODY), qCreatedBy(id + "secao0", EntityType.BODY), qCreatedBy(id + "secao1", EntityType.BODY)]) });
    setProperty(context, { "entities" : corpo, "propertyType" : PropertyType.NAME, "value" : d.nome });
}

// ---------------------------------------------------------------------------
// Sem-fim e coroa
// ---------------------------------------------------------------------------

export enum EasySemFim
{
    annotation { "Name" : "Sem-fim e coroa montados" }
    PAR,
    annotation { "Name" : "So o sem-fim" }
    SEMFIM,
    annotation { "Name" : "So a coroa" }
    COROA
}

export enum EasyPerfilSemFim
{
    annotation { "Name" : "ZA (reto no eixo)" }
    ZA,
    annotation { "Name" : "ZN (reto na normal)" }
    ZN
}

const LIM_ENTRADAS = { (unitless) : [1, 1, 6] } as IntegerBoundSpec;
const LIM_COROA = { (unitless) : [17, 30, 120] } as IntegerBoundSpec;
const LIM_Q = { (unitless) : [6, 10, 25] } as RealBoundSpec;
const LIM_ROSCA = { (millimeter) : [1, 40, 500] } as LengthBoundSpec;
const LIM_COROA_FACE = { (millimeter) : [1, 15, 200] } as LengthBoundSpec;
const LIM_ENTRE = { (millimeter) : [5, 40, 1000] } as LengthBoundSpec;
const LIM_ZERO = { (millimeter) : [0, 0, 5] } as LengthBoundSpec;
const LIM_JOGO_SF = { (millimeter) : [0, 0.1, 2] } as LengthBoundSpec;

/** Rosca do sem-fim: cilindro menos o vão trapezoidal varrido em hélice. centro no meio da rosca; roda aponta para a coroa. */
function criaSemFim(context is Context, id is Id, d is map)
{
    const m = d.m;
    const px = PI * m;
    const avanco = px * d.z1;
    const eixo = d.eixo;
    fCylinder(context, id + "bloco", { "bottomCenter" : d.centro - d.b1 / 2 * eixo, "topCenter" : d.centro + d.b1 / 2 * eixo, "radius" : d.ra1 });
    const corpo = qCreatedBy(id + "bloco", EntityType.BODY);
    // vão no plano que contém o eixo; passa um pouco do topo e das pontas
    const largura = function(r) { return px / 4 + d.jx / 4 + (r - d.r1) * d.tanX; };
    const cima = d.ra1 + 0.2 * m;
    const baixo = d.r1 - d.hf1;
    const y0 = -(d.b1 / 2 + largura(cima) + 0.1 * m);
    // um filete de frente para a coroa em y = 0, então o vão fica a meio passo
    const sinal = d.direita ? 1 : -1;
    const u = rotationMatrix3d(eixo, sinal * 360 * degree * ((y0 - px / 2) / avanco)) * d.roda;
    const inicio = d.centro + y0 * eixo;
    const sk = newSketchOnPlane(context, id + "vao", { "sketchPlane" : plane(inicio, cross(u, eixo), u) });
    const v = [vector(cima, largura(cima)), vector(cima, -largura(cima)), vector(baixo, -max(largura(baixo), 0.05 * m)), vector(baixo, max(largura(baixo), 0.05 * m))];
    for (var i = 0; i < 4; i += 1)
        skLineSegment(sk, "l" ~ i, { "start" : v[i], "end" : v[(i + 1) % 4] });
    skSolve(sk);
    varreEmHelice(context, id + "corte", { "perfil" : qSketchRegion(id + "vao"), "eixo" : line(inicio, eixo), "inicio" : inicio + d.r1 * u,
                "raio" : d.r1, "passo" : avanco, "altura" : -2 * y0, "direita" : d.direita });
    var ferramentas = [qCreatedBy(id + "corte", EntityType.BODY)];
    if (d.z1 > 1)
    {
        var giros = [];
        var nomes = [];
        for (var i = 1; i < d.z1; i += 1)
        {
            giros = append(giros, rotationAround(line(d.centro, eixo), 360 * degree * i / d.z1));
            nomes = append(nomes, "e" ~ i);
        }
        opPattern(context, id + "entradas", { "entities" : ferramentas[0], "transforms" : giros, "instanceNames" : nomes });
        ferramentas = append(ferramentas, qCreatedBy(id + "entradas", EntityType.BODY));
    }
    opBoolean(context, id + "corta", { "operationType" : BooleanOperationType.SUBTRACTION, "targets" : corpo, "tools" : qUnion(ferramentas) });
    opDeleteBodies(context, id + "limpa", { "entities" : qCreatedBy(id + "vao", EntityType.BODY) });
    if (d.raioTopo > 0.01 * millimeter)
    {
        const topo = qUnion(filter(evaluateQuery(context, qGeometry(qOwnedByBody(corpo, EntityType.FACE), GeometryType.CYLINDER)), function(f)
                { return abs(evSurfaceDefinition(context, { "face" : f }).radius - d.ra1) < 0.001 * millimeter; }));
        const pontas = qGeometry(qOwnedByBody(corpo, EntityType.FACE), GeometryType.PLANE);
        const arestas = qSubtraction(qAdjacent(topo, AdjacencyType.EDGE, EntityType.EDGE), qAdjacent(pontas, AdjacencyType.EDGE, EntityType.EDGE));
        try silent
        {
            opFillet(context, id + "topo", { "entities" : arestas, "radius" : min(d.raioTopo, 0.35 * m) });
        }
        catch
        {
            reportFeatureWarning(context, id, "Não foi possível arredondar o topo do filete. O sem-fim ficou com canto vivo.");
        }
    }
    setProperty(context, { "entities" : corpo, "propertyType" : PropertyType.NAME, "value" : "Sem-fim " ~ d.z1 ~ " entrada" ~ (d.z1 > 1 ? "s" : "") ~ " MOD " ~ mm(m) });
}

/**
 * Flanco conjugado da coroa: meia largura angular do vão no raio R da seção de altura h (mm), para o lado s (1 ou -1).
 * O sem-fim rola na coroa; a folga máxima ao longo do rolamento dá o limite do material.
 */
function flancoCoroa(d is map, h is number, R is number, raiz is number, s is number) returns number
{
    const lim = acos(min(1, raiz / R)) / radian;
    const F = function(u)
        {
            const X = R * cos(u * radian);
            const rc = max(d.nrf1, min(d.nra0, sqrt((d.na - X) ^ 2 + h * h)));
            const giro = asin(max(-0.999, min(0.999, h / rc))) / radian;
            return s * (R * sin(u * radian) - d.nr2 * u - d.sinal * d.navanco * giro / (2 * PI)) + d.nsx / 2 - (rc - d.nr1) * d.tanX;
        };
    const ouro = 0.6180339887498949;
    var lo = -lim;
    var hi = lim;
    var c = hi - ouro * (hi - lo);
    var e = lo + ouro * (hi - lo);
    var fc = F(c);
    var fe = F(e);
    for (var i = 0; i < 24; i += 1)
    {
        if (fc > fe)
        {
            hi = e;
            e = c;
            fe = fc;
            c = hi - ouro * (hi - lo);
            fc = F(c);
        }
        else
        {
            lo = c;
            c = e;
            fc = fe;
            e = lo + ouro * (hi - lo);
            fe = F(e);
        }
    }
    return F((lo + hi) / 2) / d.nr2;
}

function criaCoroaSemFim(context is Context, id is Id, d is map)
{
    const m = d.m / millimeter;
    const a = d.na;
    const b2 = d.b2 / millimeter;
    const ra2 = d.nra2;
    const re2 = d.nre2;
    const rg = a - ra2;
    // bloco com a garganta
    const termo = rg * rg - (a - re2) ^ 2;
    const zInt = termo > 1e-9 ? sqrt(termo) : 0;
    const zArco = min(zInt, b2 / 2);
    const estreita = b2 / 2 <= zInt + 1e-4;
    const xArco = a - sqrt(max(1e-6, rg * rg - zArco * zArco));
    var ch = d.chanfro / millimeter;
    var perfil = []; // pontos (raio, altura) da metade de cima, do arco até o eixo
    var zFim = zArco;
    if (estreita)
    {
        ch = min(ch, min(b2 / 2 * 0.45, (xArco - ra2) * 0.45));
        if (ch > 1e-3)
        {
            zFim = b2 / 2 - ch;
            perfil = [vector(xArco - ch, b2 / 2)];
        }
    }
    else
    {
        ch = min(ch, min((b2 / 2 - zArco) * 0.95, b2 / 2 * 0.45));
        perfil = ch > 1e-3 ? [vector(re2, b2 / 2 - ch), vector(re2 - ch, b2 / 2)] : [vector(re2, b2 / 2)];
    }
    const xFim = a - sqrt(max(1e-6, rg * rg - zFim * zFim));
    const sb = newSketchOnPlane(context, id + "bloco", { "sketchPlane" : plane(d.centroCoroa, cross(d.x, d.n), d.x) });
    skArc(sb, "garganta", { "start" : vector(xFim, -zFim) * millimeter, "mid" : vector(ra2, 0) * millimeter, "end" : vector(xFim, zFim) * millimeter });
    for (var lado in [1, -1])
    {
        var antes = vector(xFim, zFim);
        var k = 0;
        for (var q in append(perfil, vector(0, b2 / 2)))
        {
            skLineSegment(sb, "l" ~ (lado == 1 ? "a" : "b") ~ k, { "start" : vector(antes[0], lado * antes[1]) * millimeter, "end" : vector(q[0], lado * q[1]) * millimeter });
            antes = q;
            k += 1;
        }
    }
    skLineSegment(sb, "eixo", { "start" : vector(0, b2 / 2) * millimeter, "end" : vector(0, -b2 / 2) * millimeter });
    skSolve(sb);
    const eixo = line(d.centroCoroa, d.n);
    opRevolve(context, id + "gira", { "entities" : qSketchRegion(id + "bloco"), "axis" : eixo, "angleForward" : 360 * degree });
    const corpo = qCreatedBy(id + "gira", EntityType.BODY);

    // vão do dente: seções paralelas ligadas por loft
    const K = d.secoes;
    const zMax = b2 / 2 * 1.05;
    const rTopo = re2 + 0.6 * m;
    var secoes = [];
    var sobras = [qCreatedBy(id + "bloco", EntityType.BODY)];
    for (var i = 0; i < K; i += 1)
    {
        const h = -zMax + 2 * zMax * i / (K - 1);
        var rBloco = re2;
        if (abs(h) <= zArco)
            rBloco = min(re2, a - sqrt(max(0, rg * rg - h * h)));
        else if (zArco < zInt - 1e-3)
            rBloco = min(re2, a - sqrt(max(0, rg * rg - zArco * zArco)));
        const raiz = a - sqrt(max(0.1, d.nra0 ^ 2 - h * h));
        const r0 = raiz + 0.01 * m;
        const r1 = min(re2, max(ra2, rBloco));
        if (r1 <= r0)
            throw regenError("A largura da coroa é grande demais para este módulo. Diminua a largura.", ["b2"]);
        const sid = id + ("secao" ~ i);
        const sk = newSketchOnPlane(context, sid, { "sketchPlane" : plane(d.centroCoroa + h * millimeter * d.n, d.n, d.x) });
        var pe = [];
        var topo = [];
        for (var s in [1, -1])
        {
            var pts = [];
            var ang = 0;
            for (var j = 0; j < 6; j += 1)
            {
                const R = r0 + (r1 - r0) * j / 5;
                ang = -s * flancoCoroa(d, h, R, raiz, s);
                pts = append(pts, polar(R * millimeter, ang * radian));
            }
            const fim = polar(rTopo * millimeter, ang * radian);
            const n = s == 1 ? "a" : "b";
            skFitSpline(sk, "flanco" ~ n, { "points" : pts });
            skLineSegment(sk, "sobe" ~ n, { "start" : pts[5], "end" : fim });
            pe = append(pe, pts[0]);
            topo = append(topo, fim);
        }
        skLineSegment(sk, "fundo", { "start" : pe[0], "end" : pe[1] });
        skLineSegment(sk, "topo", { "start" : topo[0], "end" : topo[1] });
        skSolve(sk);
        secoes = append(secoes, qSketchRegion(sid));
        sobras = append(sobras, qCreatedBy(sid, EntityType.BODY));
    }
    opLoft(context, id + "vao", { "profileSubqueries" : secoes, "bodyType" : ToolBodyType.SOLID });
    var giros = [];
    var nomes = [];
    for (var i = 1; i < d.z2; i += 1)
    {
        giros = append(giros, rotationAround(eixo, 360 * degree * i / d.z2));
        nomes = append(nomes, "v" ~ i);
    }
    opPattern(context, id + "vaos", { "entities" : qCreatedBy(id + "vao", EntityType.BODY), "transforms" : giros, "instanceNames" : nomes });
    opBoolean(context, id + "corta", { "operationType" : BooleanOperationType.SUBTRACTION, "targets" : corpo,
                "tools" : qUnion([qCreatedBy(id + "vao", EntityType.BODY), qCreatedBy(id + "vaos", EntityType.BODY)]) });
    opDeleteBodies(context, id + "limpa", { "entities" : qUnion(sobras) });
    setProperty(context, { "entities" : corpo, "propertyType" : PropertyType.NAME, "value" : "Coroa sem-fim " ~ d.z2 ~ "d MOD " ~ mm(d.m) });
}

annotation { "Feature Type Name" : "Engrenagem Cilindrica (EasyCad)",
        "Feature Type Description" : "Engrenagem de dentes retos com furos REV e goBILDA e folga para impressao 3D. Robotech FTC 26914." }
export const engrenagemCilindrica = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        camposDoModulo(definition);
        annotation { "Name" : "Dentes" }
        isInteger(definition.dentes, LIM_DENTES);
        annotation { "Name" : "Espessura" }
        isLength(definition.espessura, LIM_ESPESSURA);
        annotation { "Name" : "Inverter direcao", "UIHint" : UIHint.OPPOSITE_DIRECTION }
        definition.inverter is boolean;
        camposDoFuro(definition);
        campoCentro(definition);
        annotation { "Group Name" : "Avancado", "Collapsed By Default" : true }
        {
            camposAvancados(definition);
            annotation { "Name" : "Deslocamento de perfil (x)" }
            isReal(definition.deslocamento, LIM_DESLOC);
        }
    }
    {
        const m = moduloEscolhido(definition);
        const z = definition.dentes;
        const g = calculaDente(m, z, definition);
        verificaFuro(definition, g.rr);
        const plano = planoDoCentro(context, definition.centro);
        const sk = newSketchOnPlane(context, id + "esboco", { "sketchPlane" : plano });
        desenhaDentes(sk, g, z);
        desenhaFuro(sk, definition.furo, definition.diametro, definition.folga);
        skSolve(sk);
        opExtrude(context, id + "corpo", { "entities" : qSketchRegion(id + "esboco", true),
                    "direction" : (definition.inverter ? -1 : 1) * plano.normal,
                    "endBound" : BoundingType.BLIND, "endDepth" : definition.espessura });
        opDeleteBodies(context, id + "limpa", { "entities" : qCreatedBy(id + "esboco", EntityType.BODY) });
        setProperty(context, { "entities" : qCreatedBy(id + "corpo", EntityType.BODY), "propertyType" : PropertyType.NAME,
                    "value" : "Engrenagem " ~ z ~ "d MOD " ~ mm(m) });
        reportFeatureInfo(context, id, "Diâmetro primitivo: " ~ mm(2 * g.rp) ~ " mm. Diâmetro externo: " ~ mm(2 * g.rt) ~ " mm.");
    }, mergeMaps(mergeMaps(PADRAO_DENTE, PADRAO_FURO), { "dentes" : 40, "espessura" : 10 * millimeter }));

annotation { "Feature Type Name" : "Engrenagem Espinha de Peixe (EasyCad)",
        "Feature Type Description" : "Engrenagem com dentes em V. Para um par, crie uma normal e outra Espelhada. Robotech FTC 26914." }
export const engrenagemEspinha = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        camposDoModulo(definition);
        annotation { "Name" : "Dentes" }
        isInteger(definition.dentes, LIM_DENTES);
        annotation { "Name" : "Espessura" }
        isLength(definition.espessura, LIM_ESPESSURA);
        annotation { "Name" : "Inverter direcao", "UIHint" : UIHint.OPPOSITE_DIRECTION }
        definition.inverter is boolean;
        annotation { "Name" : "Angulo da helice" }
        isAngle(definition.helice, LIM_HELICE);
        annotation { "Name" : "Espelhada (para formar o par)" }
        definition.espelhada is boolean;
        camposDoFuro(definition);
        campoCentro(definition);
        annotation { "Group Name" : "Avancado", "Collapsed By Default" : true }
        {
            camposAvancados(definition);
            annotation { "Name" : "Deslocamento de perfil (x)" }
            isReal(definition.deslocamento, LIM_DESLOC);
        }
    }
    {
        const m = moduloEscolhido(definition);
        const z = definition.dentes;
        const g = calculaDente(m, z, definition);
        verificaFuro(definition, g.rr);
        const plano = planoDoCentro(context, definition.centro);
        const dir = (definition.inverter ? -1 : 1) * plano.normal;
        const base = plane(plano.origin, dir, plano.x);
        const h = definition.espessura;

        const sk = newSketchOnPlane(context, id + "esboco", { "sketchPlane" : base });
        desenhaDentes(sk, g, z);
        skSolve(sk);
        // metade de baixo: o perfil sobe girando em volta do eixo
        varreEmHelice(context, id + "metade", { "perfil" : qSketchRegion(id + "esboco", true), "eixo" : line(base.origin, dir), "inicio" : base.origin + g.rp * base.x,
                    "raio" : g.rp, "passo" : 2 * PI * g.rp / tan(definition.helice), "altura" : h / 2, "direita" : !definition.espelhada });
        const corpo = qCreatedBy(id + "metade", EntityType.BODY)->qBodyType(BodyType.SOLID);
        // metade de cima: espelho no plano do meio
        opPattern(context, id + "espelho", { "entities" : corpo, "transforms" : [mirrorAcross(plane(base.origin + h / 2 * dir, dir))], "instanceNames" : ["cima"] });
        opBoolean(context, id + "une", { "operationType" : BooleanOperationType.UNION, "tools" : qUnion([corpo, qCreatedBy(id + "espelho", EntityType.BODY)]) });
        const tudo = qCreatedBy(id, EntityType.BODY)->qBodyType(BodyType.SOLID);
        cortaFuro(context, id + "furo", base, -1 * millimeter, h + 1 * millimeter, tudo, definition);
        opDeleteBodies(context, id + "limpa", { "entities" : qCreatedBy(id + "esboco", EntityType.BODY) });
        setProperty(context, { "entities" : tudo, "propertyType" : PropertyType.NAME,
                    "value" : "Espinha de peixe " ~ z ~ "d MOD " ~ mm(m) ~ (definition.espelhada ? " (espelhada)" : "") });
        reportFeatureInfo(context, id, "Diâmetro primitivo: " ~ mm(2 * g.rp) ~ " mm. Diâmetro externo: " ~ mm(2 * g.rt) ~ " mm.");
    }, mergeMaps(mergeMaps(PADRAO_DENTE, PADRAO_FURO), { "dentes" : 40, "espessura" : 12 * millimeter, "helice" : 20 * degree, "espelhada" : false }));

annotation { "Feature Type Name" : "Engrenagem Conica 90 (EasyCad)",
        "Feature Type Description" : "Par de engrenagens conicas para virar o movimento em 90 graus. Robotech FTC 26914." }
export const engrenagemConica = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Gerar" }
        definition.gerar is EasyParCone;
        annotation { "Name" : "Modulo", "Default" : EasyModulo.OUTRO }
        definition.padrao is EasyModulo;
        if (definition.padrao == EasyModulo.OUTRO)
        {
            annotation { "Name" : "Modulo (mm)" }
            isReal(definition.modulo, LIM_MODULO);
        }
        annotation { "Name" : "Dentes do pinhao" }
        isInteger(definition.dentes, LIM_CONE1);
        annotation { "Name" : "Dentes da coroa" }
        isInteger(definition.dentes2, LIM_CONE2);
        annotation { "Name" : "Largura da face" }
        isLength(definition.face, LIM_FACE);
        annotation { "Name" : "Inverter direcao", "UIHint" : UIHint.OPPOSITE_DIRECTION }
        definition.inverter is boolean;

        if (definition.gerar != EasyParCone.COROA)
        {
            annotation { "Group Name" : "Furo do pinhao", "Collapsed By Default" : false }
            {
                annotation { "Name" : "Furo do pinhao", "Default" : EasyFuro.REX8 }
                definition.furo is EasyFuro;
                if (definition.furo == EasyFuro.REDONDO)
                {
                    annotation { "Name" : "Diametro (pinhao)" }
                    isLength(definition.diametro, LIM_DIAMETRO);
                }
                if (definition.furo != EasyFuro.NENHUM)
                {
                    annotation { "Name" : "Folga (pinhao)" }
                    isLength(definition.folga, LIM_FOLGA);
                }
            }
        }
        if (definition.gerar != EasyParCone.PINHAO)
        {
            annotation { "Group Name" : "Furo da coroa", "Collapsed By Default" : false }
            {
                annotation { "Name" : "Furo da coroa", "Default" : EasyFuro.REX8 }
                definition.furo2 is EasyFuro;
                if (definition.furo2 == EasyFuro.REDONDO)
                {
                    annotation { "Name" : "Diametro (coroa)" }
                    isLength(definition.diametro2, LIM_DIAMETRO);
                }
                if (definition.furo2 != EasyFuro.NENHUM)
                {
                    annotation { "Name" : "Folga (coroa)" }
                    isLength(definition.folga2, LIM_FOLGA);
                }
            }
        }
        campoCentro(definition);
        annotation { "Group Name" : "Avancado", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Angulo de pressao" }
            isAngle(definition.pressao, LIM_ANGULO);
            annotation { "Name" : "Folga entre dentes" }
            isLength(definition.jogo, LIM_JOGO);
            annotation { "Name" : "Raio no pe do dente" }
            isLength(definition.raioPe, LIM_RAIO);
            annotation { "Name" : "Altura do topo (addendum)" }
            isReal(definition.addendum, LIM_ADDENDUM);
            annotation { "Name" : "Folga no pe (c)" }
            isReal(definition.folgaPe, LIM_FOLGA_PE);
            annotation { "Name" : "Deslocamento do pinhao (x1)" }
            isReal(definition.deslocamento, LIM_DESLOC);
            annotation { "Name" : "Deslocamento da coroa (x2)" }
            isReal(definition.deslocamento2, LIM_DESLOC);
        }
    }
    {
        const m = moduloEscolhido(definition);
        const z1 = definition.dentes;
        const z2 = definition.dentes2;
        const Re = m * sqrt(z1 * z1 + z2 * z2) / 2;
        if (definition.face >= 0.9 * Re)
            throw regenError("A largura da face deve ser menor que " ~ mm(0.9 * Re) ~ " mm para esses dentes. O usual é até " ~ mm(Re / 3) ~ " mm.", ["face"]);
        const delta1 = atan2(z1, z2);
        const plano = planoDoCentro(context, definition.centro);
        const n = (definition.inverter ? -1 : 1) * plano.normal;
        // as costas da coroa ficam no plano; o pinhão sai na direção X
        const hf2 = m * (definition.addendum + definition.folgaPe - definition.deslocamento2);
        const apice = plano.origin + (Re * sin(delta1) + hf2 * cos(delta1)) * n;
        var d = mergeMaps(definition, { "m" : m, "Re" : Re, "apice" : apice });
        if (definition.gerar != EasyParCone.COROA)
            criaCone(context, id + "pinhao", mergeMaps(d, { "z" : z1, "delta" : delta1, "eixo" : plano.x, "contato" : -n, "dente" : false,
                            "campo" : "furo", "onde" : "no pinhão", "nome" : "Pinhao conico " ~ z1 ~ "d MOD " ~ mm(m) }));
        if (definition.gerar != EasyParCone.PINHAO)
            criaCone(context, id + "coroa", mergeMaps(d, { "z" : z2, "delta" : 90 * degree - delta1, "eixo" : -n, "contato" : plano.x, "dente" : true,
                            "furo" : definition.furo2, "diametro" : definition.diametro2, "folga" : definition.folga2, "deslocamento" : definition.deslocamento2,
                            "campo" : "furo2", "onde" : "na coroa", "nome" : "Coroa conica " ~ z2 ~ "d MOD " ~ mm(m) }));
        reportFeatureInfo(context, id, "Diâmetros primitivos: pinhão " ~ mm(m * z1) ~ " mm, coroa " ~ mm(m * z2) ~ " mm.");
    }, mergeMaps(PADRAO_DENTE, { "gerar" : EasyParCone.PAR, "padrao" : EasyModulo.OUTRO, "dentes" : 15, "dentes2" : 30, "face" : 10 * millimeter, "inverter" : false,
                "furo" : EasyFuro.REX8, "diametro" : 5 * millimeter, "folga" : 0 * millimeter, "furo2" : EasyFuro.REX8, "diametro2" : 5 * millimeter, "folga2" : 0 * millimeter,
                "deslocamento2" : 0, "centro" : qNothing() }));

annotation { "Feature Type Name" : "Engrenagem Sem-fim (EasyCad)",
        "Feature Type Description" : "Sem-fim e coroa, para muita reducao em pouco espaco. Robotech FTC 26914." }
export const engrenagemSemFim = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Gerar" }
        definition.gerar is EasySemFim;
        annotation { "Name" : "Modulo (mm)" }
        isReal(definition.modulo, LIM_MODULO);
        annotation { "Name" : "Entradas do sem-fim" }
        isInteger(definition.entradas, LIM_ENTRADAS);
        annotation { "Name" : "Dentes da coroa" }
        isInteger(definition.dentes, LIM_COROA);
        annotation { "Name" : "Fator de diametro (q)", "Description" : "Diametro primitivo do sem-fim = q x modulo" }
        isReal(definition.q, LIM_Q);
        annotation { "Name" : "Rosca esquerda" }
        definition.esquerda is boolean;
        annotation { "Name" : "Folga entre dentes" }
        isLength(definition.jogo, LIM_JOGO_SF);
        annotation { "Name" : "Escolher a distancia entre centros" }
        definition.porDistancia is boolean;
        if (definition.porDistancia)
        {
            annotation { "Name" : "Distancia entre centros" }
            isLength(definition.distancia, LIM_ENTRE);
        }
        else
        {
            annotation { "Name" : "Deslocamento de perfil (x2)" }
            isReal(definition.deslocamento, LIM_DESLOC);
        }
        campoCentro(definition);
        annotation { "Group Name" : "Avancado", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Perfil do sem-fim" }
            definition.perfilSF is EasyPerfilSemFim;
            annotation { "Name" : "Angulo de pressao" }
            isAngle(definition.pressao, LIM_ANGULO);
            annotation { "Name" : "Comprimento da rosca automatico", "Default" : true }
            definition.autoB1 is boolean;
            if (!definition.autoB1)
            {
                annotation { "Name" : "Comprimento da rosca" }
                isLength(definition.b1, LIM_ROSCA);
            }
            annotation { "Name" : "Largura da coroa automatica", "Default" : true }
            definition.autoB2 is boolean;
            if (!definition.autoB2)
            {
                annotation { "Name" : "Largura da coroa" }
                isLength(definition.b2, LIM_COROA_FACE);
            }
            annotation { "Name" : "Raio no topo do sem-fim" }
            isLength(definition.raioTopo, LIM_ZERO);
        }
    }
    {
        const m = definition.modulo * millimeter;
        const z1 = definition.entradas;
        const z2 = definition.dentes;
        const q = definition.q;
        const x2 = definition.porDistancia ? definition.distancia / m - (q + z2) / 2 : definition.deslocamento;
        if (abs(x2) > 1)
            throw regenError("Essa distância não serve para esses dentes. Use entre " ~ mm(m * ((q + z2) / 2 - 1)) ~ " e " ~ mm(m * ((q + z2) / 2 + 1)) ~ " mm.", ["distancia"]);
        const gama = atan2(z1, q);
        const ZA = definition.perfilSF == EasyPerfilSemFim.ZA;
        const tanX = ZA ? tan(definition.pressao) : tan(definition.pressao) / cos(gama);
        const alfaN = atan(tanX * cos(gama));
        const c = 0.2;
        const px = PI * m;
        const jx = definition.jogo / (cos(alfaN) * cos(gama));
        if (jx > 0.45 * px)
            throw regenError("A folga entre dentes é grande demais para este módulo.", ["jogo"]);
        const r1 = q * m / 2;
        const ra1 = r1 + m;
        const a = m * (q + z2 + 2 * x2) / 2;
        const ra2 = m * z2 / 2 + (1 + x2) * m;
        const re2 = ra2 + (z1 <= 3 ? 0.75 : 0.5) * m;
        const corda = re2 > a - ra1 ? 2 * sqrt(re2 ^ 2 - (a - ra1) ^ 2) : 0 * millimeter;
        const b1min = (z1 <= 2 ? 11 + 0.06 * z2 : (z1 == 3 ? 12.5 + 0.09 * z2 : 13 + 0.1 * z2)) * m;
        const b1 = definition.autoB1 ? ceil(max(b1min, max(corda + 1.5 * px, 18 * m)) / millimeter) * millimeter : definition.b1;
        const b2max = 2 * ra1 * (z1 <= 2 ? 0.75 : (z1 == 3 ? 0.7 : 0.67));
        const b2 = definition.autoB2 ? roundToPrecision(1.3 * ra1 / millimeter, 1) * millimeter : definition.b2;
        if (b1 < corda)
            throw regenError("A rosca é curta demais para esta coroa. Use pelo menos " ~ mm(corda) ~ " mm.", ["b1"]);
        if (b2 > b2max)
            throw regenError("A coroa é larga demais para este sem-fim. Use até " ~ mm(b2max) ~ " mm.", ["b2"]);
        const plano = planoDoCentro(context, definition.centro);
        const lateral = yAxis(plano);
        const so = definition.gerar == EasySemFim.SEMFIM;
        // coroa no centro, apoiada no plano; o sem-fim fica ao lado, na direção X, com o eixo na direção Y
        const d = { "m" : m, "z1" : z1, "z2" : z2, "tanX" : tanX, "jx" : jx, "r1" : r1, "ra1" : ra1, "hf1" : (1 + c) * m, "b1" : b1, "b2" : b2,
                "direita" : !definition.esquerda, "sinal" : definition.esquerda ? -1 : 1, "raioTopo" : definition.raioTopo, "chanfro" : 0.05 * b2,
                "n" : plano.normal, "x" : plano.x, "centroCoroa" : plano.origin + b2 / 2 * plano.normal,
                "eixo" : so ? plano.normal : lateral, "roda" : so ? plano.x : -plano.x,
                "centro" : so ? plano.origin + b1 / 2 * plano.normal : plano.origin + b2 / 2 * plano.normal + a * plano.x,
                "secoes" : 7,
                "na" : a / millimeter, "nr1" : r1 / millimeter, "nr2" : z2 * definition.modulo / 2, "nrf1" : (r1 - (1 + c) * m) / millimeter,
                "nra0" : (ra1 + c * m) / millimeter, "nra2" : ra2 / millimeter, "nre2" : re2 / millimeter, "nsx" : (px + jx) / 2 / millimeter, "navanco" : px * z1 / millimeter };
        if (definition.gerar != EasySemFim.COROA)
            criaSemFim(context, id + "semfim", d);
        if (!so)
            criaCoroaSemFim(context, id + "coroa", d);
        const graus = roundToPrecision(gama / degree, 1);
        reportFeatureInfo(context, id, "Redução " ~ replace(toString(roundToPrecision(z2 / z1, 2)), "\\.", ",") ~ ":1. Distância entre centros: " ~ mm(a) ~ " mm. " ~
                (graus <= 6.5 ? "Deve travar sozinho parado (autotravante)." : (graus <= 8.5 ? "Autotravamento no limite." : "Não trava sozinho: a coroa consegue girar o sem-fim.")));
    }, { "gerar" : EasySemFim.PAR, "modulo" : 2, "entradas" : 1, "dentes" : 30, "q" : 10, "esquerda" : false, "jogo" : 0.1 * millimeter, "porDistancia" : false,
        "distancia" : 40 * millimeter, "deslocamento" : 0, "centro" : qNothing(), "perfilSF" : EasyPerfilSemFim.ZA, "pressao" : 20 * degree, "autoB1" : true, "b1" : 40 * millimeter,
        "autoB2" : true, "b2" : 15 * millimeter, "raioTopo" : 0 * millimeter });

// ===== CORREIAS =====

// ---------------------------------------------------------------------------
// Correia redonda para TPU
// ---------------------------------------------------------------------------

const LIM_CORREIA_TPU = { (unitless) : [20, 60, 400] } as IntegerBoundSpec;
const LIM_FOLGA_TPU = { (millimeter) : [0, 0.15, 0.6] } as LengthBoundSpec;

// ---------------------------------------------------------------------------
// Calculadora de distância entre centros
// ---------------------------------------------------------------------------

export enum EasyTransmissao
{
    annotation { "Name" : "Engrenagem MOD 0,75 (REV plastico)" }
    G075,
    annotation { "Name" : "Engrenagem MOD 0,8 (goBILDA e REV metal)" }
    G080,
    annotation { "Name" : "Engrenagem 20DP (REV FRC)" }
    GDP20,
    annotation { "Name" : "Correia HTD 5M (goBILDA e REV FRC)" }
    BHTD5,
    annotation { "Name" : "Correia HTD 3M (goBILDA)" }
    BHTD3,
    annotation { "Name" : "Correia GT2 3 mm (REV)" }
    BGT3,
    annotation { "Name" : "Correia GT2 2 mm (goBILDA)" }
    BGT2,
    annotation { "Name" : "Correia RT25 (REV FRC)" }
    BRT25,
    annotation { "Name" : "Correia XL 5,08 mm" }
    BXL,
    annotation { "Name" : "Corrente #25 (REV)" }
    C25,
    annotation { "Name" : "Corrente #35 (REV FRC)" }
    C35,
    annotation { "Name" : "Corrente 8 mm (goBILDA)" }
    C8
}

// tipo e medida (módulo ou passo, em mm)
const TRANSMISSOES = {
        (EasyTransmissao.G075) : ["engrenagem", 0.75], (EasyTransmissao.G080) : ["engrenagem", 0.8], (EasyTransmissao.GDP20) : ["engrenagem", 1.27],
        (EasyTransmissao.BHTD5) : ["correia", 5], (EasyTransmissao.BHTD3) : ["correia", 3], (EasyTransmissao.BGT3) : ["correia", 3],
        (EasyTransmissao.BGT2) : ["correia", 2], (EasyTransmissao.BRT25) : ["correia", 6.35], (EasyTransmissao.BXL) : ["correia", 5.08],
        (EasyTransmissao.C25) : ["corrente", 6.35], (EasyTransmissao.C35) : ["corrente", 9.525], (EasyTransmissao.C8) : ["corrente", 8] };
const LIM_Z1 = { (unitless) : [8, 20, 500] } as IntegerBoundSpec;
const LIM_Z2 = { (unitless) : [8, 40, 500] } as IntegerBoundSpec;
const LIM_ELOS = { (unitless) : [8, 80, 500] } as IntegerBoundSpec;

annotation { "Feature Type Name" : "Polia Sincronizadora (EasyCad)",
        "Feature Type Description" : "Polia dentada GT2, HTD ou XL, com furos REV e goBILDA, folga e flange opcional. Robotech FTC 26914." }
export const poliaSincronizadora = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Perfil da correia", "Default" : EasyPerfil.HTD5 }
        definition.perfil is EasyPerfil;
        annotation { "Name" : "Dentes" }
        isInteger(definition.dentes, LIM_POLIA);
        annotation { "Name" : "Espessura da parte dentada" }
        isLength(definition.espessura, LIM_ESPESSURA);
        annotation { "Name" : "Inverter direcao", "UIHint" : UIHint.OPPOSITE_DIRECTION }
        definition.inverter is boolean;
        annotation { "Name" : "Flanges (abas laterais)" }
        definition.flange is boolean;

        camposDoFuro(definition);
        campoCentro(definition);
    }
    {
        const p = PERFIS[definition.perfil];
        const z = definition.dentes;
        if (z < p.min)
            throw regenError("A polia " ~ p.nome ~ " precisa de pelo menos " ~ p.min ~ " dentes.", ["dentes"]);
        const Ro = (p.passo * z / (2 * PI) - p.pld) * millimeter;
        const fundo = Ro - (p.canal != undefined ? p.canal[0] : p.alt) * millimeter;
        verificaFuro(definition, fundo);

        const base = planoDoCentro(context, definition.centro);
        const dir = (definition.inverter ? -1 : 1) * base.normal;
        const aba = definition.flange ? FLANGE_ESPESSURA : 0 * millimeter;
        const h = definition.espessura;
        const noNivel = function(d) { return plane(base.origin + d * dir, base.normal, base.x); };

        const sk = newSketchOnPlane(context, id + "esboco", { "sketchPlane" : noNivel(aba) });
        if (!desenhaPolia(sk, p, z))
            throw regenError("Dentes de menos para este perfil. Aumente os dentes.", ["dentes"]);
        desenhaFuro(sk, definition.furo, definition.diametro, definition.folga);
        skSolve(sk);
        opExtrude(context, id + "corpo", { "entities" : qSketchRegion(id + "esboco", true), "direction" : dir,
                    "endBound" : BoundingType.BLIND, "endDepth" : h });

        if (definition.flange)
        {
            for (var i = 0; i < 2; i += 1)
            {
                const f = id + ("flange" ~ i);
                const plano = noNivel(i == 0 ? 0 * millimeter : aba + h);
                const sf = newSketchOnPlane(context, f + "esboco", { "sketchPlane" : plano });
                skCircle(sf, "aba", { "center" : vector(0, 0) * millimeter, "radius" : Ro + FLANGE_ABA });
                desenhaFuro(sf, definition.furo, definition.diametro, definition.folga);
                skSolve(sf);
                opExtrude(context, f + "corpo", { "entities" : qSketchRegion(f + "esboco", true), "direction" : dir,
                            "endBound" : BoundingType.BLIND, "endDepth" : aba });
                // chanfro na borda de dentro, para a correia entrar fácil
                const borda = plano.origin + (i == 0 ? aba : 0 * millimeter) * dir + (Ro + FLANGE_ABA) * base.x;
                opChamfer(context, f + "chanfro", { "entities" : qContainsPoint(qCreatedBy(f + "corpo", EntityType.EDGE), borda),
                            "chamferType" : ChamferType.EQUAL_OFFSETS, "width" : FLANGE_CHANFRO });
                opDeleteBodies(context, f + "limpa", { "entities" : qCreatedBy(f + "esboco", EntityType.BODY) });
            }
            opBoolean(context, id + "une", { "operationType" : BooleanOperationType.UNION,
                        "tools" : qUnion([qCreatedBy(id + "corpo", EntityType.BODY), qCreatedBy(id + "flange0" + "corpo", EntityType.BODY),
                                qCreatedBy(id + "flange1" + "corpo", EntityType.BODY)]) });
        }
        opDeleteBodies(context, id + "limpa", { "entities" : qCreatedBy(id + "esboco", EntityType.BODY) });
        setProperty(context, { "entities" : qCreatedBy(id, EntityType.BODY)->qBodyType(BodyType.SOLID),
                    "propertyType" : PropertyType.NAME, "value" : "Polia " ~ p.nome ~ " " ~ z ~ "d" });
        reportFeatureInfo(context, id, "Diâmetro primitivo: " ~ mm(p.passo * z / PI * millimeter) ~ " mm. Diâmetro externo: " ~ mm(2 * Ro) ~ " mm.");
    }, {
        "perfil" : EasyPerfil.HTD5, "dentes" : 20, "espessura" : 10 * millimeter, "inverter" : false, "flange" : false,
        "furo" : EasyFuro.REX8, "diametro" : 5 * millimeter, "folga" : 0 * millimeter, "centro" : qNothing()
    });

annotation { "Feature Type Name" : "Gerador de Correias (EasyCad)",
        "Feature Type Description" : "Correia em volta de duas polias, com a distancia entre centros calculada pelos dentes. Robotech FTC 26914." }
export const geradorDeCorreias = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Perfil da correia", "Default" : EasyPerfil.HTD5 }
        definition.perfil is EasyPerfil;
        annotation { "Name" : "Dentes da polia 1" }
        isInteger(definition.dentes1, LIM_POLIA);
        annotation { "Name" : "Dentes da polia 2" }
        isInteger(definition.dentes2, LIM_POLIA2);
        annotation { "Name" : "Dentes da correia" }
        isInteger(definition.dentes, LIM_CORREIA);
        annotation { "Name" : "Largura da correia" }
        isLength(definition.largura, LIM_LARGURA);
        annotation { "Name" : "Inverter direcao", "UIHint" : UIHint.OPPOSITE_DIRECTION }
        definition.inverter is boolean;
        annotation { "Name" : "Folga nos dentes" }
        isLength(definition.folga, LIM_FOLGA_DENTE);
        annotation { "Name" : "Centro da polia 1 (opcional)", "MaxNumberOfPicks" : 1,
                    "Description" : "Ponto de esboco ou mate connector. Vazio = origem. A polia 2 fica na direcao X.",
                    "Filter" : (EntityType.VERTEX && SketchObject.YES) || BodyType.MATE_CONNECTOR }
        definition.centro is Query;
    }
    {
        const p = PERFIS[definition.perfil];
        const n = definition.dentes;
        if (definition.dentes1 < p.min || definition.dentes2 < p.min)
            throw regenError("As polias " ~ p.nome ~ " precisam de pelo menos " ~ p.min ~ " dentes.", ["dentes1", "dentes2"]);
        const r1 = definition.dentes1 * p.passo / (2 * PI);
        const r2 = definition.dentes2 * p.passo / (2 * PI);
        const perto = r1 + r2 - 2 * p.pld + 0.5; // polias quase encostando
        const total = n * p.passo;
        const minimo = comprimentoCorreia(r1, r2, perto);
        if (minimo > total + 1e-9)
            throw regenError("Os dentes não dão: a correia é curta demais para essas polias. Use pelo menos " ~ ceil(minimo / p.passo - 1e-9) ~ " dentes.", ["dentes"]);
        var lo = perto;
        var hi = total;
        for (var i = 0; i < 60; i += 1)
        {
            const meio = (lo + hi) / 2;
            if (comprimentoCorreia(r1, r2, meio) < total)
                lo = meio;
            else
                hi = meio;
        }
        const c = (lo + hi) / 2;

        // linha primitiva: volta na polia 2, reta de cima, volta na polia 1, reta de baixo
        const a = PI / 2 - asin((r1 - r2) / c) / radian;
        const reta = sqrt(c * c - (r1 - r2) ^ 2);
        const arco2 = 2 * a * r2;
        const arco1 = (2 * PI - 2 * a) * r1;
        const cima = vector(cos(a * radian), sin(a * radian));
        const baixo = vector(cima[0], -cima[1]);
        const volta = arco1 + arco2 + 2 * reta;
        const c2 = vector(c, 0);
        // ponto no comprimento s, a d mm para fora da linha primitiva
        const ponto = function(s0, d)
            {
                var s = s0 < volta ? s0 : s0 - volta;
                if (s < arco2)
                {
                    const t = (-a + s / r2) * radian;
                    return c2 + (r2 + d) * vector(cos(t), sin(t));
                }
                s -= arco2;
                if (s < reta)
                    return c2 + (r2 + d) * cima + s / reta * ((r1 + d) * cima - c2 - (r2 + d) * cima);
                s -= reta;
                if (s < arco1)
                {
                    const t = (a + s / r1) * radian;
                    return (r1 + d) * vector(cos(t), sin(t));
                }
                s -= arco1;
                return (r1 + d) * baixo + s / reta * (c2 + (r2 + d) * baixo - (r1 + d) * baixo);
            };

        const base = planoDoCentro(context, definition.centro);
        const sk = newSketchOnPlane(context, id + "esboco", { "sketchPlane" : base });
        const passo = volta / n;
        desenhaDentesCorreia(sk, p, n, passo, definition.folga / millimeter, ponto);

        // costas da correia
        const fora = p.total - p.alt - p.pld;
        const R1 = r1 + fora;
        const R2 = r2 + fora;
        skArc(sk, "costas2", { "start" : (c2 + R2 * baixo) * millimeter, "mid" : vector(c + R2, 0) * millimeter, "end" : (c2 + R2 * cima) * millimeter });
        skLineSegment(sk, "costasCima", { "start" : (c2 + R2 * cima) * millimeter, "end" : R1 * cima * millimeter });
        skArc(sk, "costas1", { "start" : R1 * cima * millimeter, "mid" : vector(-R1, 0) * millimeter, "end" : R1 * baixo * millimeter });
        skLineSegment(sk, "costasBaixo", { "start" : R1 * baixo * millimeter, "end" : (c2 + R2 * baixo) * millimeter });
        skSolve(sk);

        const corpo = qCreatedBy(id + "corpo", EntityType.BODY);
        opExtrude(context, id + "corpo", { "entities" : qSketchRegion(id + "esboco", true),
                    "direction" : (definition.inverter ? -1 : 1) * base.normal,
                    "endBound" : BoundingType.BLIND, "endDepth" : definition.largura });
        opDeleteBodies(context, id + "limpa", { "entities" : qCreatedBy(id + "esboco", EntityType.BODY) });
        // mate connectors nos dois centros: servem de "Centro" para a ferramenta de polia.
        // O X deles é girado para o canal da polia (que nasce em +Y) cair num dente da correia.
        const antes1 = arco2 + reta;
        const k1 = ceil(antes1 / passo - 0.5);
        const giros = [a + ((k1 + 0.5) * passo - antes1) / r1, -a + 0.5 * passo / r2];
        for (var i = 0; i < 2; i += 1)
        {
            const g = (giros[i] - PI / 2) * radian;
            opMateConnector(context, id + ("centro" ~ (i + 1)), { "owner" : corpo,
                        "coordSystem" : coordSystem(base.origin + i * c * millimeter * base.x, cos(g) * base.x + sin(g) * yAxis(base), base.normal) });
        }
        setProperty(context, { "entities" : corpo, "propertyType" : PropertyType.NAME, "value" : "Correia " ~ p.nome ~ " " ~ n ~ "d" });
        reportFeatureInfo(context, id, "Distância entre centros: " ~ mm(c * millimeter) ~ " mm.");
    }, {
        "perfil" : EasyPerfil.HTD5, "dentes1" : 20, "dentes2" : 40, "dentes" : 80, "largura" : 9 * millimeter, "inverter" : false,
        "folga" : 0 * millimeter, "centro" : qNothing()
    });

annotation { "Feature Type Name" : "Correia Personalizada TPU (EasyCad)",
        "Feature Type Description" : "Correia redonda e dentada para imprimir em TPU. Robotech FTC 26914." }
export const correiaTPU = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Perfil da correia", "Default" : EasyPerfil.HTD5 }
        definition.perfil is EasyPerfil;
        annotation { "Name" : "Dentes da correia" }
        isInteger(definition.dentes, LIM_CORREIA_TPU);
        annotation { "Name" : "Largura da correia" }
        isLength(definition.largura, LIM_LARGURA);
        annotation { "Name" : "Folga nos dentes" }
        isLength(definition.folga, LIM_FOLGA_TPU);
        campoCentro(definition);
    }
    {
        const p = PERFIS[definition.perfil];
        const n = definition.dentes;
        const r = n * p.passo / (2 * PI);
        const fora = r + p.total - p.alt - p.pld;
        const base = planoDoCentro(context, definition.centro);
        const sk = newSketchOnPlane(context, id + "esboco", { "sketchPlane" : base });
        desenhaDentesCorreia(sk, p, n, p.passo, definition.folga / millimeter, function(s, d)
            {
                const t = s / r * radian;
                return (r + d) * vector(cos(t), sin(t));
            });
        skCircle(sk, "costas", { "center" : vector(0, 0) * millimeter, "radius" : fora * millimeter });
        skSolve(sk);
        const corpo = qCreatedBy(id + "corpo", EntityType.BODY);
        opExtrude(context, id + "corpo", { "entities" : qSketchRegion(id + "esboco", true), "direction" : base.normal,
                    "endBound" : BoundingType.BLIND, "endDepth" : definition.largura });
        opDeleteBodies(context, id + "limpa", { "entities" : qCreatedBy(id + "esboco", EntityType.BODY) });
        setProperty(context, { "entities" : corpo, "propertyType" : PropertyType.NAME, "value" : "Correia TPU " ~ p.nome ~ " " ~ n ~ "d" });
        reportFeatureInfo(context, id, "Diâmetro de fora: " ~ mm(2 * fora * millimeter) ~ " mm.");
    }, { "perfil" : EasyPerfil.HTD5, "dentes" : 60, "largura" : 9 * millimeter, "folga" : 0.15 * millimeter, "centro" : qNothing() });

annotation { "Feature Type Name" : "Distancia entre Centros (EasyCad)",
        "Feature Type Description" : "Calcula a distancia entre eixos para engrenagem, correia ou corrente e marca os dois centros. Robotech FTC 26914." }
export const distanciaEntreCentros = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Transmissao", "Default" : EasyTransmissao.G080 }
        definition.tipo is EasyTransmissao;
        annotation { "Name" : "Dentes da peca 1" }
        isInteger(definition.dentes1, LIM_Z1);
        annotation { "Name" : "Dentes da peca 2" }
        isInteger(definition.dentes2, LIM_Z2);
        if (definition.tipo != EasyTransmissao.G075 && definition.tipo != EasyTransmissao.G080 && definition.tipo != EasyTransmissao.GDP20)
        {
            annotation { "Name" : "Dentes da correia ou elos da corrente" }
            isInteger(definition.elos, LIM_ELOS);
        }
        annotation { "Name" : "Direcao do segundo centro" }
        isAngle(definition.angulo, ANGLE_360_ZERO_DEFAULT_BOUNDS);
        campoCentro(definition);
    }
    {
        const tipo = TRANSMISSOES[definition.tipo][0];
        const k = TRANSMISSOES[definition.tipo][1];
        const z1 = definition.dentes1;
        const z2 = definition.dentes2;
        const n = definition.elos;
        var c;
        var r1 = k * z1 / (2 * PI);
        var r2 = k * z2 / (2 * PI);
        var extra = "";
        if (tipo == "engrenagem")
        {
            r1 = k * z1 / 2;
            r2 = k * z2 / 2;
            c = r1 + r2;
        }
        else if (tipo == "correia")
        {
            var lo = r1 + r2;
            var hi = n * k;
            if (hi <= lo || comprimentoCorreia(r1, r2, lo) > n * k)
                throw regenError("Os dentes não dão: correia curta demais para essas polias.", ["elos"]);
            for (var i = 0; i < 60; i += 1)
            {
                const meio = (lo + hi) / 2;
                if (comprimentoCorreia(r1, r2, meio) < n * k)
                    lo = meio;
                else
                    hi = meio;
            }
            c = (lo + hi) / 2;
            extra = " Comprimento: " ~ mm(n * k * millimeter) ~ " mm.";
        }
        else
        {
            // fórmula da REV, a mesma do Robotech Drive
            r1 = k / (2 * sin(180 * degree / z1));
            r2 = k / (2 * sin(180 * degree / z2));
            const a = 2 * n - (z1 + z2);
            const disc = a * a - 0.8105694691387022 * (z1 - z2) ^ 2;
            if (a <= 0 || disc < 0 || k / 8 * (a + sqrt(disc)) <= r1 + r2)
                throw regenError("Corrente curta demais para essas coroas.", ["elos"]);
            c = k / 8 * (a + sqrt(disc));
            extra = " Comprimento: " ~ mm(n * k * millimeter) ~ " mm." ~ (n % 2 == 1 ? " Número ímpar de elos: precisa de um elo de emenda especial." : "");
        }
        // marca os centros e os diâmetros primitivos num esboço
        const sk = newSketchOnPlane(context, id + "esboco", { "sketchPlane" : planoDoCentro(context, definition.centro) });
        const o = vector(0, 0) * millimeter;
        const f = c * millimeter * vector(cos(definition.angulo), sin(definition.angulo));
        skCircle(sk, "peca1", { "center" : o, "radius" : r1 * millimeter, "construction" : true });
        skCircle(sk, "peca2", { "center" : f, "radius" : r2 * millimeter, "construction" : true });
        skPoint(sk, "centro1", { "position" : o });
        skPoint(sk, "centro2", { "position" : f });
        skSolve(sk);
        reportFeatureInfo(context, id, "Distância entre centros: " ~ mm(c * millimeter) ~ " mm (" ~ replace(toString(roundToPrecision(c / 25.4, 3)), "\\.", ",") ~ " in)." ~ extra);
    }, { "tipo" : EasyTransmissao.G080, "dentes1" : 20, "dentes2" : 40, "elos" : 80, "angulo" : 0 * degree, "centro" : qNothing() });

// ===== TRELICA =====

// ---------------------------------------------------------------------------
// Treliça de alívio
// ---------------------------------------------------------------------------

export enum EasyPadrao
{
    annotation { "Name" : "Hexagono (colmeia)" }
    HEX,
    annotation { "Name" : "Triangulo" }
    TRIANGULO,
    annotation { "Name" : "Quadrado" }
    QUADRADO,
    annotation { "Name" : "Losango" }
    LOSANGO,
    annotation { "Name" : "Circulo" }
    CIRCULO,
    annotation { "Name" : "Rasgo" }
    RASGO,
    annotation { "Name" : "Isogrid (hexagono e triangulo)" }
    ISOGRID,
    annotation { "Name" : "Chevron" }
    CHEVRON,
    annotation { "Name" : "Cairo (pentagonos)" }
    CAIRO,
    annotation { "Name" : "Onda" }
    ONDA,
    annotation { "Name" : "Teia radial" }
    TEIA,
    annotation { "Name" : "Voronoi (organico)" }
    VORONOI,
    annotation { "Name" : "Ramificado (organico)" }
    RAMIFICADO,
    annotation { "Name" : "Bolsao unico" }
    BOLSAO
}

export enum EasyCanto
{
    annotation { "Name" : "Arredondado" }
    REDONDO,
    annotation { "Name" : "Chanfrado" }
    CHANFRO,
    annotation { "Name" : "Vivo" }
    VIVO
}

export enum EasyGradacao
{
    annotation { "Name" : "Sem gradacao" }
    NENHUMA,
    annotation { "Name" : "Ao longo de X" }
    X,
    annotation { "Name" : "Ao longo de Y" }
    Y,
    annotation { "Name" : "Do centro para fora" }
    RADIAL,
    annotation { "Name" : "Perto de um ponto" }
    ATRATOR
}

const LIM_CELULA = { (millimeter) : [1, 12, 500] } as LengthBoundSpec;
const LIM_PAREDE = { (millimeter) : [0.2, 1.5, 50] } as LengthBoundSpec;
const LIM_BORDA = { (millimeter) : [0, 3, 200] } as LengthBoundSpec;
const LIM_CANTO = { (millimeter) : [0.05, 0.8, 50] } as LengthBoundSpec;
const LIM_FUNDO = { (millimeter) : [0.05, 3, 500] } as LengthBoundSpec;
const LIM_DESLOCA = { (millimeter) : [-500, 0, 500] } as LengthBoundSpec;
const LIM_RAIO_PONTO = { (millimeter) : [0.5, 7, 200] } as LengthBoundSpec;
const LIM_INFLUENCIA = { (millimeter) : [1, 30, 1000] } as LengthBoundSpec;
const LIM_SEMENTE = { (unitless) : [1, 42, 99999] } as IntegerBoundSpec;
const LIM_RELAXA = { (unitless) : [0, 1, 4] } as IntegerBoundSpec;
const LIM_ASPECTO = { (unitless) : [1.1, 2.5, 20] } as RealBoundSpec;
const LIM_DENSIDADE = { (unitless) : [0.2, 1, 5] } as RealBoundSpec;
const LIM_FORCA = { (unitless) : [0, 0.5, 0.95] } as RealBoundSpec;
const LIM_AREA = { (unitless) : [0, 2, 10000] } as RealBoundSpec;
const MAX_CELULAS = 500;
// um tico a mais nas proteções: duas que só se encostassem num ponto dariam erro no Onshape
const SOBRA = 0.007 * millimeter;

function area2(p is array) returns number
{
    var s = 0;
    for (var i = 0; i < size(p); i += 1)
    {
        const q = p[(i + 1) % size(p)];
        s += p[i][0] * q[1] - q[0] * p[i][1];
    }
    return s;
}

function centroide(p is array) returns Vector
{
    var s = 0;
    var c = vector(0, 0);
    for (var i = 0; i < size(p); i += 1)
    {
        const q = p[(i + 1) % size(p)];
        const w = p[i][0] * q[1] - q[0] * p[i][1];
        s += w;
        c += w * (p[i] + q);
    }
    return c / (3 * s);
}

/** Parte do polígono onde n . p <= limite. */
function meioPlano(p is array, n is Vector, limite is number) returns array
{
    var out = [];
    if (p == [])
        return out;
    var antes = p[size(p) - 1];
    var da = antes[0] * n[0] + antes[1] * n[1] - limite;
    for (var q in p)
    {
        const dq = q[0] * n[0] + q[1] * n[1] - limite;
        if ((da <= 1e-9) != (dq <= 1e-9))
            out = append(out, antes + da / (da - dq) * (q - antes));
        if (dq <= 1e-9)
            out = append(out, q);
        antes = q;
        da = dq;
    }
    return out;
}

function semRepetidos(p is array) returns array
{
    var out = [];
    for (var q in p)
        if (out == [] || norm(q - out[size(out) - 1]) > 0.02)
            out = append(out, q);
    while (size(out) > 1 && norm(out[0] - out[size(out) - 1]) <= 0.02)
        out = subArray(out, 0, size(out) - 1);
    return out;
}

/** Encolhe um polígono convexo de d mm em cada lado. */
function encolheConvexo(p is array, d is number) returns array
{
    var out = p;
    for (var i = 0; i < size(p); i += 1)
    {
        const e = p[(i + 1) % size(p)] - p[i];
        if (norm(e) < 1e-9)
            continue;
        const n = vector(e[1], -e[0]) / norm(e); // para fora (polígono anti-horário)
        out = meioPlano(out, n, n[0] * p[i][0] + n[1] * p[i][1] - d);
    }
    out = semRepetidos(out);
    return size(out) < 3 ? [] : out;
}

/** Encolhe movendo cada vértice: para células com lados curvos. */
function encolheCurvo(p is array, d is number) returns array
{
    const n = size(p);
    var out = [];
    for (var i = 0; i < n; i += 1)
    {
        const a = normalize(p[i] - p[(i + n - 1) % n]);
        const b = normalize(p[(i + 1) % n] - p[i]);
        const na = vector(-a[1], a[0]);
        const nb = vector(-b[1], b[0]);
        out = append(out, p[i] + d / max(0.2, 1 + dot(na, nb)) * (na + nb));
    }
    for (var i = 0; i < n; i += 1)
        if (dot(out[(i + 1) % n] - out[i], p[(i + 1) % n] - p[i]) <= 0)
            return [];
    return out;
}

/** Células do padrão, em mm, no sistema da treliça. Cada uma: pts (polígono), curvas (trechos suaves), circulo ou rasgo. */
function celulas(d is map, caixa is array, passo is number) returns array
{
    const x0 = caixa[0];
    const y0 = caixa[1];
    const x1 = caixa[2];
    const y1 = caixa[3];
    const raiz3 = sqrt(3);
    var out = [];
    const cabe = function(n)
        {
            if (n > 4 * MAX_CELULAS)
                throw regenError("São células demais (" ~ round(n) ~ "). Aumente o tamanho da célula.", ["celula"]);
        };
    if (d.padrao == EasyPadrao.BOLSAO)
        return [{ "pts" : [vector(x0, y0), vector(x1, y0), vector(x1, y1), vector(x0, y1)] }];

    if (d.padrao == EasyPadrao.VORONOI || d.padrao == EasyPadrao.RAMIFICADO)
    {
        // sorteio que sempre repete para a mesma semente
        const estado = new box(d.semente * 16807 % 2147483647);
        const sorteia = function(lo, hi)
            {
                estado[] = estado[] * 16807 % 2147483647;
                return lo + (hi - lo) * estado[] / 2147483647;
            };
        for (var i = 0; i < 5; i += 1)
            sorteia(0, 1);
        if (d.padrao == EasyPadrao.RAMIFICADO)
        {
            const alvo = passo * passo * 0.95;
            cabe((x1 - x0) * (y1 - y0) / alvo);
            var fila = [[vector(x0, y0), vector(x1, y0), vector(x1, y1), vector(x0, y1)]];
            var k = 0;
            while (k < size(fila))
            {
                const p = fila[k];
                k += 1;
                const c = centroide(p);
                const ar = area2(p) / 2;
                var sxx = 0;
                var syy = 0;
                var sxy = 0;
                for (var q in p)
                {
                    const v = q - c;
                    sxx += v[0] * v[0];
                    syy += v[1] * v[1];
                    sxy += v[0] * v[1];
                }
                const t = 0.5 * atan2(2 * sxy, sxx - syy + 1e-12);
                var e = vector(cos(t), sin(t));
                const faixa = function(dir)
                    {
                        var lo = inf;
                        var hi = -inf;
                        for (var q in p)
                        {
                            const w = dot(q - c, dir);
                            lo = min(lo, w);
                            hi = max(hi, w);
                        }
                        return [lo, hi];
                    };
                var f = faixa(e);
                const g = faixa(vector(-e[1], e[0]));
                if (g[1] - g[0] > f[1] - f[0])
                {
                    e = vector(-e[1], e[0]);
                    f = g;
                }
                const comp = f[1] - f[0];
                if ((ar <= alvo && comp <= passo * 1.45) || comp < passo * 0.93 || size(fila) > 6 * MAX_CELULAS)
                {
                    out = append(out, { "pts" : p });
                    continue;
                }
                const corte = f[0] + sorteia(0.36, 0.64) * comp;
                const tremor = sorteia(-24, 24) * degree;
                const n = vector(e[0] * cos(tremor) - e[1] * sin(tremor), e[0] * sin(tremor) + e[1] * cos(tremor));
                const lim = dot(c + corte * e, n);
                const a = meioPlano(p, n, lim);
                const b = meioPlano(p, -n, -lim);
                if (size(a) >= 3 && size(b) >= 3 && area2(a) / 2 > alvo * 0.12 && area2(b) / 2 > alvo * 0.12)
                    fila = append(append(fila, a), b);
                else
                    out = append(out, { "pts" : p });
            }
            return out;
        }
        // voronoi: pontos numa grade tremida; só os vizinhos próximos limitam cada célula
        const nx = ceil((x1 - x0) / passo) + 2;
        const ny = ceil((y1 - y0) / passo) + 2;
        cabe(nx * ny);
        var s = [];
        for (var i = 0; i < nx; i += 1)
        {
            var linha = [];
            for (var j = 0; j < ny; j += 1)
                linha = append(linha, vector(x0 + (i - 0.5 + sorteia(-0.42, 0.42)) * passo, y0 + (j - 0.5 + sorteia(-0.42, 0.42)) * passo));
            s = append(s, linha);
        }
        for (var volta = 0; volta <= d.relaxa; volta += 1)
        {
            out = [];
            var novo = s;
            for (var i = 0; i < nx; i += 1)
                for (var j = 0; j < ny; j += 1)
                {
                    const c = s[i][j];
                    var p = [vector(x0 - passo, y0 - passo), vector(x1 + passo, y0 - passo), vector(x1 + passo, y1 + passo), vector(x0 - passo, y1 + passo)];
                    for (var u = max(0, i - 2); u <= min(nx - 1, i + 2); u += 1)
                        for (var w = max(0, j - 2); w <= min(ny - 1, j + 2); w += 1)
                            if (u != i || w != j)
                            {
                                const o = s[u][w];
                                p = meioPlano(p, o - c, (dot(o, o) - dot(c, c)) / 2);
                            }
                    if (size(p) >= 3)
                    {
                        novo[i][j] = centroide(p);
                        out = append(out, { "pts" : p });
                    }
                }
            s = novo;
        }
        return out;
    }

    if (d.padrao == EasyPadrao.TEIA)
    {
        const dr = passo * 0.85;
        const rMax = norm(vector(max(abs(x0), abs(x1)), max(abs(y0), abs(y1))));
        cabe(3 * (rMax / passo) ^ 2);
        var r = dr * 0.6;
        out = [{ "circulo" : vector(0, 0), "raio" : r }];
        var setores = 6;
        while (r < rMax)
        {
            const meio = r + dr / 2;
            while (setores * 2 <= max(6, 2 * PI * meio / (passo * 1.1)) * 1.35)
                setores *= 2;
            const N = 6;
            for (var i = 0; i < setores; i += 1)
            {
                var pts = [];
                for (var k = 0; k <= N; k += 1)
                {
                    const t = 360 * degree * (i + k / N) / setores;
                    pts = append(pts, (r + dr) * vector(cos(t), sin(t)));
                }
                for (var k = N; k >= 0; k -= 1)
                {
                    const t = 360 * degree * (i + k / N) / setores;
                    pts = append(pts, r * vector(cos(t), sin(t)));
                }
                out = append(out, { "pts" : pts, "curvas" : [[0, N], [N + 1, 2 * N + 1]] });
            }
            r += dr;
        }
        return out;
    }

    var px = passo;
    var py = passo;
    if (d.padrao == EasyPadrao.HEX || d.padrao == EasyPadrao.CIRCULO || d.padrao == EasyPadrao.TRIANGULO || d.padrao == EasyPadrao.ISOGRID)
        py = passo * raiz3 / 2;
    else if (d.padrao == EasyPadrao.RASGO)
        px = passo * d.aspecto;
    else if (d.padrao == EasyPadrao.CHEVRON)
        py = passo * 0.55;
    else if (d.padrao == EasyPadrao.ONDA)
        py = passo * 0.65;
    else if (d.padrao == EasyPadrao.CAIRO)
    {
        px = passo * 0.72;
        py = px;
    }
    const i0 = floor(x0 / px) - 2;
    const i1 = ceil(x1 / px) + 2;
    const j0 = floor(y0 / py) - 2;
    const j1 = ceil(y1 / py) + 2;
    cabe((i1 - i0 + 1) * (j1 - j0 + 1));
    for (var j = j0; j <= j1; j += 1)
        for (var i = i0; i <= i1; i += 1)
        {
            const impar = j % 2 != 0;
            const alterna = impar && (d.padrao == EasyPadrao.HEX || d.padrao == EasyPadrao.CIRCULO || d.padrao == EasyPadrao.TRIANGULO || d.padrao == EasyPadrao.ISOGRID);
            const o = vector(i * px + (alterna ? passo / 2 : 0), j * py);
            const pol = function(lista)
                { return { "pts" : mapArray(lista, function(q) { return o + passo * vector(q[0], q[1]); }) }; };
            if (d.padrao == EasyPadrao.HEX || d.padrao == EasyPadrao.ISOGRID)
            {
                const iso = d.padrao == EasyPadrao.ISOGRID;
                var pts = [];
                for (var k = 0; k < 6; k += 1)
                    pts = append(pts, o + (iso ? passo / 2 : passo / raiz3) * vector(cos((iso ? 0 : 30) * degree + 60 * k * degree), sin((iso ? 0 : 30) * degree + 60 * k * degree)));
                out = append(out, { "pts" : pts });
                if (iso)
                {
                    // dois triângulos fecham o espaço entre os hexágonos
                    const h = raiz3 / 4;
                    out = append(out, pol([[0.5, 0], [0.75, h], [0.25, h]]));
                    out = append(out, pol([[0.5, 0], [0.25, -h], [0.75, -h]]));
                }
            }
            else if (d.padrao == EasyPadrao.TRIANGULO)
            {
                const h = raiz3 / 2;
                out = append(out, pol([[0, 0], [1, 0], [0.5, h]]));
                out = append(out, pol([[1, 0], [1.5, h], [0.5, h]]));
            }
            else if (d.padrao == EasyPadrao.CIRCULO)
                out = append(out, { "circulo" : o, "raio" : passo / 2 });
            else if (d.padrao == EasyPadrao.RASGO)
                out = append(out, { "rasgo" : [o - vector((d.aspecto - 1) * passo / 2, 0), o + vector((d.aspecto - 1) * passo / 2, 0)], "raio" : passo / 2 });
            else if (d.padrao == EasyPadrao.CHEVRON)
            {
                out = append(out, pol([[-0.5, 0], [0, 0.28], [0, 0.83], [-0.5, 0.55]]));
                out = append(out, pol([[0, 0.28], [0.5, 0], [0.5, 0.55], [0, 0.83]]));
            }
            else if (d.padrao == EasyPadrao.CAIRO)
            {
                if ((i + j) % 2 != 0)
                    continue;
                const w = 0.5 * (raiz3 - 1);
                for (var lista in [[[-w, 0], [w, 0], [0.5, 0.5], [0, 1 - w], [-0.5, 0.5]], [[w, 0], [-w, 0], [-0.5, -0.5], [0, w - 1], [0.5, -0.5]],
                            [[1, w], [0.5, 0.5], [w, 0], [0.5, -0.5], [1, -w]], [[1, -w], [1.5, -0.5], [2 - w, 0], [1.5, 0.5], [1, w]]])
                    out = append(out, { "pts" : mapArray(lista, function(q) { return o + px * vector(q[0], q[1]); }) });
            }
            else if (d.padrao == EasyPadrao.ONDA)
            {
                const N = 12;
                const sinal = impar ? -1 : 1;
                const xi = o[0] + (impar ? passo / 2 : 0);
                const onda = function(x) { return 0.22 * py * cos(2 * PI * x / passo * radian); };
                var pts = [];
                for (var k = 0; k <= N; k += 1)
                    pts = append(pts, vector(xi + k * passo / N, o[1] + sinal * onda(xi + k * passo / N)));
                for (var k = N; k >= 0; k -= 1)
                    pts = append(pts, vector(xi + k * passo / N, o[1] + py - sinal * onda(xi + k * passo / N)));
                out = append(out, { "pts" : pts, "curvas" : [[0, N], [N + 1, 2 * N + 1]] });
            }
            else
                out = append(out, pol([[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]));
        }
    return out;
}

/** Desenha a célula já encolhida. leva(ponto) passa do sistema da treliça para o esboço. Devolve false se ela sumiu. */
function desenhaCelula(sk is Sketch, nome is string, c is map, d is number, escala is number, leva is function) returns boolean
{
    if (c.circulo != undefined)
    {
        const r = (c.raio - d) * escala;
        if (r < 0.1)
            return false;
        skCircle(sk, nome, { "center" : leva(c.circulo), "radius" : r * millimeter });
        return true;
    }
    if (c.rasgo != undefined)
    {
        const r = (c.raio - d) * escala;
        if (r < 0.1)
            return false;
        const meio = (c.rasgo[0] + c.rasgo[1]) / 2;
        const a = meio + escala * (c.rasgo[0] - meio);
        const b = meio + escala * (c.rasgo[1] - meio);
        const v = vector(0, r);
        const u = vector(r, 0);
        skLineSegment(sk, nome ~ "a", { "start" : leva(a - v), "end" : leva(b - v) });
        skArc(sk, nome ~ "b", { "start" : leva(b - v), "mid" : leva(b + u), "end" : leva(b + v) });
        skLineSegment(sk, nome ~ "c", { "start" : leva(b + v), "end" : leva(a + v) });
        skArc(sk, nome ~ "d", { "start" : leva(a + v), "mid" : leva(a - u), "end" : leva(a - v) });
        return true;
    }
    var p = c.pts;
    if (area2(p) < 0)
        p = reverse(p);
    p = c.curvas == undefined ? encolheConvexo(p, d) : encolheCurvo(p, d);
    if (p == [] || area2(p) < 0.2)
        return false;
    const g = centroide(p);
    p = mapArray(p, function(q) { return leva(g + escala * (q - g)); });
    const n = size(p);
    if (c.curvas == undefined)
    {
        for (var i = 0; i < n; i += 1)
            skLineSegment(sk, nome ~ "l" ~ i, { "start" : p[i], "end" : p[(i + 1) % n] });
        return true;
    }
    for (var i = 0; i < size(c.curvas); i += 1)
    {
        const f = c.curvas[i];
        skFitSpline(sk, nome ~ "s" ~ i, { "points" : subArray(p, f[0], f[1] + 1) });
        const prox = c.curvas[(i + 1) % size(c.curvas)][0];
        skLineSegment(sk, nome ~ "l" ~ i, { "start" : p[f[1]], "end" : p[prox] });
    }
    return true;
}

/** Separa faces em grupos que se tocam (cada contorno da peça vira um grupo). */
function grupos(context is Context, faces is Query) returns array
{
    var falta = evaluateQuery(context, faces);
    var out = [];
    while (falta != [])
    {
        var g = falta[0];
        var n = 1;
        while (true)
        {
            g = qUnion(evaluateQuery(context, qUnion([g, qIntersection([qAdjacent(g, AdjacencyType.EDGE, EntityType.FACE), faces])])));
            const agora = size(evaluateQuery(context, g));
            if (agora == n)
                break;
            n = agora;
        }
        out = append(out, g);
        falta = evaluateQuery(context, qSubtraction(qUnion(falta), g));
    }
    return out;
}

annotation { "Feature Type Name" : "Trelica de Alivio (EasyCad)",
        "Feature Type Description" : "Recorta uma face plana para deixar a peca mais leve, protegendo a borda e os furos. Robotech FTC 26914." }
export const trelicaDeAlivio = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Face plana", "Filter" : EntityType.FACE && GeometryType.PLANE && BodyType.SOLID && ModifiableEntityOnly.YES, "MaxNumberOfPicks" : 1 }
        definition.face is Query;
        annotation { "Name" : "Padrao" }
        definition.padrao is EasyPadrao;
        if (definition.padrao != EasyPadrao.BOLSAO)
        {
            annotation { "Name" : "Tamanho da celula" }
            isLength(definition.celula, LIM_CELULA);
        }
        annotation { "Name" : "Parede entre os recortes" }
        isLength(definition.parede, LIM_PAREDE);
        annotation { "Name" : "Largura da borda" }
        isLength(definition.borda, LIM_BORDA);
        annotation { "Name" : "Proteger furos existentes", "Default" : true }
        definition.protegeFuros is boolean;
        if (definition.protegeFuros)
        {
            annotation { "Name" : "Parede em volta dos furos" }
            isLength(definition.margemFuro, LIM_BORDA);
        }
        annotation { "Name" : "Cantos" }
        definition.canto is EasyCanto;
        if (definition.canto != EasyCanto.VIVO)
        {
            annotation { "Name" : "Raio ou chanfro" }
            isLength(definition.raio, LIM_CANTO);
        }
        annotation { "Name" : "Atravessar a peca", "Default" : true }
        definition.passante is boolean;
        if (!definition.passante)
        {
            annotation { "Name" : "Profundidade" }
            isLength(definition.fundo, LIM_FUNDO);
        }
        if (definition.padrao == EasyPadrao.RASGO)
        {
            annotation { "Name" : "Proporcao do rasgo" }
            isReal(definition.aspecto, LIM_ASPECTO);
        }
        if (definition.padrao == EasyPadrao.VORONOI || definition.padrao == EasyPadrao.RAMIFICADO)
        {
            annotation { "Name" : "Semente (muda o desenho)" }
            isInteger(definition.semente, LIM_SEMENTE);
        }
        if (definition.padrao == EasyPadrao.VORONOI)
        {
            annotation { "Name" : "Suavizacao" }
            isInteger(definition.relaxa, LIM_RELAXA);
        }

        annotation { "Group Name" : "Posicao do desenho", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Rotacao" }
            isAngle(definition.rotacao, ANGLE_360_ZERO_DEFAULT_BOUNDS);
            annotation { "Name" : "Deslocar em X" }
            isLength(definition.dx, LIM_DESLOCA);
            annotation { "Name" : "Deslocar em Y" }
            isLength(definition.dy, LIM_DESLOCA);
            annotation { "Name" : "Cortar celulas parciais na borda", "Default" : true }
            definition.parcial is boolean;
        }
        annotation { "Group Name" : "Proteger e reforcar", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Regioes protegidas", "Filter" : (EntityType.FACE && GeometryType.PLANE) || (EntityType.FACE && SketchObject.YES),
                        "Description" : "Faces ou regioes de esboco no mesmo plano da face" }
            definition.regioes is Query;
            annotation { "Name" : "Margem das regioes" }
            isLength(definition.margemRegiao, LIM_BORDA);
            annotation { "Name" : "Vigas (linhas ou arestas)", "Filter" : EntityType.EDGE,
                        "Description" : "Mantem material ao longo destas linhas" }
            definition.vigas is Query;
            annotation { "Name" : "Largura das vigas" }
            isLength(definition.larguraViga, LIM_BORDA);
            annotation { "Name" : "Pontos protegidos", "Filter" : EntityType.VERTEX }
            definition.pontos is Query;
            annotation { "Name" : "Raio em volta dos pontos" }
            isLength(definition.raioPonto, LIM_RAIO_PONTO);
        }
        annotation { "Group Name" : "Gradacao e densidade", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Densidade (1 = normal)" }
            isReal(definition.densidade, LIM_DENSIDADE);
            annotation { "Name" : "Gradacao dos furos" }
            definition.gradacao is EasyGradacao;
            if (definition.gradacao != EasyGradacao.NENHUMA)
            {
                annotation { "Name" : "Intensidade (0 a 0,95)" }
                isReal(definition.forca, LIM_FORCA);
            }
            if (definition.gradacao == EasyGradacao.ATRATOR)
            {
                annotation { "Name" : "Ponto da gradacao", "Filter" : EntityType.VERTEX, "MaxNumberOfPicks" : 1 }
                definition.atrator is Query;
                annotation { "Name" : "Raio de influencia" }
                isLength(definition.influencia, LIM_INFLUENCIA);
            }
            annotation { "Name" : "Menor recorte (mm2)" }
            isReal(definition.areaMinima, LIM_AREA);
        }
    }
    {
        if (isQueryEmpty(context, definition.face))
            throw regenError("Escolha uma face plana.", ["face"]);
        const passo = definition.celula / millimeter / sqrt(definition.densidade);
        const parede = definition.parede / millimeter;
        if (definition.padrao != EasyPadrao.BOLSAO && parede >= passo * 0.9)
            throw regenError("A parede precisa ser menor que a célula.", ["parede", "celula"]);
        const dono = qOwnerBody(definition.face);
        const P = evPlane(context, { "face" : definition.face });
        const cs = planeToCSys(P);
        const entra = -P.normal;
        const caixa = evBox3d(context, { "topology" : definition.face, "tight" : true, "cSys" : cs });
        const fundoPeca = evBox3d(context, { "topology" : dono, "tight" : true, "cSys" : cs }).minCorner[2];
        const fundo = definition.passante ? -fundoPeca + 0.1 * millimeter : definition.fundo;
        const extruda = function(sub, entidades)
            {
                opExtrude(context, sub, { "entities" : entidades, "direction" : entra, "endBound" : BoundingType.BLIND, "endDepth" : fundo });
            };

        // 1. área livre: a face extrudada menos a borda, a volta dos furos e tudo o que for protegido
        extruda(id + "livre", definition.face);
        const livre = qCreatedBy(id + "livre", EntityType.BODY);
        var guarda = [];
        const engrossa = function(sub, faces, normal, contra)
            {
                // tenta o contorno inteiro; se falhar, face por face
                try silent
                {
                    opThicken(context, sub, { "entities" : faces, "thickness1" : normal, "thickness2" : contra });
                    return [qCreatedBy(sub, EntityType.BODY)];
                }
                var out = [];
                const lista = evaluateQuery(context, faces);
                for (var i = 0; i < size(lista); i += 1)
                {
                    const cada = sub + ("face" ~ i);
                    opThicken(context, cada, { "entities" : lista[i], "thickness1" : normal, "thickness2" : contra });
                    out = append(out, qCreatedBy(cada, EntityType.BODY));
                }
                return out;
            };
        const contornos = grupos(context, qNonCapEntity(id + "livre", EntityType.FACE));
        var maior = 0;
        var tamanho = -1 * millimeter;
        for (var i = 0; i < size(contornos); i += 1)
        {
            const b = evBox3d(context, { "topology" : contornos[i], "tight" : true, "cSys" : cs });
            const t = norm(b.maxCorner - b.minCorner);
            if (t > tamanho)
            {
                tamanho = t;
                maior = i;
            }
        }
        for (var i = 0; i < size(contornos); i += 1)
        {
            const margem = i == maior ? definition.borda : (definition.protegeFuros && definition.margemFuro > 0 * millimeter ? definition.margemFuro + SOBRA : 0 * millimeter);
            if (margem > 0.001 * millimeter)
                guarda = concatenateArrays([guarda, engrossa(id + ("volta" ~ i), contornos[i], 0 * millimeter, margem)]);
        }
        if (!isQueryEmpty(context, definition.regioes))
        {
            extruda(id + "regioes", definition.regioes);
            guarda = append(guarda, qCreatedBy(id + "regioes", EntityType.BODY));
            if (definition.margemRegiao > 0.001 * millimeter)
            {
                const lados = grupos(context, qNonCapEntity(id + "regioes", EntityType.FACE));
                for (var i = 0; i < size(lados); i += 1)
                    guarda = concatenateArrays([guarda, engrossa(id + ("margem" ~ i), lados[i], definition.margemRegiao + SOBRA, 0 * millimeter)]);
            }
        }
        if (!isQueryEmpty(context, definition.vigas) && definition.larguraViga > 0.001 * millimeter)
        {
            const linhas = evaluateQuery(context, definition.vigas);
            for (var i = 0; i < size(linhas); i += 1)
            {
                extruda(id + ("viga" ~ i), linhas[i]);
                guarda = concatenateArrays([guarda, engrossa(id + ("vigaLarga" ~ i), qCreatedBy(id + ("viga" ~ i), EntityType.FACE), definition.larguraViga / 2, definition.larguraViga / 2)]);
                opDeleteBodies(context, id + ("vigaFora" ~ i), { "entities" : qCreatedBy(id + ("viga" ~ i), EntityType.BODY) });
            }
        }
        const pontos = evaluateQuery(context, definition.pontos);
        for (var i = 0; i < size(pontos); i += 1)
        {
            const o = project(P, evVertexPoint(context, { "vertex" : pontos[i] }));
            fCylinder(context, id + ("ponto" ~ i), { "bottomCenter" : o + fundo * entra, "topCenter" : o, "radius" : definition.raioPonto + SOBRA });
            guarda = append(guarda, qCreatedBy(id + ("ponto" ~ i), EntityType.BODY));
        }
        if (guarda != [])
            opBoolean(context, id + "reserva", { "operationType" : BooleanOperationType.SUBTRACTION, "tools" : qUnion(guarda), "targets" : livre });
        if (isQueryEmpty(context, livre))
            throw regenError("Não sobrou área para recortar. Diminua a borda ou as margens.", ["borda"]);

        // 2. células do padrão
        const meio = vector((caixa.minCorner[0] + caixa.maxCorner[0]) / 2, (caixa.minCorner[1] + caixa.maxCorner[1]) / 2);
        const origem = meio + vector(definition.dx, definition.dy);
        const co = cos(definition.rotacao + (definition.padrao == EasyPadrao.LOSANGO ? 45 * degree : 0 * degree));
        const se = sin(definition.rotacao + (definition.padrao == EasyPadrao.LOSANGO ? 45 * degree : 0 * degree));
        const leva = function(p) { return origem + vector(p[0] * co - p[1] * se, p[0] * se + p[1] * co) * millimeter; };
        var lim = [inf, inf, -inf, -inf];
        for (var x in [caixa.minCorner[0], caixa.maxCorner[0]])
            for (var y in [caixa.minCorner[1], caixa.maxCorner[1]])
            {
                const v = (vector(x, y) - origem) / millimeter;
                const w = vector(v[0] * co + v[1] * se, -v[0] * se + v[1] * co);
                lim = [min(lim[0], w[0]), min(lim[1], w[1]), max(lim[2], w[0]), max(lim[3], w[1])];
            }
        const lista = celulas(definition, lim, passo);
        const encolhe = definition.padrao == EasyPadrao.BOLSAO ? 0 : parede / 2;
        const metade = (vector(caixa.maxCorner[0], caixa.maxCorner[1]) - vector(caixa.minCorner[0], caixa.minCorner[1])) / 2;
        var alvo;
        if (definition.gradacao == EasyGradacao.ATRATOR)
        {
            if (isQueryEmpty(context, definition.atrator))
                throw regenError("Escolha o ponto da gradação.", ["atrator"]);
            const w = fromWorld(cs) * evVertexPoint(context, { "vertex" : definition.atrator });
            alvo = vector(w[0], w[1]);
        }
        const abertura = function(p)
            {
                var v = 1;
                if (definition.gradacao == EasyGradacao.X)
                    v = (p[0] - caixa.minCorner[0]) / (2 * metade[0]);
                else if (definition.gradacao == EasyGradacao.Y)
                    v = (p[1] - caixa.minCorner[1]) / (2 * metade[1]);
                else if (definition.gradacao == EasyGradacao.RADIAL)
                    v = norm(p - meio) / norm(metade);
                else if (definition.gradacao == EasyGradacao.ATRATOR)
                    v = norm(p - alvo) / definition.influencia;
                else
                    return 1;
                return 1 - definition.forca * (1 - max(0, min(1, v)));
            };
        const sk = newSketchOnPlane(context, id + "celulas", { "sketchPlane" : P });
        var quantas = 0;
        for (var i = 0; i < size(lista); i += 1)
        {
            const c = lista[i];
            const centro = c.pts != undefined ? centroide(c.pts) : (c.circulo != undefined ? c.circulo : (c.rasgo[0] + c.rasgo[1]) / 2);
            var alcance = c.raio == undefined ? 0 : c.raio * (c.rasgo == undefined ? 1 : definition.aspecto);
            if (c.pts != undefined)
                for (var q in c.pts)
                    alcance = max(alcance, norm(q - centro));
            const p = leva(centro) - meio;
            // fora da face: nem desenha
            if (abs(p[0]) > metade[0] + alcance * millimeter || abs(p[1]) > metade[1] + alcance * millimeter)
                continue;
            if (desenhaCelula(sk, "c" ~ i, c, encolhe, abertura(leva(centro)), leva))
                quantas += 1;
        }
        if (quantas == 0)
            throw regenError("Nenhum recorte coube. Aumente a célula ou diminua a parede.", ["celula", "parede"]);
        if (quantas > MAX_CELULAS)
            throw regenError("São células demais (" ~ quantas ~ "). O máximo é " ~ MAX_CELULAS ~ ": aumente o tamanho da célula.", ["celula"]);
        skSolve(sk);
        extruda(id + "corte", qSketchRegion(id + "celulas"));
        const cortes = qCreatedBy(id + "corte", EntityType.BODY);
        const medida = function(b) { return [evApproximateCentroid(context, { "entities" : b }), evVolume(context, { "entities" : b })]; };
        var inteiras = [];
        if (!definition.parcial)
            inteiras = mapArray(evaluateQuery(context, cortes), medida);

        // 3. só o que cai na área livre
        opBoolean(context, id + "recorta", { "operationType" : BooleanOperationType.SUBTRACT_COMPLEMENT, "tools" : livre, "targets" : cortes });
        const minimo = definition.areaMinima * millimeter ^ 2 * fundo;
        var fora = [];
        for (var b in evaluateQuery(context, cortes))
        {
            const v = medida(b);
            var fica = v[1] > minimo;
            if (fica && !definition.parcial)
            {
                fica = false;
                for (var t in inteiras)
                    if (abs(t[1] - v[1]) < 1e-3 * t[1] && norm(t[0] - v[0]) < 0.01 * millimeter)
                        fica = true;
            }
            if (!fica)
                fora = append(fora, b);
        }
        if (fora != [])
            opDeleteBodies(context, id + "pequenos", { "entities" : qUnion(fora) });
        if (isQueryEmpty(context, cortes))
            throw regenError("Nenhum recorte coube. Aumente a célula ou diminua a borda.", ["celula", "borda"]);

        // 4. anel solto dentro de um recorte: liga com uma viga reta (horizontal ou vertical) do centro até o lado mais perto
        if (size(contornos) > 1 || guarda != [])
        {
            const lados = evaluateQuery(context, cortes);
            for (var i = 0; i < size(lados); i += 1)
            {
                const gs = grupos(context, qSubtraction(qOwnedByBody(lados[i], EntityType.FACE), qParallelPlanes(qOwnedByBody(lados[i], EntityType.FACE), P)));
                if (size(gs) < 2)
                    continue;
                const caixas = mapArray(gs, function(g) { return evBox3d(context, { "topology" : g, "tight" : true, "cSys" : cs }); });
                var fora1 = 0;
                for (var k = 1; k < size(gs); k += 1)
                    if (norm(caixas[k].maxCorner - caixas[k].minCorner) > norm(caixas[fora1].maxCorner - caixas[fora1].minCorner))
                        fora1 = k;
                var vigas = [];
                for (var k = 0; k < size(gs); k += 1)
                {
                    if (k == fora1)
                        continue;
                    const c3 = (caixas[k].maxCorner + caixas[k].minCorner) / 2;
                    const c = vector(c3[0], c3[1]);
                    const deLado = P.origin + c[0] * P.x + c[1] * yAxis(P) + fundo / 2 * entra;
                    var melhor = inf * meter;
                    var rumo = vector(1, 0);
                    for (var r in [vector(1, 0), vector(-1, 0), vector(0, 1), vector(0, -1)])
                    {
                        const toques = evRaycast(context, { "entities" : lados[i], "ray" : line(deLado, r[0] * P.x + r[1] * yAxis(P)), "closest" : false });
                        if (size(toques) >= 2 && toques[1].distance < melhor)
                        {
                            melhor = toques[1].distance;
                            rumo = r;
                        }
                    }
                    if (melhor > 100 * meter)
                        continue;
                    const lado = vector(-rumo[1], rumo[0]) * definition.parede / 2;
                    const fim = c + rumo * (melhor + 0.5 * millimeter);
                    const vid = id + ("liga" ~ i ~ "_" ~ k);
                    const sv = newSketchOnPlane(context, vid + "esboco", { "sketchPlane" : P });
                    skLineSegment(sv, "a", { "start" : c + lado, "end" : fim + lado });
                    skLineSegment(sv, "b", { "start" : fim + lado, "end" : fim - lado });
                    skLineSegment(sv, "c", { "start" : fim - lado, "end" : c - lado });
                    skLineSegment(sv, "d", { "start" : c - lado, "end" : c + lado });
                    skSolve(sv);
                    extruda(vid + "corpo", qSketchRegion(vid + "esboco"));
                    opDeleteBodies(context, vid + "limpa", { "entities" : qCreatedBy(vid + "esboco", EntityType.BODY) });
                    vigas = append(vigas, qCreatedBy(vid + "corpo", EntityType.BODY));
                }
                if (vigas != [])
                    opBoolean(context, id + ("ligado" ~ i), { "operationType" : BooleanOperationType.SUBTRACTION, "tools" : qUnion(vigas), "targets" : lados[i] });
            }
        }

        // 5. cantos: tenta tudo de uma vez; se um falhar, recorte por recorte
        var vivos = 0;
        if (definition.canto != EasyCanto.VIVO)
        {
            const arestas = function(q)
                {
                    return qUnion(filter(evaluateQuery(context, qParallelEdges(qOwnedByBody(q, EntityType.EDGE), P.normal)), function(e)
                                { return evEdgeConvexity(context, { "edge" : e }) != EdgeConvexityType.SMOOTH; }));
                };
            const quebra = function(sub, q, r)
                {
                    if (isQueryEmpty(context, q))
                        return true;
                    try silent
                    {
                        if (definition.canto == EasyCanto.REDONDO)
                            opFillet(context, sub, { "entities" : q, "radius" : r });
                        else
                            opChamfer(context, sub, { "entities" : q, "chamferType" : ChamferType.EQUAL_OFFSETS, "width" : r });
                        return true;
                    }
                    return false;
                };
            if (!quebra(id + "cantos", arestas(cortes), definition.raio))
            {
                const cada = evaluateQuery(context, cortes);
                for (var i = 0; i < size(cada); i += 1)
                {
                    var ok = false;
                    for (var t = 0; t < 3 && !ok; t += 1)
                        ok = quebra(id + ("canto" ~ i ~ "_" ~ t), arestas(cada[i]), definition.raio / 2 ^ t);
                    if (!ok)
                        vivos += 1;
                }
            }
        }

        // 6. recorta a peça
        const antes = evVolume(context, { "entities" : dono });
        opBoolean(context, id + "alivia", { "operationType" : BooleanOperationType.SUBTRACTION, "tools" : cortes, "targets" : dono });
        opDeleteBodies(context, id + "limpa", { "entities" : qUnion([qCreatedBy(id + "celulas", EntityType.BODY), livre]) });
        const depois = evVolume(context, { "entities" : dono });
        reportFeatureInfo(context, id, "Peça " ~ replace(toString(roundToPrecision(100 * (1 - depois / antes), 1)), "\\.", ",") ~ "% mais leve." ~
                (vivos > 0 ? " Em " ~ vivos ~ " recortes pequenos o canto ficou vivo." : ""));
    }, { "face" : qNothing(), "padrao" : EasyPadrao.HEX, "celula" : 12 * millimeter, "parede" : 1.5 * millimeter, "borda" : 3 * millimeter, "protegeFuros" : true,
        "margemFuro" : 3 * millimeter, "canto" : EasyCanto.REDONDO, "raio" : 0.8 * millimeter, "passante" : true, "fundo" : 3 * millimeter, "aspecto" : 2.5, "semente" : 42,
        "relaxa" : 1, "rotacao" : 0 * degree, "dx" : 0 * millimeter, "dy" : 0 * millimeter, "parcial" : true, "regioes" : qNothing(), "margemRegiao" : 3 * millimeter,
        "vigas" : qNothing(), "larguraViga" : 3 * millimeter, "pontos" : qNothing(), "raioPonto" : 7 * millimeter, "densidade" : 1, "gradacao" : EasyGradacao.NENHUMA,
        "forca" : 0.5, "atrator" : qNothing(), "influencia" : 30 * millimeter, "areaMinima" : 2 });
