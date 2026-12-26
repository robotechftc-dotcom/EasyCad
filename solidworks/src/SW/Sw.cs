// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Atalhos da API. O SolidWorks trabalha em metros; o EasyCad, em milímetros.
using System;
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;

namespace EasyCad
{
    static class Sw
    {
        public const int Peca = 1, CorpoSolido = 0;
        public const int SelAresta = 1, SelFace = 2, SelVertice = 3, SelPlano = 4, SelTraco = 10, SelPonto = 11, SelTracoFora = 24, SelPontoFora = 25;

        /// <summary>A API devolve listas de números como double[] ou object[].</summary>
        public static double[] Numeros(object o)
        {
            var d = o as double[];
            if (d != null) return d;
            var v = o as object[];
            return v == null ? new double[0] : v.Select(Convert.ToDouble).ToArray();
        }

        public static object[] Lista(object o)
        {
            var v = o as Array;
            return v == null ? new object[0] : v.Cast<object>().ToArray();
        }

        /// <summary>Ponto da API (m) para mm.</summary>
        public static P3 Mm(double[] m, int i = 0) { return new P3(1000 * m[i], 1000 * m[i + 1], 1000 * m[i + 2]); }

        /// <summary>Aplica uma MathTransform (rotação e translação em m) a um ponto em mm.</summary>
        public static P3 Aplica(double[] t, P3 p)
        {
            return new P3(p.X * t[0] + p.Y * t[3] + p.Z * t[6] + 1000 * t[9], p.X * t[1] + p.Y * t[4] + p.Z * t[7] + 1000 * t[10], p.X * t[2] + p.Y * t[5] + p.Z * t[8] + 1000 * t[11]);
        }

        /// <summary>Desfaz a transformação de Aplica.</summary>
        public static P3 Desfaz(double[] t, P3 p)
        {
            double x = p.X - 1000 * t[9], y = p.Y - 1000 * t[10], z = p.Z - 1000 * t[11];
            return new P3(x * t[0] + y * t[1] + z * t[2], x * t[3] + y * t[4] + z * t[5], x * t[6] + y * t[7] + z * t[8]);
        }

        public static IEnumerable<IFeature> Recursos(IModelDoc2 doc)
        {
            for (var f = doc.FirstFeature() as IFeature; f != null; f = f.GetNextFeature() as IFeature) yield return f;
        }

        public static List<IBody2> Corpos(IModelDoc2 doc) { return Lista((object)((IPartDoc)doc).GetBodies2(CorpoSolido, false)).Cast<IBody2>().ToList(); }

        /// <summary>Volume de todos os sólidos da peça, em mm³.</summary>
        public static double Volume(IModelDoc2 doc)
        {
            double v = 0;
            foreach (var b in Corpos(doc))
            {
                var m = Numeros((object)b.GetMassProperties(1));
                if (m.Length > 3) v += Math.Abs(m[3]) * 1e9;
            }
            return v;
        }

        /// <summary>Plano de desenho com a normal n passando por o. O X fica o mais perto possível do X da peça.</summary>
        public static Quadro QuadroDe(P3 o, P3 n)
        {
            P3 x = Math.Abs(n.X) < 0.9 ? new P3(1, 0, 0) : new P3(0, 1, 0);
            x = (x - P3.Dot(x, n) * n).Unit();
            return new Quadro(o, x, P3.Cruz(n, x));
        }
    }
}
