// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Polia sincronizadora, correias e calculadora de distância entre centros.
using System;
using System.Collections.Generic;
using System.Linq;

namespace EasyCad
{
    /// <summary>
    /// Perfil da correia, em mm. Pld = linha primitiva até o topo do dente da polia. Canal: profundidade, raio do fundo,
    /// raio do topo e abertura. Arcos (GT): centro x e y, raio, ângulo inicial e final em graus.
    /// </summary>
    public class PerfilCorreia
    {
        public string Nome;
        public double Passo, Pld, Alt, Larg, Total, Ponta;
        public int Min;
        public double[] Canal;
        public double[][] Arcos;

        public static readonly PerfilCorreia[] Todos =
        {
            new PerfilCorreia { Nome = "GT2 2 mm", Passo = 2, Pld = 0.254, Min = 12, Alt = 0.75, Larg = 1.6, Total = 1.38,
                Arcos = new[] { new[] { 0.8, 0.15, 0.15, -90, -166.6632 }, new[] { -0.318985, -0.11528, 1, 13.3368, 44.207 }, new[] { 0, 0.195, 0.555, 44.207, 90 } } },
            new PerfilCorreia { Nome = "GT2 3 mm", Passo = 3, Pld = 0.381, Min = 14, Alt = 1.14, Larg = 2.39, Total = 2.4,
                Arcos = new[] { new[] { 1.195, 0.25, 0.25, -90, -168.296 }, new[] { -0.5382, -0.109049, 1.52, 11.704, 36.5551 }, new[] { 0, 0.29, 0.85, 36.5551, 90 } } },
            new PerfilCorreia { Nome = "HTD 3M", Passo = 3, Pld = 0.381, Min = 9, Alt = 1.17, Larg = 1.9, Total = 2.4, Canal = new[] { 1.28, 0.91, 0.3, 1.9 } },
            new PerfilCorreia { Nome = "HTD 5M", Passo = 5, Pld = 0.572, Min = 10, Alt = 2.06, Larg = 3.25, Total = 3.8, Canal = new[] { 2.16, 1.56, 0.5, 3.25 } },
            new PerfilCorreia { Nome = "XL (5,08 mm)", Passo = 5.08, Pld = 0.254, Min = 10, Alt = 1.27, Larg = 2.57, Ponta = 1.386, Total = 2.3, Canal = new[] { 1.4, 0.4, 0.25, 2.67 } }
        };

        public double RaioPrimitivo(int z) { return Passo * z / (2 * Math.PI); }

        // ------------------------------------------------------------------ canal da polia (metade, em volta de +Y)

        /// <summary>Meio canal HTD ou XL, do diâmetro externo até o fundo.</summary>
        List<Seg> MeioCanalReto(double Ro)
        {
            double yb = Ro - Canal[0], rb = Canal[1], rt = Canal[2], w = Canal[3] / 2;
            double ang = 25 * Geo.Grau, cx = 0; // XL: flancos de 50 graus
            if (Ponta > 0) cx = w - (Math.Sqrt(Ro * Ro - w * w) - yb) * Math.Tan(ang) - rb * (1 - Math.Sin(ang)) / Math.Cos(ang);
            P2 c = new P2(cx, yb + rb);
            P2 fundo = c, flanco = c, topo = c;
            Action<double> resolve = a =>
            {
                P2 d = new P2(Math.Sin(a), Math.Cos(a)), n = new P2(Math.Cos(a), -Math.Sin(a));
                P2 q = c + rb * n, o = q + rt * n;
                double b = P2.Dot(o, d), t = -b + Math.Sqrt(Math.Max(0, b * b - P2.Dot(o, o) + (Ro - rt) * (Ro - rt)));
                fundo = q;
                flanco = q + t * d;
                topo = o + t * d;
            };
            if (Ponta <= 0) // HTD: acha o ângulo que dá a largura nominal do canal
            {
                double lo = 0.1 * Geo.Grau, hi = 60 * Geo.Grau;
                for (int i = 0; i < 50; i++)
                {
                    double meio = (lo + hi) / 2;
                    resolve(meio);
                    if (flanco.X < w) lo = meio; else hi = meio;
                }
                ang = lo;
            }
            resolve(ang);
            var s = new List<Seg>
            {
                Seg.ArcoCentro(topo, (Ro / topo.Norma) * topo, flanco, rt),
                Seg.Reta(flanco, fundo),
                Seg.ArcoCentro(c, fundo, new P2(cx, yb), rb)
            };
            if (cx > 1e-6) s.Add(Seg.Reta(new P2(cx, yb), new P2(0, yb)));
            return s;
        }

        /// <summary>Ponto do canal GT gerado pelo dente da correia (arco a, ângulo g em graus) rolando na polia de raio R.</summary>
        P2 Envolvente(double[] a, double g, double R)
        {
            double k = Pld + a[1], co = Math.Cos(g * Geo.Grau), se = Math.Sin(g * Geo.Grau);
            double q = k * co / se, t = (q - a[0]) / R;
            return new P2(q + a[2] * co, R - k - a[2] * se).Gira(t);
        }

        class Ramo
        {
            public Func<double, P2> F;
            public double Ini, Fim;
            public P2 Em(double u) { return F(Ini + (Fim - Ini) * u); }
        }

        /// <summary>Meio canal GT, do diâmetro externo até o fundo. null se não existir para essa polia.</summary>
        List<Seg> MeioCanalGT(double R)
        {
            double Ro = R - Pld;
            var ramos = new List<Ramo>();
            bool dobrou = false;
            for (int j = 0; j < 3; j++)
            {
                double[] a = Arcos[j];
                double k = Pld + a[1];
                int jj = j;
                Func<double, bool> vivo = g =>
                {
                    double s = Math.Sin(g * Geo.Grau);
                    return jj == 0 ? -a[2] * s - k * (k + a[2] * s) / (R * s * s) > 0 : R * s * s - k - a[2] * s > 0;
                };
                double ini = a[3], fim = a[4], boa = j == 0 ? ini : fim, outra = j == 0 ? fim : ini;
                if (!vivo(boa))
                {
                    if (j == 0) return null;
                    continue;
                }
                if (!vivo(outra))
                {
                    double bom = boa, ruim = outra;
                    for (int i = 0; i < 40; i++)
                    {
                        double meio = (bom + ruim) / 2;
                        if (vivo(meio)) bom = meio; else ruim = meio;
                    }
                    if (j == 0) { fim = bom; dobrou = true; }
                    else ini = bom;
                }
                ramos.Add(new Ramo { F = g => Envolvente(a, g, R), Ini = ini, Fim = fim });
            }
            if (dobrou && !Apara(ramos, Ro)) return null;
            var saida = new List<Seg>();
            foreach (var r in ramos)
            {
                var segs = Geo.EmArcos(r.Em, 0, 1);
                if (saida.Count > 0) segs[0] = Seg.Arco(saida[saida.Count - 1].B, segs[0].M, segs[0].B); // fecha a emenda
                saida.AddRange(segs);
            }
            return saida;
        }

        /// <summary>Polias pequenas: o arredondamento da borda encontra o flanco antes do fim. Corta os dois no cruzamento.</summary>
        static bool Apara(List<Ramo> ramos, double Ro)
        {
            const int N = 48;
            Ramo raiz = ramos[0];
            for (int c = 1; c < ramos.Count; c++)
                for (int i = 0; i < N; i++)
                    for (int j = 0; j < N; j++)
                    {
                        P2 p = raiz.Em((double)j / N), q = raiz.Em((double)(j + 1) / N), a = ramos[c].Em((double)i / N), b = ramos[c].Em((double)(i + 1) / N);
                        double d = P2.Cruz(q - p, b - a);
                        if (Math.Abs(d) < 1e-15) continue;
                        double s = P2.Cruz(a - p, b - a) / d, t = P2.Cruz(a - p, q - p) / d;
                        if (s < -1e-9 || s > 1 + 1e-9 || t < -1e-9 || t > 1 + 1e-9) continue;
                        double us = (j + s) / N, ut = (i + t) / N;
                        raiz.Fim = raiz.Ini + (raiz.Fim - raiz.Ini) * us;
                        ramos[c].Ini += (ramos[c].Fim - ramos[c].Ini) * ut;
                        ramos.RemoveRange(1, c - 1);
                        return true;
                    }
            // polias bem pequenas: o flanco sai direto no diâmetro externo
            for (int c = 1; c < ramos.Count; c++)
                for (int i = 0; i < N; i++)
                {
                    double lo = (double)i / N, hi = (double)(i + 1) / N;
                    if (ramos[c].Em(lo).Norma < Ro || ramos[c].Em(hi).Norma >= Ro) continue;
                    for (int k = 0; k < 40; k++)
                    {
                        double meio = (lo + hi) / 2;
                        if (ramos[c].Em(meio).Norma >= Ro) lo = meio; else hi = meio;
                    }
                    ramos[c].Ini += (ramos[c].Fim - ramos[c].Ini) * lo;
                    ramos.RemoveRange(0, c);
                    return true;
                }
            return false;
        }

        /// <summary>Contorno da polia, com um canal apontando para +Y.</summary>
        public Laco Polia(int z)
        {
            double R = RaioPrimitivo(z), Ro = R - Pld, passo = 2 * Math.PI / z;
            var meio = Arcos != null ? MeioCanalGT(R) : MeioCanalReto(Ro);
            if (meio == null) throw new ErroEasyCad("Dentes de menos para este perfil. Aumente os dentes.");
            P2 borda = (Ro / meio[0].A.Norma) * meio[0].A;
            meio[0] = meio[0].Tipo == TipoSeg.Reta ? Seg.Reta(borda, meio[0].B) : Seg.Arco(borda, meio[0].M, meio[0].B);
            var ult = meio[meio.Count - 1];
            P2 fundo = new P2(0, ult.B.Y); // o canal fecha certinho no eixo de simetria
            meio[meio.Count - 1] = ult.Tipo == TipoSeg.Reta ? Seg.Reta(ult.A, fundo) : Seg.Arco(ult.A, ult.M, fundo);
            double meia = Math.Atan2(borda.X, borda.Y);
            if (passo - 2 * meia <= 1e-6) throw new ErroEasyCad("Dentes de menos para este perfil. Aumente os dentes.");
            var l = new Laco();
            for (int i = 0; i < z; i++)
            {
                double a = i * passo;
                l.Segs.AddRange(meio.Select(s => s.Muda(p => p.Gira(a))));
                l.Segs.AddRange(Enumerable.Reverse(meio).Select(s => s.Inverte().Muda(p => new P2(-p.X, p.Y).Gira(a))));
                double a0 = Math.PI / 2 + a;
                l.Segs.Add(Seg.Arco(P2.Polar(Ro, a0 + meia), P2.Polar(Ro, a0 + passo / 2), P2.Polar(Ro, a0 + passo - meia)));
            }
            return l;
        }

        // ------------------------------------------------------------------ correia

        /// <summary>Lado dentado da correia. ponto(s, d) dá a posição no comprimento s, a d mm para fora da linha primitiva.</summary>
        public Laco Dentes(int n, double passo, double folga, Func<double, double, P2> ponto)
        {
            var l = new Laco();
            double w = Larg - folga, vale = -Pld;
            for (int k = 0; k < n; k++)
            {
                double meio = (k + 0.5) * passo;
                if (Arcos != null)
                {
                    var direita = new List<Seg>();
                    foreach (int lado in new[] { -1, 1 })
                    {
                        var parte = new List<Seg>();
                        foreach (var q in Arcos)
                        {
                            Func<double, P2> em = g => ponto(meio + lado * (q[0] + q[2] * Math.Cos(g * Geo.Grau)) * w / Larg, vale - q[1] - q[2] * Math.Sin(g * Geo.Grau));
                            parte.Add(Seg.Arco(em(q[3]), em((q[3] + q[4]) / 2), em(q[4])));
                        }
                        for (int j = 1; j < parte.Count; j++) parte[j] = Seg.Arco(parte[j - 1].B, parte[j].M, parte[j].B);
                        if (lado == -1) l.Segs.AddRange(parte);
                        else l.Segs.AddRange(Enumerable.Reverse(parte).Select(s => s.Inverte()));
                    }
                }
                else if (Ponta > 0)
                {
                    double t = Ponta - folga;
                    P2[] v = { ponto(meio - w / 2, vale), ponto(meio - t / 2, vale - Alt), ponto(meio + t / 2, vale - Alt), ponto(meio + w / 2, vale) };
                    for (int j = 0; j < 3; j++) l.Segs.Add(Seg.Reta(v[j], v[j + 1]));
                }
                else l.Segs.Add(Seg.Arco(ponto(meio - w / 2, vale), ponto(meio, vale - Alt), ponto(meio + w / 2, vale)));
                P2 u = l.Segs[l.Segs.Count - 1].B;
                l.Segs.Add(Seg.Arco(u, ponto(meio + passo / 2, vale), ponto(meio + passo - w / 2, vale)));
            }
            var fim = l.Segs[l.Segs.Count - 1];
            l.Segs[l.Segs.Count - 1] = Seg.Arco(fim.A, fim.M, l.Segs[0].A);
            return l;
        }

        /// <summary>Comprimento da correia em volta de duas polias (raios primitivos e distância).</summary>
        public static double Comprimento(double r1, double r2, double c)
        {
            double d = r1 - r2;
            return 2 * Math.Sqrt(c * c - d * d) + Math.PI * (r1 + r2) + 2 * d * Math.Asin(d / c);
        }

        /// <summary>Distância entre centros para um comprimento, procurando a partir de "perto".</summary>
        public static double Distancia(double r1, double r2, double perto, double total)
        {
            double lo = perto, hi = total;
            for (int i = 0; i < 80; i++)
            {
                double meio = (lo + hi) / 2;
                if (Comprimento(r1, r2, meio) < total) lo = meio; else hi = meio;
            }
            return (lo + hi) / 2;
        }
    }

    public static class PoliasECorreias
    {
        const double FlangeEspessura = 1.5, FlangeAba = 2, FlangeChanfro = 1.3;

        static double RaioDoFundo(PerfilCorreia p, int z) { return p.RaioPrimitivo(z) - p.Pld - (p.Canal != null ? p.Canal[0] : p.Alt); }

        public static Receita Polia(PerfilCorreia p, int z, double espessura, bool flanges, Furo furo)
        {
            if (z < p.Min) throw new ErroEasyCad("A polia " + p.Nome + " precisa de pelo menos " + p.Min + " dentes.");
            double Rp = p.RaioPrimitivo(z), Ro = Rp - p.Pld;
            furo.Verifica(RaioDoFundo(p, z));
            var contorno = p.Polia(z);
            var r = new Receita
            {
                Nome = "Polia " + p.Nome + " " + z + "d",
                Info = "Diâmetro primitivo: " + Geo.Num(2 * Rp) + " mm\nDiâmetro externo: " + Geo.Num(2 * Ro) + " mm" +
                       (flanges ? "\nCom as abas: Ø" + Geo.Num(2 * (Ro + FlangeAba)) + " x " + Geo.Num(espessura + 2 * FlangeEspessura) + " mm" : ""),
                SoPecaNova = flanges
            };
            var e = new Extruda { Nome = "Dentes", Plano = Quadro.EixoZ, Altura = espessura };
            e.Lacos.Add(contorno);
            r.Passos.Add(e);
            double aba = 0;
            if (flanges)
            {
                double Ra = Ro + FlangeAba, reto = FlangeEspessura - FlangeChanfro;
                foreach (int lado in new[] { 0, 1 })
                {
                    // chanfro na borda de dentro, para a correia entrar fácil
                    Func<double, double> h = q => lado == 0 ? -q : espessura + q;
                    var g = new Gira { Nome = lado == 0 ? "Aba de baixo" : "Aba de cima", Plano = Quadro.EixoZ.Meridiano() };
                    g.Lacos.Add(Laco.Poligono(new[] { new P2(0, h(0)), new P2(0, h(FlangeEspessura)), new P2(Ra, h(FlangeEspessura)), new P2(Ra, h(FlangeChanfro)), new P2(Ra - FlangeChanfro, h(0)) }));
                    r.Passos.Add(g);
                }
                double R2 = Ra - FlangeChanfro;
                aba = 2 * (Math.PI * Ra * Ra * reto + Math.PI * FlangeChanfro / 3 * (Ra * Ra + Ra * R2 + R2 * R2));
                if (furo.Tipo != TipoFuro.Nenhum)
                {
                    var f = new Fura { Nome = "Furo", Plano = Quadro.EixoZ };
                    f.Lacos.AddRange(furo.Contornos());
                    r.Passos.Add(f);
                }
                aba -= 2 * furo.Area() * FlangeEspessura;
                r.Previa.Add(new Laco(new[] { Seg.Circulo(new P2(0, 0), Ra) }));
            }
            else e.Lacos.AddRange(furo.Contornos());
            (flanges ? r.Linhas : r.Previa).Add(contorno);
            r.Previa.AddRange(furo.Contornos());
            r.Volume = (contorno.Area() - furo.Area()) * espessura + aba;
            return r;
        }

        public static Receita Correia(PerfilCorreia p, int z1, int z2, int n, double largura, double folga)
        {
            if (z1 < p.Min || z2 < p.Min) throw new ErroEasyCad("As polias " + p.Nome + " precisam de pelo menos " + p.Min + " dentes.");
            double r1 = p.RaioPrimitivo(z1), r2 = p.RaioPrimitivo(z2), perto = r1 + r2 - 2 * p.Pld + 0.5, total = n * p.Passo;
            double minimo = PerfilCorreia.Comprimento(r1, r2, perto);
            if (minimo > total + 1e-9)
                throw new ErroEasyCad("Os dentes não dão: a correia é curta demais para essas polias. Use pelo menos " + Math.Ceiling(minimo / p.Passo - 1e-9) + " dentes.");
            double c = PerfilCorreia.Distancia(r1, r2, perto, total);

            // linha primitiva: volta na polia 2, reta de cima, volta na polia 1, reta de baixo
            double a = Math.PI / 2 - Math.Asin((r1 - r2) / c), reta = Math.Sqrt(c * c - (r1 - r2) * (r1 - r2));
            double arco2 = 2 * a * r2, arco1 = (2 * Math.PI - 2 * a) * r1, volta = arco1 + arco2 + 2 * reta;
            P2 cima = P2.Polar(1, a), baixo = P2.Polar(1, -a), c2 = new P2(c, 0);
            Func<double, double, P2> ponto = (s, d) =>
            {
                if (s >= volta) s -= volta;
                if (s < arco2) return c2 + P2.Polar(r2 + d, -a + s / r2);
                s -= arco2;
                if (s < reta) { P2 u = c2 + (r2 + d) * cima; return u + (s / reta) * ((r1 + d) * cima - u); }
                s -= reta;
                if (s < arco1) return P2.Polar(r1 + d, a + s / r1);
                s -= arco1;
                P2 v = (r1 + d) * baixo;
                return v + (s / reta) * (c2 + (r2 + d) * baixo - v);
            };
            double fora = p.Total - p.Alt - p.Pld, R1 = r1 + fora, R2 = r2 + fora;
            var costas = new Laco(new[]
            {
                Seg.Arco(c2 + R2 * baixo, new P2(c + R2, 0), c2 + R2 * cima), Seg.Reta(c2 + R2 * cima, R1 * cima),
                Seg.Arco(R1 * cima, new P2(-R1, 0), R1 * baixo), Seg.Reta(R1 * baixo, c2 + R2 * baixo)
            });
            var r = new Receita
            {
                Nome = "Correia " + p.Nome + " " + n + "d",
                Info = "Distância entre centros: " + Geo.Num(c) + " mm\nComprimento: " + Geo.Num(total) + " mm\nA polia 1 fica na origem e a polia 2 na direção X."
            };
            var e = new Extruda { Nome = "Correia", Plano = Quadro.EixoZ, Altura = largura };
            e.Lacos.Add(costas);
            e.Lacos.Add(p.Dentes(n, volta / n, folga, ponto));
            r.Passos.Add(e);
            var centros = new Marca { Nome = "Centros das polias", Plano = Quadro.EixoZ };
            centros.Pontos.Add(new P2(0, 0));
            centros.Pontos.Add(c2);
            r.Passos.Add(centros);
            r.Previa.AddRange(e.Lacos);
            r.Volume = (e.Lacos[0].Area() - e.Lacos[1].Area()) * largura;
            return r;
        }

        public static Receita CorreiaTPU(PerfilCorreia p, int n, double largura, double folga)
        {
            double r = n * p.Passo / (2 * Math.PI), fora = r + p.Total - p.Alt - p.Pld;
            var e = new Extruda { Nome = "Correia", Plano = Quadro.EixoZ, Altura = largura };
            e.Lacos.Add(new Laco(new[] { Seg.Circulo(new P2(0, 0), fora) }));
            e.Lacos.Add(p.Dentes(n, p.Passo, folga, (s, d) => P2.Polar(r + d, s / r)));
            var rec = new Receita
            {
                Nome = "Correia TPU " + p.Nome + " " + n + "d",
                Info = "Diâmetro de fora: " + Geo.Num(2 * fora) + " mm\nComprimento: " + Geo.Num(n * p.Passo) + " mm"
            };
            rec.Passos.Add(e);
            rec.Previa.AddRange(e.Lacos);
            rec.Volume = (e.Lacos[0].Area() - e.Lacos[1].Area()) * largura;
            return rec;
        }
    }

    // ---------------------------------------------------------------------- calculadora

    public enum TipoTransmissao { Engrenagem, Correia, Corrente }

    public class Transmissao
    {
        public string Nome;
        public TipoTransmissao Tipo;
        public double Medida; // módulo ou passo, em mm

        static Transmissao T(string nome, TipoTransmissao tipo, double medida) { return new Transmissao { Nome = nome, Tipo = tipo, Medida = medida }; }

        public static readonly Transmissao[] Todas =
        {
            T("Engrenagem MOD 0,75 (REV plástico)", TipoTransmissao.Engrenagem, 0.75),
            T("Engrenagem MOD 0,8 (goBILDA e REV metal)", TipoTransmissao.Engrenagem, 0.8),
            T("Engrenagem 20DP (REV FRC)", TipoTransmissao.Engrenagem, 1.27),
            T("Correia HTD 5M (goBILDA e REV FRC)", TipoTransmissao.Correia, 5),
            T("Correia HTD 3M (goBILDA)", TipoTransmissao.Correia, 3),
            T("Correia GT2 3 mm (REV)", TipoTransmissao.Correia, 3),
            T("Correia GT2 2 mm (goBILDA)", TipoTransmissao.Correia, 2),
            T("Correia RT25 (REV FRC)", TipoTransmissao.Correia, 6.35),
            T("Correia XL 5,08 mm", TipoTransmissao.Correia, 5.08),
            T("Corrente #25 (REV)", TipoTransmissao.Corrente, 6.35),
            T("Corrente #35 (REV FRC)", TipoTransmissao.Corrente, 9.525),
            T("Corrente 8 mm (goBILDA)", TipoTransmissao.Corrente, 8)
        };

        /// <summary>Distância entre centros. n = dentes da correia ou elos da corrente (não usado em engrenagem).</summary>
        public double Distancia(int z1, int z2, int n, out double r1, out double r2)
        {
            double k = Medida;
            if (Tipo == TipoTransmissao.Engrenagem)
            {
                r1 = k * z1 / 2;
                r2 = k * z2 / 2;
                return r1 + r2;
            }
            if (Tipo == TipoTransmissao.Correia)
            {
                r1 = k * z1 / (2 * Math.PI);
                r2 = k * z2 / (2 * Math.PI);
                double perto = r1 + r2;
                if (n * k <= perto || PerfilCorreia.Comprimento(r1, r2, perto) > n * k)
                    throw new ErroEasyCad("Os dentes não dão: correia curta demais para essas polias.");
                return PerfilCorreia.Distancia(r1, r2, perto, n * k);
            }
            // fórmula da REV, a mesma do Robotech Drive
            r1 = k / (2 * Math.Sin(Math.PI / z1));
            r2 = k / (2 * Math.Sin(Math.PI / z2));
            double a = 2.0 * n - (z1 + z2), disc = a * a - 0.8105694691387022 * (z1 - z2) * (z1 - z2);
            double c = a <= 0 || disc < 0 ? 0 : k / 8 * (a + Math.Sqrt(disc));
            if (c <= r1 + r2) throw new ErroEasyCad("Corrente curta demais para essas coroas.");
            return c;
        }

        public Receita Calcula(int z1, int z2, int n, double angulo)
        {
            double r1, r2, c = Distancia(z1, z2, n, out r1, out r2);
            string info = "Distância entre centros: " + Geo.Num(c) + " mm (" + Geo.Num(c / 25.4, 3) + " in)";
            if (Tipo != TipoTransmissao.Engrenagem) info += "\nComprimento: " + Geo.Num(n * Medida) + " mm";
            var r = new Receita { Nome = "Centros", Info = info };
            if (Tipo == TipoTransmissao.Corrente && n % 2 == 1) r.Aviso = "Número ímpar de elos: precisa de um elo de emenda especial.";
            P2 o = new P2(0, 0), f = P2.Polar(c, angulo);
            var m = new Marca { Nome = "Distância entre centros", Plano = Quadro.EixoZ };
            m.Lacos.Add(new Laco(new[] { Seg.Circulo(o, r1) }));
            m.Lacos.Add(new Laco(new[] { Seg.Circulo(f, r2) }));
            m.Pontos.Add(o);
            m.Pontos.Add(f);
            r.Passos.Add(m);
            r.Previa.AddRange(m.Lacos);
            return r;
        }
    }
}
