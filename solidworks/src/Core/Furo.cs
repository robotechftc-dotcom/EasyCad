// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
using System;
using System.Collections.Generic;

namespace EasyCad
{
    public enum TipoFuro { Nenhum, Redondo, Hex5, Hex7, Hex38, Hex12, Rex8, Hub }

    /// <summary>Furo central REV e goBILDA. A folga vale para o diâmetro inteiro (ou de face a face).</summary>
    public class Furo
    {
        public static readonly string[] Nomes = { "Sem furo", "Redondo", "Hexagonal 5 mm", "Hexagonal 7 mm", "Hexagonal 3/8\"", "Hexagonal 1/2\"", "REX 8 mm (goBILDA)", "Hub goBILDA" };
        const double Alivio = 0.4; // raio do alívio nos cantos do hexágono

        public TipoFuro Tipo = TipoFuro.Rex8;
        public double Diametro = 5, Folga = 0;

        double FaceAFace
        {
            get
            {
                switch (Tipo)
                {
                    case TipoFuro.Hex5: return 5;
                    case TipoFuro.Hex7: return 7;
                    case TipoFuro.Hex38: return 9.525;
                    default: return 12.7;
                }
            }
        }

        /// <summary>Maior raio ocupado pelo furo, a partir do centro.</summary>
        public double RaioMaximo
        {
            get
            {
                switch (Tipo)
                {
                    case TipoFuro.Nenhum: return 0;
                    case TipoFuro.Redondo: return (Diametro + Folga) / 2;
                    case TipoFuro.Rex8: return (8 + Folga) / 2;
                    case TipoFuro.Hub: return Math.Max(8 * Math.Sqrt(2) + (4.15 + Folga) / 2, 7 + Math.Max(Folga, 0) / 2);
                    default: return (FaceAFace + Folga) / Math.Sqrt(3) + Alivio;
                }
            }
        }

        /// <summary>Confere se o furo cabe no miolo de raio "fundo", com 0,5 mm de parede.</summary>
        public void Verifica(double fundo, string onde = "")
        {
            if (Tipo == TipoFuro.Nenhum) return;
            if (Tipo == TipoFuro.Redondo && Diametro + Folga < 0.2)
                throw new ErroEasyCad("O furo ficou pequeno demais. Aumente o diâmetro ou a folga.");
            if (RaioMaximo > fundo - 0.5)
                throw new ErroEasyCad("O furo não cabe" + onde + ": ele ocupa " + Geo.Num(2 * RaioMaximo) + " mm e o miolo tem " +
                    Geo.Num(2 * Math.Max(fundo, 0)) + " mm. Aumente os dentes ou troque o furo.");
        }

        public List<Laco> Contornos()
        {
            var saida = new List<Laco>();
            P2 o = new P2(0, 0);
            Func<P2, double, Laco> circulo = (c, r) => new Laco(new[] { Seg.Circulo(c, r) });
            if (Tipo == TipoFuro.Nenhum) return saida;
            if (Tipo == TipoFuro.Redondo) { saida.Add(circulo(o, (Diametro + Folga) / 2)); return saida; }
            if (Tipo == TipoFuro.Hub)
            {
                // o centro de 14 mm só cresce: folga negativa serve para rosca nos 4 parafusos
                saida.Add(circulo(o, 7 + Math.Max(Folga, 0) / 2));
                for (int k = 0; k < 4; k++) saida.Add(circulo(P2.Polar(8 * Math.Sqrt(2), (45 + 90 * k) * Geo.Grau), (4.15 + Folga) / 2));
                return saida;
            }
            var l = new Laco();
            saida.Add(l);
            if (Tipo == TipoFuro.Rex8)
            {
                double R = 4 + Folga / 2, face = 3.5 + Folga / 2, vertice = face / Math.Cos(30 * Geo.Grau);
                double meia = vertice <= R ? 30 * Geo.Grau : Math.Acos(face / R); // folga bem negativa: os cantos redondos somem
                if (vertice <= R) R = vertice;
                for (int k = 0; k < 6; k++)
                {
                    double a = 60 * k * Geo.Grau;
                    l.Segs.Add(Seg.Reta(P2.Polar(R, a - meia), P2.Polar(R, a + meia)));
                    if (vertice > R) l.Segs.Add(Seg.Arco(P2.Polar(R, a + meia), P2.Polar(R, a + 30 * Geo.Grau), P2.Polar(R, a + 60 * Geo.Grau - meia)));
                }
                return saida;
            }
            // hexágono de ponta para cima, com alívio redondo nos 6 cantos
            double Rh = (FaceAFace + Folga) / Math.Sqrt(3);
            for (int k = 0; k < 6; k++)
            {
                P2 v = P2.Polar(Rh, (90 + 60 * k) * Geo.Grau), antes = P2.Polar(Rh, (30 + 60 * k) * Geo.Grau), depois = P2.Polar(Rh, (150 + 60 * k) * Geo.Grau);
                l.Segs.Add(Seg.Arco(v + Alivio * (antes - v).Unit(), v + Alivio * v.Unit(), v + Alivio * (depois - v).Unit()));
                l.Segs.Add(Seg.Reta(v + Alivio * (depois - v).Unit(), depois + Alivio * (v - depois).Unit()));
            }
            return saida;
        }

        public double Area()
        {
            double a = 0;
            foreach (var l in Contornos()) a += l.Area();
            return a;
        }
    }
}
