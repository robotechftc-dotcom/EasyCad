// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Engrenagens cilíndrica, espinha de peixe e cônica (90 graus).
using System;
using System.Collections.Generic;
using System.Linq;

namespace EasyCad
{
    /// <summary>Medidas do dente evolvente.</summary>
    public class ParamDente
    {
        public double Modulo = 0.8, Pressao = 20 * Geo.Grau, Jogo = 0.1, RaioPe = 0.2, RaioTopo = 0, Addendum = 1, FolgaPe = 0.25, Deslocamento = 0;
    }

    /// <summary>Dente calculado. z pode ser fracionário (engrenagem virtual da cônica).</summary>
    public class Dente
    {
        public readonly double Z, Rp, Rb, Rt, Rr;
        /// <summary>Pé: raio do arredondamento, raio onde o flanco começa e ângulo do centro do arredondamento.</summary>
        public readonly double Rf, Ri, Ac;
        /// <summary>Topo: raio do arredondamento, raio onde o flanco termina e ângulo do centro.</summary>
        public readonly double Rft, Rs, At;
        readonly double meiaNoPrimitivo, invAlfa;

        static double Inv(double a) { return Math.Tan(a) - a; }

        /// <summary>Meia largura angular do dente no raio r (evolvente acima da base, reta radial abaixo).</summary>
        public double Meia(double r)
        {
            return meiaNoPrimitivo + invAlfa - Inv(r > Rb ? Math.Acos(Rb / r) : 0);
        }

        public Dente(double z, ParamDente d)
        {
            double m = d.Modulo, x = d.Deslocamento;
            Z = z;
            Rp = m * z / 2;
            Rb = Rp * Math.Cos(d.Pressao);
            Rt = Rp + m * (d.Addendum + x);
            Rr = Rp - m * (d.Addendum + d.FolgaPe - x);
            invAlfa = Inv(d.Pressao);
            meiaNoPrimitivo = Math.PI / (2 * z) + 2 * x * Math.Tan(d.Pressao) / z - d.Jogo / (2 * Rp);
            if (Rr <= 0) throw new ErroEasyCad("Dentes de menos para este deslocamento de perfil.");
            if (Meia(Rt) <= 0) throw new ErroEasyCad("O dente ficou pontudo. Aumente os dentes ou diminua a folga entre dentes ou o deslocamento.");
            if (Meia(Math.Max(Rb, Rr)) >= Math.PI / z) throw new ErroEasyCad("Os dentes se encostam no pé. Diminua o deslocamento de perfil.");

            // arredondamento no pé: arco tangente ao dente e ao círculo do pé; diminui se não couber no vão
            Rf = d.RaioPe;
            while (Rf > 0.005)
            {
                double K = Rr * Rr + 2 * Rr * Rf;
                Ri = K > Rb * Rb ? Math.Sqrt(Rb * Rb + Math.Pow(Math.Sqrt(Rf * Rf + K - Rb * Rb) - Rf, 2)) : Math.Sqrt(K);
                double af = Ri > Rb ? Math.Acos(Rb / Ri) : 0;
                Ac = Meia(Ri) + Math.Atan2(Rf * Math.Cos(af), Ri + Rf * Math.Sin(af));
                if (Ac <= Math.PI / z && Ri < Rp) break;
                Rf *= 0.9;
            }
            if (Rf <= 0.005) { Rf = 0; Ri = Rr; Ac = Meia(Rr); }

            // arredondamento no topo
            Rft = d.RaioTopo;
            while (Rft > 0.005)
            {
                double q = Rft * Rft + Rt * Rt - 2 * Rt * Rft - Rb * Rb;
                if (q > 0)
                {
                    Rs = Math.Sqrt(Rb * Rb + Math.Pow(Rft + Math.Sqrt(q), 2));
                    double a = Math.Acos(Rb / Rs);
                    At = Meia(Rs) - Math.Atan2(Rft * Math.Cos(a), Rs - Rft * Math.Sin(a));
                    if (At > 0 && Rs > Math.Max(Ri, Rb) && Rs < Rt) break;
                }
                Rft *= 0.9;
            }
            if (Rft <= 0.005) { Rft = 0; Rs = Rt; At = Meia(Rt); }
        }

        /// <summary>
        /// Lado de um dente centrado no ângulo "eixo", do pé até o raio final. lado = 1 fica à esquerda (anti-horário).
        /// "leva" passa cada ponto para o desenho (a cônica projeta o dente).
        /// </summary>
        public List<Seg> Lado(double eixo, int lado, double final, Func<P2, P2> leva = null)
        {
            if (leva == null) leva = p => p;
            Func<double, double, P2> em = (r, a) => leva(P2.Polar(r, eixo + lado * a));
            var s = new List<Seg>();
            P2 comeco = P2.Polar(Ri, eixo + lado * Meia(Ri));
            if (Rf > 0)
            {
                P2 c = P2.Polar(Rr + Rf, eixo + lado * Ac), pe = P2.Polar(Rr, eixo + lado * Ac);
                P2 meio = c + Rf * ((pe - c).Unit() + (comeco - c).Unit()).Unit();
                s.Add(Seg.Arco(leva(pe), leva(meio), leva(comeco)));
            }
            double ini = Math.Max(Ri, Rb);
            if (Rb - Ri > 0.001) s.Add(Seg.Reta(leva(comeco), em(Rb, Meia(Rb))));
            else if (Rb > Ri) ini = Ri;
            // a evolvente curva mais perto da base: t ao quadrado distribui melhor os arcos
            double dr = final - ini;
            s.AddRange(Geo.EmArcos(t => em(ini + dr * t * t, Meia(ini + dr * t * t)), 0, 1));
            return s;
        }

        static IEnumerable<Seg> AoContrario(IEnumerable<Seg> s) { return s.Reverse().Select(q => q.Inverte()); }

        /// <summary>Contorno completo, com um dente apontando para +Y.</summary>
        public Laco Contorno()
        {
            var l = new Laco();
            int z = (int)Math.Round(Z);
            double passo = 2 * Math.PI / z;
            for (int i = 0; i < z; i++)
            {
                double eixo = Math.PI / 2 + i * passo;
                l.Segs.AddRange(Lado(eixo, -1, Rs));
                if (Rft > 0) l.Segs.Add(Seg.ArcoCentro(P2.Polar(Rt - Rft, eixo - At), P2.Polar(Rs, eixo - Meia(Rs)), P2.Polar(Rt, eixo - At), Rft));
                l.Segs.Add(Seg.Arco(P2.Polar(Rt, eixo - At), P2.Polar(Rt, eixo), P2.Polar(Rt, eixo + At)));
                if (Rft > 0) l.Segs.Add(Seg.ArcoCentro(P2.Polar(Rt - Rft, eixo + At), P2.Polar(Rt, eixo + At), P2.Polar(Rs, eixo + Meia(Rs)), Rft));
                l.Segs.AddRange(AoContrario(Lado(eixo, 1, Rs)));
                if (passo / 2 - Ac > 1e-6)
                    l.Segs.Add(Seg.Arco(P2.Polar(Rr, eixo + Ac), P2.Polar(Rr, eixo + passo / 2), P2.Polar(Rr, eixo + passo - Ac)));
            }
            return l;
        }

        /// <summary>
        /// Vão entre dois dentes, centrado no ângulo zero e passando do topo até o raio "fora": serve de ferramenta de corte.
        /// </summary>
        public Laco Vao(double fora, Func<P2, P2> leva = null)
        {
            if (leva == null) leva = p => p;
            double meio = Math.PI / Z;
            var l = new Laco();
            // dente de baixo (em -meio): lado esquerdo dele, descendo; fundo; dente de cima: lado direito, subindo
            l.Segs.AddRange(AoContrario(Lado(-meio, 1, fora, leva)));
            if (meio - Ac > 1e-6) l.Segs.Add(Seg.Arco(leva(P2.Polar(Rr, -meio + Ac)), leva(P2.Polar(Rr, 0)), leva(P2.Polar(Rr, meio - Ac))));
            l.Segs.AddRange(Lado(meio, -1, fora, leva));
            l.Segs.Add(Seg.Reta(l.Segs[l.Segs.Count - 1].B, l.Segs[0].A));
            return l;
        }
    }

    public static class Engrenagens
    {
        static string Diametros(Dente g) { return "Diâmetro primitivo: " + Geo.Num(2 * g.Rp) + " mm\nDiâmetro externo: " + Geo.Num(2 * g.Rt) + " mm\nDiâmetro do pé: " + Geo.Num(2 * g.Rr) + " mm"; }

        public static Receita Cilindrica(ParamDente d, int z, double espessura, Furo furo)
        {
            var g = new Dente(z, d);
            furo.Verifica(g.Rr);
            var r = new Receita { Nome = "Engrenagem " + z + "d MOD " + Geo.Num(d.Modulo), Info = Diametros(g) };
            var e = new Extruda { Nome = "Engrenagem", Plano = Quadro.EixoZ, Altura = espessura };
            e.Lacos.Add(g.Contorno());
            e.Lacos.AddRange(furo.Contornos());
            r.Passos.Add(e);
            r.Previa.AddRange(e.Lacos);
            r.Volume = (e.Lacos[0].Area() - furo.Area()) * espessura;
            return r;
        }

        public static Receita EspinhaDePeixe(ParamDente d, int z, double espessura, double helice, bool espelhada, Furo furo)
        {
            d.RaioTopo = 0;
            var g = new Dente(z, d);
            furo.Verifica(g.Rr);
            var r = new Receita
            {
                Nome = "Espinha de peixe " + z + "d MOD " + Geo.Num(d.Modulo) + (espelhada ? " espelhada" : ""),
                Info = Diametros(g) + "\nPara um par, crie uma normal e outra espelhada.",
                SoPecaNova = true
            };
            var disco = new Extruda { Nome = "Disco", Plano = Quadro.EixoZ, Altura = espessura };
            disco.Lacos.Add(new Laco(new[] { Seg.Circulo(new P2(0, 0), g.Rt) }));
            r.Passos.Add(disco);

            // cada metade é um corte por loft; as seções giram conforme sobem. O corte sobra 0,5 mm em cada face.
            const double sobra = 0.5;
            double giroPorMm = (espelhada ? -1 : 1) * Math.Tan(helice) / g.Rp, h = espessura / 2;
            double giro = Math.Abs(giroPorMm) * (h + sobra);
            int n = Math.Max(3, Math.Min(9, (int)Math.Ceiling(giro / (5 * Geo.Grau)) + 1));
            var vao = g.Vao(g.Rt + 0.4 * d.Modulo);
            var c = new CortaVaos { Nome = "Dentes", Plano = Quadro.EixoZ, Quantos = z };
            double fase = Math.PI / 2 + Math.PI / z; // na face de baixo, um dente aponta para +Y, igual à cilíndrica
            Func<double, CortaVaos.Secao> em = alt =>
            {
                double sobe = alt <= h ? alt : espessura - alt, a = fase + giroPorMm * sobe;
                return new CortaVaos.Secao { Altura = alt, Contorno = vao.Muda(p => p.Gira(a)) };
            };
            c.Trechos.Add(Enumerable.Range(0, n).Select(i => em(-sobra + (h + sobra) * i / (n - 1))).ToList());
            c.Trechos.Add(Enumerable.Range(0, n).Select(i => em(h + (h + sobra) * i / (n - 1))).ToList());
            r.Passos.Add(c);
            var contorno = g.Contorno();
            r.Previa.Add(contorno);
            Fura(r, Quadro.EixoZ, furo);
            r.Previa.AddRange(furo.Contornos());
            r.Volume = (contorno.Area() - furo.Area()) * espessura;
            return r;
        }

        static void Fura(Receita r, Quadro plano, Furo furo)
        {
            if (furo.Tipo == TipoFuro.Nenhum) return;
            var f = new Fura { Nome = "Furo", Plano = plano };
            f.Lacos.AddRange(furo.Contornos());
            r.Passos.Add(f);
        }

        /// <summary>
        /// Uma cônica do par a 90 graus, com o ápice na origem. O pinhão tem o eixo em X e a coroa em Z:
        /// montando as duas com as origens juntas, os dentes já ficam engrenados.
        /// </summary>
        public static Receita Conica(ParamDente d, int z1, int z2, double face, bool pinhao, Furo furo)
        {
            double m = d.Modulo, Re = m * Math.Sqrt((double)z1 * z1 + (double)z2 * z2) / 2;
            if (face >= 0.9 * Re)
                throw new ErroEasyCad("A largura da face deve ser menor que " + Geo.Num(0.9 * Re) + " mm para esses dentes. O usual é até " + Geo.Num(Re / 3) + " mm.");
            int z = pinhao ? z1 : z2;
            double delta = Math.Atan2(z, pinhao ? z2 : z1), co = Math.Cos(delta), se = Math.Sin(delta);
            double ha = m * (d.Addendum + d.Deslocamento), hf = m * (d.Addendum + d.FolgaPe - d.Deslocamento);
            if (delta + Math.Atan((ha + 0.5 * m) / Re) > 86 * Geo.Grau)
                throw new ErroEasyCad("A diferença entre os dentes é grande demais para um par cônico. Aproxime os dois números de dentes.");
            double razao = (Re - face) / Re, minimo = razao * (Re * se - hf * co);
            furo.Verifica(minimo, pinhao ? " no pinhão" : " na coroa");

            var r = new Receita
            {
                Nome = (pinhao ? "Pinhao conico " : "Coroa conica ") + z + "d MOD " + Geo.Num(m),
                Info = "Pinhão: primitivo " + Geo.Num(m * z1) + " mm, cone " + Geo.Num(Math.Atan2(z1, z2) / Geo.Grau) + "°\n" +
                       "Coroa: primitivo " + Geo.Num(m * z2) + " mm, cone " + Geo.Num(Math.Atan2(z2, z1) / Geo.Grau) + "°\n" +
                       "Distância do cone: " + Geo.Num(Re) + " mm",
                SoPecaNova = true
            };
            var plano = pinhao ? Quadro.EixoX : Quadro.EixoZ;

            // bloco: contorno (raio, altura no eixo) girado em volta do eixo
            P2 topo = new P2(Re * se + ha * co, Re * co - ha * se), pe = new P2(Re * se - hf * co, Re * co + hf * se);
            var bloco = new Gira { Nome = "Bloco", Plano = plano.Meridiano() };
            bloco.Lacos.Add(Laco.Poligono(new[] { new P2(0, pe.Y), new P2(0, razao * pe.Y), razao * pe, razao * topo, topo, pe }));
            r.Passos.Add(bloco);

            // vão do dente: engrenagem reta virtual (Tredgold), projetada do ápice em dois planos perpendiculares ao eixo
            var virt = new Dente(z / co, new ParamDente
            {
                Modulo = m, Pressao = d.Pressao, Jogo = d.Jogo, RaioPe = d.RaioPe, RaioTopo = 0, Addendum = d.Addendum,
                FolgaPe = d.FolgaPe + 0.05, Deslocamento = d.Deslocamento // corta um pouco abaixo do pé para não sobrar lasca
            });
            double alto = pe.Y + 0.6 * m, baixo = 0.85 * razao * topo.Y;
            double fase = pinhao ? 0 : Math.PI / z; // um vão do pinhão recebe um dente da coroa
            var vao = virt.Vao(virt.Rt + 0.5 * m, p =>
            {
                double u = p.X - virt.Rp, k = alto / (Re * co - u * se);
                return new P2(k * (Re * se + u * co), k * p.Y).Gira(fase);
            });
            var c = new CortaVaos { Nome = "Dentes", Plano = plano, Quantos = z };
            double s = baixo / alto;
            c.Trechos.Add(new List<CortaVaos.Secao>
            {
                new CortaVaos.Secao { Altura = baixo, Contorno = vao.Muda(p => s * p) },
                new CortaVaos.Secao { Altura = alto, Contorno = vao }
            });
            r.Passos.Add(c);
            Fura(r, plano, furo);
            // cone maciço até o pé mais o anel dos dentes, os dois com ponta na origem
            double cheio = (1 - razao * razao * razao) * Math.PI / 3 * (pe.X * pe.X * pe.Y + Math.Abs(P2.Cruz(pe, topo)) * (pe.X + topo.X));
            r.Volume = cheio - z * VolumeDoVao(vao, alto, pe, topo, razao) - furo.Area() * (1 - razao) * pe.Y;

            // vista de frente, no diâmetro maior
            var dv = new Dente(z, new ParamDente { Modulo = m, Pressao = d.Pressao, Jogo = d.Jogo, RaioPe = d.RaioPe, Addendum = d.Addendum * co, FolgaPe = d.FolgaPe * co, Deslocamento = d.Deslocamento * co });
            r.Previa.Add(dv.Contorno());
            r.Previa.AddRange(furo.Contornos());
            return r;
        }

        /// <summary>
        /// Volume que o vão (cone com ápice na origem, contorno na altura "alto") tira do bloco da cônica:
        /// integra em faixas a parte de cada raio do cone que está dentro do bloco.
        /// </summary>
        static double VolumeDoVao(Laco vao, double alto, P2 pe, P2 topo, double razao)
        {
            var p = vao.Pontos(0.002);
            double y0 = p.Min(q => q.Y), y1 = p.Max(q => q.Y), soma = 0;
            const int faixas = 400, passos = 60;
            double dy = (y1 - y0) / faixas;
            for (int i = 0; i < faixas; i++)
            {
                double y = y0 + (i + 0.5) * dy;
                var x = new List<double>();
                for (int k = 0; k < p.Count; k++)
                {
                    P2 a = p[k], b = p[(k + 1) % p.Count];
                    if (a.Y > y != b.Y > y) x.Add(a.X + (y - a.Y) / (b.Y - a.Y) * (b.X - a.X));
                }
                x.Sort();
                for (int k = 0; k + 1 < x.Count; k += 2)
                {
                    double dx = (x[k + 1] - x[k]) / passos;
                    for (int j = 0; j < passos; j++)
                    {
                        double inclina = new P2(x[k] + (j + 0.5) * dx, y).Norma / alto; // raio por altura
                        if (inclina >= topo.X / topo.Y) continue;
                        double h = pe.Y;
                        if (inclina > pe.X / pe.Y)
                        {
                            P2 u = topo - pe;
                            h = (pe.X * u.Y - pe.Y * u.X) / (inclina * u.Y - u.X);
                        }
                        soma += Math.Pow(h / alto, 3) * dx * dy;
                    }
                }
            }
            return soma * alto / 3 * (1 - razao * razao * razao);
        }
    }
}
