// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Lê o que está selecionado na peça antes de abrir a janela.
using System;
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;

namespace EasyCad
{
    public class Selecao
    {
        /// <summary>Onde criar uma peça nova dentro da peça aberta.</summary>
        public Lugar Lugar;
        /// <summary>Primeira face plana selecionada, com o que proteger. null se nenhuma.</summary>
        public FaceLida Face;
        public Lugar LugarDaFace;
        public string Resumo = "";

        const double Tol = 0.002;

        public Selecao(IModelDoc2 doc)
        {
            var sel = (ISelectionMgr)(object)doc.SelectionManager;
            var itens = new List<KeyValuePair<int, object>>();
            for (int i = 1; i <= sel.GetSelectedObjectCount2(-1); i++) itens.Add(new KeyValuePair<int, object>(sel.GetSelectedObjectType3(i, -1), (object)sel.GetSelectedObject6(i, -1)));

            var planas = itens.Where(k => k.Key == Sw.SelFace).Select(k => (IFace2)k.Value).Where(EhPlana).ToList();
            var pontos = itens.Select(LePonto).Where(p => p != null).Select(p => p.Value).ToList();
            var plano = itens.Where(k => k.Key == Sw.SelPlano).Select(k => k.Value as IFeature).FirstOrDefault(f => f != null);

            P3 o = new P3(0, 0, 0), n = new P3(0, 0, 1);
            object bas = null;
            if (planas.Count > 0) { LeFace(planas[0], out o, out n); bas = planas[0]; }
            else if (plano != null && Desenhista.LePlano(plano, out o, out n)) bas = plano;
            // centro: o primeiro ponto selecionado, ou a origem da peça, sempre em cima do plano
            P3 centro = pontos.Count > 0 ? pontos[0] : new P3(0, 0, 0);
            if (bas == null) { o = new P3(0, 0, 0); n = new P3(0, 0, 1); }
            Lugar = new Lugar { Base = bas, Plano = Sw.QuadroDe(centro - P3.Dot(centro - o, n) * n, n) };

            if (planas.Count == 0) return;
            LeFace(planas[0], out o, out n);
            // o sistema da treliça fica preso à origem da peça, para não mudar quando a face muda
            var q = Sw.QuadroDe(P3.Dot(o, n) * n, n);
            Func<P3, P2> leva = p => new P2(P3.Dot(p - q.O, q.X), P3.Dot(p - q.O, q.Y));
            LugarDaFace = new Lugar { Base = planas[0], Plano = q };
            Face = new FaceLida { Plano = q };
            var c = Contornos(planas[0], leva);
            if (c.Count == 0) throw new ErroEasyCad("Não consegui ler o contorno da face.");
            Face.Fora = c[0];
            Face.Furos = c.Skip(1).ToList();
            foreach (var f in planas.Skip(1))
            {
                P3 o2, n2;
                LeFace(f, out o2, out n2);
                if (Math.Abs(P3.Dot(n, n2)) < 0.999) continue; // de lado não cobre nada da face
                var r = Contornos(f, leva);
                if (r.Count > 0) Face.Regioes.Add(r);
            }
            foreach (var k in itens)
            {
                List<P3> linha = null;
                if (k.Key == Sw.SelAresta) linha = Amostra((IEdge)k.Value);
                else if (k.Key == Sw.SelTraco || k.Key == Sw.SelTracoFora) linha = Amostra((ISketchSegment)k.Value);
                if (linha != null && linha.Count > 1) Face.Vigas.Add(linha.Select(leva).ToList());
            }
            Face.Pontos.AddRange(pontos.Select(leva));
            Resumo = "Protegendo: " + Face.Furos.Count + " furos";
            if (Face.Regioes.Count > 0) Resumo += ", " + Face.Regioes.Count + " faces";
            if (Face.Vigas.Count > 0) Resumo += ", " + Face.Vigas.Count + " vigas";
            if (Face.Pontos.Count > 0) Resumo += ", " + Face.Pontos.Count + " pontos";
        }

        static bool EhPlana(IFace2 f) { return ((ISurface)(object)f.GetSurface()).IsPlane(); }

        /// <summary>Ponto e normal para fora de uma face plana.</summary>
        static void LeFace(IFace2 f, out P3 o, out P3 n)
        {
            var p = Sw.Numeros((object)((ISurface)(object)f.GetSurface()).PlaneParams); // normal da superfície e um ponto
            var v = Sw.Numeros((object)f.Normal);
            n = new P3(v[0], v[1], v[2]).Unit();
            o = Sw.Mm(p, 3);
        }

        static P3? LePonto(KeyValuePair<int, object> k)
        {
            if (k.Key == Sw.SelVertice) return Sw.Mm(Sw.Numeros((object)((IVertex)k.Value).GetPoint()));
            if (k.Key == Sw.SelPonto || k.Key == Sw.SelPontoFora)
            {
                var p = (ISketchPoint)k.Value;
                return DoEsboco(p.GetSketch(), new P3(1000 * p.X, 1000 * p.Y, 1000 * p.Z));
            }
            return null;
        }

        static P3 DoEsboco(ISketch s, P3 p) { return s.Is3D() ? p : Sw.Desfaz(Sw.Numeros((object)s.ModelToSketchTransform.ArrayData), p); }

        // ------------------------------------------------------------------ contornos

        /// <summary>Contornos da face em pontos, o de fora primeiro.</summary>
        static List<List<P2>> Contornos(IFace2 f, Func<P3, P2> leva)
        {
            var saida = new List<List<P2>>();
            foreach (ILoop2 l in Sw.Lista((object)f.GetLoops()))
            {
                var trechos = Sw.Lista((object)l.GetEdges()).Select(e => Amostra((IEdge)e)).Where(t => t.Count > 1).ToList();
                if (trechos.Count > 0) saida.Add(Encadeia(trechos).Select(leva).ToList());
            }
            return saida.OrderByDescending(p => Math.Abs(Geo.Area(p))).ToList();
        }

        /// <summary>Junta os trechos pelas pontas mais próximas, invertendo quando preciso.</summary>
        static List<P3> Encadeia(List<List<P3>> trechos)
        {
            var falta = new List<List<P3>>(trechos);
            var linha = new List<P3>(falta[0]);
            falta.RemoveAt(0);
            if (falta.Count > 0)
            {
                // o primeiro trecho precisa terminar onde outro começa
                Func<P3, double> perto = p => falta.Min(t => Math.Min((t[0] - p).Norma, (t[t.Count - 1] - p).Norma));
                if (perto(linha[0]) < perto(linha[linha.Count - 1]) - 1e-6) linha.Reverse();
            }
            while (falta.Count > 0)
            {
                P3 fim = linha[linha.Count - 1];
                var t = falta.OrderBy(q => Math.Min((q[0] - fim).Norma, (q[q.Count - 1] - fim).Norma)).First();
                falta.Remove(t);
                if ((t[t.Count - 1] - fim).Norma < (t[0] - fim).Norma) t.Reverse();
                if ((t[0] - fim).Norma > 0.05) throw new ErroEasyCad("O contorno da face está aberto; não dá para ler.");
                linha.AddRange(t.Skip(1));
            }
            if ((linha[0] - linha[linha.Count - 1]).Norma < 0.01) linha.RemoveAt(linha.Count - 1);
            return linha;
        }

        static List<P3> Amostra(IEdge e)
        {
            var c = (ICurve)(object)e.GetCurve();
            var d = e.GetCurveParams3();
            double u0 = d.UMinValue, u1 = d.UMaxValue;
            P3 a = Sw.Mm(Sw.Numeros((object)d.StartPoint)), b = Sw.Mm(Sw.Numeros((object)d.EndPoint));
            Func<double, P3> em = u => Sw.Mm(Sw.Numeros((object)c.Evaluate2(u, 0)));
            Func<double, double, double> erro = (s, t) => Math.Min((em(s) - a).Norma + (em(t) - b).Norma, (em(s) - b).Norma + (em(t) - a).Norma);
            if (erro(u0, u1) > 0.01 && erro(-u0, -u1) < 0.01) { u0 = -u0; u1 = -u1; } // aresta com o sentido da curva invertido
            if (c.IsLine()) return new List<P3> { a, b };
            int n = 64;
            if (c.IsCircle())
            {
                double r = 1000 * Sw.Numeros((object)c.CircleParams)[6];
                n = (int)Math.Ceiling(Math.Abs(u1 - u0) / (2 * Math.Acos(Math.Max(0.5, 1 - Tol / r))));
            }
            n = Math.Max(n, 2);
            return Enumerable.Range(0, n + 1).Select(i => em(u0 + (u1 - u0) * i / n)).ToList();
        }

        /// <summary>Linhas e arcos de esboço. Outros tipos não viram viga.</summary>
        static List<P3> Amostra(ISketchSegment s)
        {
            var sk = s.GetSketch();
            Func<object, P3> le = o => { var p = (ISketchPoint)o; return new P3(1000 * p.X, 1000 * p.Y, 1000 * p.Z); };
            int tipo = s.GetType();
            var saida = new List<P3>();
            if (tipo == 0)
            {
                var l = (ISketchLine)s;
                saida.Add(le((object)l.GetStartPoint2()));
                saida.Add(le((object)l.GetEndPoint2()));
            }
            else if (tipo == 1)
            {
                var a = (ISketchArc)s;
                P3 c = le((object)a.GetCenterPoint2()), p = le((object)a.GetStartPoint2()), q = le((object)a.GetEndPoint2());
                double r = 1000 * a.GetRadius(), a0 = Math.Atan2(p.Y - c.Y, p.X - c.X), giro = 2 * Math.PI;
                if (a.IsCircle() == 0)
                {
                    giro = Math.Atan2(q.Y - c.Y, q.X - c.X) - a0;
                    if (a.GetRotationDir() > 0) { while (giro <= 0) giro += 2 * Math.PI; }
                    else while (giro >= 0) giro -= 2 * Math.PI;
                }
                int n = Math.Max(2, (int)Math.Ceiling(Math.Abs(giro) / (2 * Math.Acos(Math.Max(0.5, 1 - Tol / r)))));
                for (int i = 0; i <= n; i++) saida.Add(new P3(c.X + r * Math.Cos(a0 + giro * i / n), c.Y + r * Math.Sin(a0 + giro * i / n), c.Z));
            }
            return saida.Select(p => DoEsboco(sk, p)).ToList();
        }
    }
}
