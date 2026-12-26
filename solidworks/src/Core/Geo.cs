// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Geometria 2D básica. Todas as medidas em milímetros e ângulos em radianos.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

namespace EasyCad
{
    /// <summary>Erro que o usuário pode resolver mudando um campo. A mensagem aparece na janela.</summary>
    public class ErroEasyCad : Exception
    {
        public ErroEasyCad(string mensagem) : base(mensagem) { }
    }

    public struct P2
    {
        public readonly double X, Y;
        public P2(double x, double y) { X = x; Y = y; }
        public static P2 operator +(P2 a, P2 b) { return new P2(a.X + b.X, a.Y + b.Y); }
        public static P2 operator -(P2 a, P2 b) { return new P2(a.X - b.X, a.Y - b.Y); }
        public static P2 operator -(P2 a) { return new P2(-a.X, -a.Y); }
        public static P2 operator *(double k, P2 a) { return new P2(k * a.X, k * a.Y); }
        public double Norma { get { return Math.Sqrt(X * X + Y * Y); } }
        public P2 Unit() { double n = Norma; return new P2(X / n, Y / n); }
        public static double Dot(P2 a, P2 b) { return a.X * b.X + a.Y * b.Y; }
        public static double Cruz(P2 a, P2 b) { return a.X * b.Y - a.Y * b.X; }
        public static P2 Polar(double r, double a) { return new P2(r * Math.Cos(a), r * Math.Sin(a)); }
        public P2 Gira(double a)
        {
            double c = Math.Cos(a), s = Math.Sin(a);
            return new P2(X * c - Y * s, X * s + Y * c);
        }
    }

    public struct P3
    {
        public readonly double X, Y, Z;
        public P3(double x, double y, double z) { X = x; Y = y; Z = z; }
        public static P3 operator +(P3 a, P3 b) { return new P3(a.X + b.X, a.Y + b.Y, a.Z + b.Z); }
        public static P3 operator -(P3 a, P3 b) { return new P3(a.X - b.X, a.Y - b.Y, a.Z - b.Z); }
        public static P3 operator *(double k, P3 a) { return new P3(k * a.X, k * a.Y, k * a.Z); }
        public static double Dot(P3 a, P3 b) { return a.X * b.X + a.Y * b.Y + a.Z * b.Z; }
        public static P3 Cruz(P3 a, P3 b) { return new P3(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X); }
        public double Norma { get { return Math.Sqrt(Dot(this, this)); } }
        public P3 Unit() { return (1 / Norma) * this; }
    }

    public enum TipoSeg { Reta, Arco, Circulo }

    /// <summary>Um pedaço de contorno. Arco: A, B e um ponto M no meio dele. Círculo: centro M e raio R.</summary>
    public class Seg
    {
        public TipoSeg Tipo;
        public P2 A, B, M;
        public double R;

        public static Seg Reta(P2 a, P2 b) { return new Seg { Tipo = TipoSeg.Reta, A = a, B = b, M = 0.5 * (a + b) }; }
        public static Seg Circulo(P2 c, double r) { return new Seg { Tipo = TipoSeg.Circulo, M = c, R = r, A = c + new P2(r, 0), B = c + new P2(r, 0) }; }

        /// <summary>Arco por três pontos; vira reta quando a barriga é desprezível.</summary>
        public static Seg Arco(P2 a, P2 m, P2 b)
        {
            P2 corda = b - a;
            double barriga = Math.Abs(P2.Cruz(corda, m - a)) / Math.Max(corda.Norma, 1e-12);
            if (barriga < 2e-4 && P2.Dot(m - a, corda) > 0 && P2.Dot(b - m, corda) > 0) return Reta(a, b);
            return new Seg { Tipo = TipoSeg.Arco, A = a, B = b, M = m };
        }

        /// <summary>Arco menor que meia volta, de p até q, em volta do centro c.</summary>
        public static Seg ArcoCentro(P2 c, P2 p, P2 q, double r)
        {
            return Arco(p, c + r * ((p - c).Unit() + (q - c).Unit()).Unit(), q);
        }

        public Seg Muda(Func<P2, P2> f, double escala = 1)
        {
            return new Seg { Tipo = Tipo, A = f(A), B = f(B), M = f(M), R = R * escala };
        }

        public Seg Inverte() { return new Seg { Tipo = Tipo, A = B, B = A, M = M, R = R }; }

        /// <summary>Centro e raio do arco ou do círculo.</summary>
        public P2 Centro(out double raio)
        {
            if (Tipo == TipoSeg.Circulo) { raio = R; return M; }
            P2 b = M - A, c = B - A;
            double d = 2 * P2.Cruz(b, c), bb = P2.Dot(b, b), cc = P2.Dot(c, c);
            P2 u = new P2((c.Y * bb - b.Y * cc) / d, (b.X * cc - c.X * bb) / d);
            raio = u.Norma;
            return A + u;
        }

        /// <summary>Acrescenta os pontos do trecho à lista, sem o último (que é o começo do próximo).</summary>
        public void Amostra(List<P2> saida, double tol)
        {
            if (Tipo == TipoSeg.Reta) { saida.Add(A); return; }
            double r;
            P2 c = Centro(out r);
            double a0 = Math.Atan2(A.Y - c.Y, A.X - c.X), giro = 2 * Math.PI;
            if (Tipo == TipoSeg.Arco)
            {
                double am = Volta(Math.Atan2(M.Y - c.Y, M.X - c.X) - a0), ab = Volta(Math.Atan2(B.Y - c.Y, B.X - c.X) - a0);
                giro = am <= ab ? ab : ab - 2 * Math.PI;
            }
            double passo = 2 * Math.Acos(Math.Max(0.5, 1 - tol / r));
            int n = Math.Max(Tipo == TipoSeg.Circulo ? 12 : 1, (int)Math.Ceiling(Math.Abs(giro) / passo));
            for (int i = 0; i < n; i++) saida.Add(i == 0 ? A : c + P2.Polar(r, a0 + giro * i / n));
        }

        static double Volta(double a)
        {
            a %= 2 * Math.PI;
            return a < 0 ? a + 2 * Math.PI : a;
        }
    }

    /// <summary>Contorno fechado: cada trecho começa onde o anterior termina.</summary>
    public class Laco
    {
        public readonly List<Seg> Segs = new List<Seg>();
        public Laco() { }
        public Laco(IEnumerable<Seg> segs) { Segs.AddRange(segs); }

        public static Laco Poligono(IList<P2> p)
        {
            var l = new Laco();
            for (int i = 0; i < p.Count; i++) l.Segs.Add(Seg.Reta(p[i], p[(i + 1) % p.Count]));
            return l;
        }

        public List<P2> Pontos(double tol = 0.01)
        {
            var p = new List<P2>();
            foreach (var s in Segs) s.Amostra(p, tol);
            return p;
        }

        public double Area() { return Math.Abs(Geo.Area(Pontos(0.0005))); }

        public Laco Muda(Func<P2, P2> f, double escala = 1) { return new Laco(Segs.Select(s => s.Muda(f, escala))); }

        /// <summary>Maior distância entre o fim de um trecho e o começo do próximo.</summary>
        public double Abertura()
        {
            double d = 0;
            for (int i = 0; i < Segs.Count; i++) d = Math.Max(d, (Segs[i].B - Segs[(i + 1) % Segs.Count].A).Norma);
            return d;
        }
    }

    public static class Geo
    {
        public const double Grau = Math.PI / 180;
        static readonly CultureInfo Br = CultureInfo.GetCultureInfo("pt-BR");

        public static string Num(double v, int casas = 2) { return Math.Round(v, casas).ToString("0." + new string('#', casas), Br); }

        public static double Area(IList<P2> p)
        {
            double s = 0;
            for (int i = 0; i < p.Count; i++) s += P2.Cruz(p[i], p[(i + 1) % p.Count]);
            return s / 2;
        }

        public static P2 Centroide(IList<P2> p)
        {
            double s = 0;
            P2 c = new P2(0, 0), o = p[0];
            for (int i = 0; i < p.Count; i++)
            {
                P2 a = p[i] - o, b = p[(i + 1) % p.Count] - o;
                double w = P2.Cruz(a, b);
                s += w;
                c += w * (a + b);
            }
            return Math.Abs(s) < 1e-12 ? o : o + (1 / (3 * s)) * c;
        }

        /// <summary>Aproxima a curva f, de t0 a t1, por arcos ligados com erro menor que tol.</summary>
        public static List<Seg> EmArcos(Func<double, P2> f, double t0, double t1, double tol = 0.0015, int fundo = 0)
        {
            P2 a = f(t0), m = f((t0 + t1) / 2), b = f(t1);
            var s = Seg.Arco(a, m, b);
            double erro = 0;
            foreach (double k in new[] { 0.125, 0.25, 0.375, 0.625, 0.75, 0.875 })
            {
                P2 q = f(t0 + (t1 - t0) * k);
                if (s.Tipo == TipoSeg.Reta) erro = Math.Max(erro, Math.Abs(P2.Cruz(b - a, q - a)) / Math.Max((b - a).Norma, 1e-12));
                else
                {
                    double r;
                    P2 c = s.Centro(out r);
                    erro = Math.Max(erro, Math.Abs((q - c).Norma - r));
                }
            }
            if (erro <= tol || fundo >= 7) return new List<Seg> { s };
            var saida = EmArcos(f, t0, (t0 + t1) / 2, tol, fundo + 1);
            saida.AddRange(EmArcos(f, (t0 + t1) / 2, t1, tol, fundo + 1));
            return saida;
        }
    }
}
