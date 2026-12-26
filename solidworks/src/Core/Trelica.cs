// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Treliça de alívio: recorta uma face plana protegendo a borda, os furos, regiões, vigas e pontos.
using System;
using System.Collections.Generic;
using System.Linq;
using Clipper2Lib;

namespace EasyCad
{
    public enum Padrao { Hex, Triangulo, Quadrado, Losango, Circulo, Rasgo, Isogrid, Chevron, Cairo, Onda, Teia, Voronoi, Ramificado, Bolsao }
    public enum Canto { Redondo, Chanfro, Vivo }
    public enum Gradacao { Nenhuma, X, Y, Radial, Ponto }

    /// <summary>O que foi lido da peça, em mm, no plano da face.</summary>
    public class FaceLida
    {
        public Quadro Plano;
        public List<P2> Fora = new List<P2>();
        public List<List<P2>> Furos = new List<List<P2>>();
        /// <summary>Faces protegidas: cada uma com o contorno de fora e os de dentro.</summary>
        public List<List<List<P2>>> Regioes = new List<List<List<P2>>>();
        public List<List<P2>> Vigas = new List<List<P2>>();
        public List<P2> Pontos = new List<P2>();
    }

    public class ParamTrelica
    {
        public static readonly string[] Padroes = { "Hexágono (colmeia)", "Triângulo", "Quadrado", "Losango", "Círculo", "Rasgo", "Isogrid (hexágono e triângulo)", "Chevron",
            "Cairo (pentágonos)", "Onda", "Teia radial", "Voronoi (orgânico)", "Ramificado (orgânico)", "Bolsão único" };

        public Padrao Padrao = Padrao.Hex;
        public double Celula = 12, Parede = 1.5, Borda = 3, MargemFuro = 3, Raio = 0.8, Fundo = 3, Aspecto = 2.5;
        public bool ProtegeFuros = true, Passante = true, Parcial = true;
        public Canto Canto = Canto.Redondo;
        public int Semente = 42, Relaxa = 1;
        public double Rotacao = 0, Dx = 0, Dy = 0;
        public double MargemRegiao = 3, LarguraViga = 3, RaioPonto = 7;
        public double Densidade = 1, Forca = 0.5, Influencia = 30, AreaMinima = 2;
        public Gradacao Gradacao = Gradacao.Nenhuma;
    }

    public static class Trelica
    {
        const int MaxCelulas = 500, Casas = 4;
        const double TolArco = 0.002, TolAjuste = 0.006;

        // ------------------------------------------------------------------ polígonos (Clipper)

        static PathD Caminho(IEnumerable<P2> p) { return new PathD(p.Select(q => new PointD(q.X, q.Y))); }
        static List<P2> Pontos(PathD p) { return p.Select(q => new P2(q.x, q.y)).ToList(); }

        static PathD Orientado(IEnumerable<P2> p, bool fora = true)
        {
            var c = Caminho(p);
            if (Clipper.Area(c) > 0 != fora) c.Reverse();
            return c;
        }

        static PathsD Move(PathsD p, double d, JoinType canto = JoinType.Round, double limite = 2)
        {
            return Clipper.InflatePaths(p, d, canto, EndType.Polygon, limite, Casas, TolArco);
        }

        static PathsD Traco(List<P2> linha, double meia, EndType ponta)
        {
            return Clipper.InflatePaths(new PathsD { Caminho(linha) }, meia, JoinType.Round, ponta, 2, Casas, TolArco);
        }

        static PathsD Opera(ClipType t, PathsD a, PathsD b) { return Clipper.BooleanOp(t, a, b, FillRule.NonZero, Casas); }

        static PathsD Disco(P2 c, double r) { return new PathsD { Orientado(new Laco(new[] { Seg.Circulo(c, r) }).Pontos(TolArco)) }; }

        static double Area(PathsD p) { return p.Sum(q => Clipper.Area(q)); }

        /// <summary>Separa em pedaços: cada um com o contorno de fora primeiro e os furos depois.</summary>
        static List<PathsD> Pedacos(PathsD p)
        {
            var arvore = new PolyTreeD();
            Clipper.BooleanOp(ClipType.Union, p, null, arvore, FillRule.NonZero, Casas);
            var saida = new List<PathsD>();
            Action<PolyPathD> desce = null;
            desce = fora =>
            {
                var g = new PathsD { fora.Polygon };
                foreach (PolyPathD furo in fora)
                {
                    g.Add(furo.Polygon);
                    foreach (PolyPathD ilha in furo) desce(ilha);
                }
                saida.Add(g);
            };
            foreach (PolyPathD f in arvore) desce(f);
            return saida;
        }

        // ------------------------------------------------------------------ células do padrão

        static List<P2> MeioPlano(List<P2> p, P2 n, double limite)
        {
            var saida = new List<P2>();
            if (p.Count == 0) return saida;
            P2 antes = p[p.Count - 1];
            double da = P2.Dot(antes, n) - limite;
            foreach (P2 q in p)
            {
                double dq = P2.Dot(q, n) - limite;
                if (da <= 1e-9 != dq <= 1e-9) saida.Add(antes + (da / (da - dq)) * (q - antes));
                if (dq <= 1e-9) saida.Add(q);
                antes = q;
                da = dq;
            }
            return saida;
        }

        class Celula
        {
            public List<P2> Pts;          // polígono
            public P2 A, B;               // rasgo (ou círculo, se A = B)
            public double Raio;
            public P2 Centro { get { return Pts != null ? Geo.Centroide(Pts) : 0.5 * (A + B); } }

            /// <summary>Célula encolhida de d em cada lado e escalada em volta do centro. null se sumiu.</summary>
            public List<P2> Encolhe(double d, double escala)
            {
                P2 c = Centro;
                List<P2> p;
                if (Pts == null)
                {
                    double r = Raio - d;
                    if (r * escala < 0.1) return null;
                    if ((B - A).Norma < 1e-9) p = new Laco(new[] { Seg.Circulo(A, r) }).Pontos(TolArco);
                    else
                    {
                        P2 v = new P2(0, r), u = new P2(r, 0);
                        p = new Laco(new[] { Seg.Reta(A - v, B - v), Seg.Arco(B - v, B + u, B + v), Seg.Reta(B + v, A + v), Seg.Arco(A + v, A - u, A - v) }).Pontos(TolArco);
                    }
                }
                else
                {
                    var m = Move(new PathsD { Orientado(Pts) }, -d);
                    if (m.Count == 0) return null;
                    p = Pontos(m.OrderByDescending(q => Clipper.Area(q)).First());
                    if (Math.Abs(Geo.Area(p)) < 0.1) return null;
                }
                return p.Select(q => c + escala * (q - c)).ToList();
            }
        }

        static Celula Pol(IEnumerable<P2> p) { return new Celula { Pts = p.ToList() }; }

        static void Cabe(double n)
        {
            if (n > 4 * MaxCelulas) throw new ErroEasyCad("São células demais (" + Math.Round(n) + "). Aumente o tamanho da célula.");
        }

        static List<Celula> Celulas(ParamTrelica d, double x0, double y0, double x1, double y1, double passo)
        {
            var saida = new List<Celula>();
            double raiz3 = Math.Sqrt(3);
            var tudo = new List<P2> { new P2(x0, y0), new P2(x1, y0), new P2(x1, y1), new P2(x0, y1) };
            if (d.Padrao == Padrao.Bolsao) { saida.Add(Pol(tudo)); return saida; }
            if (d.Padrao == Padrao.Voronoi || d.Padrao == Padrao.Ramificado)
            {
                // sorteio que sempre repete para a mesma semente
                long estado = (long)d.Semente * 16807 % 2147483647;
                Func<double, double, double> sorteia = (lo, hi) =>
                {
                    estado = estado * 16807 % 2147483647;
                    return lo + (hi - lo) * estado / 2147483647;
                };
                for (int i = 0; i < 5; i++) sorteia(0, 1);
                if (d.Padrao == Padrao.Ramificado) Ramifica(saida, tudo, passo, sorteia);
                else Voronoi(saida, x0, y0, x1, y1, passo, d.Relaxa, sorteia);
                return saida;
            }
            if (d.Padrao == Padrao.Teia)
            {
                double dr = passo * 0.85, rMax = new P2(Math.Max(Math.Abs(x0), Math.Abs(x1)), Math.Max(Math.Abs(y0), Math.Abs(y1))).Norma;
                Cabe(3 * Math.Pow(rMax / passo, 2));
                double r = dr * 0.6;
                saida.Add(new Celula { Raio = r });
                int setores = 6;
                while (r < rMax)
                {
                    while (setores * 2 <= Math.Max(6, 2 * Math.PI * (r + dr / 2) / (passo * 1.1)) * 1.35) setores *= 2;
                    double a = 2 * Math.PI / setores;
                    for (int i = 0; i < setores; i++)
                        saida.Add(Pol(new Laco(new[]
                        {
                            Seg.Arco(P2.Polar(r + dr, i * a), P2.Polar(r + dr, (i + 0.5) * a), P2.Polar(r + dr, (i + 1) * a)),
                            Seg.Reta(P2.Polar(r + dr, (i + 1) * a), P2.Polar(r, (i + 1) * a)),
                            Seg.Arco(P2.Polar(r, (i + 1) * a), P2.Polar(r, (i + 0.5) * a), P2.Polar(r, i * a)),
                            Seg.Reta(P2.Polar(r, i * a), P2.Polar(r + dr, i * a))
                        }).Pontos(TolArco)));
                    r += dr;
                }
                return saida;
            }

            bool triangular = d.Padrao == Padrao.Hex || d.Padrao == Padrao.Circulo || d.Padrao == Padrao.Triangulo || d.Padrao == Padrao.Isogrid;
            double px = passo, py = passo;
            if (triangular) py = passo * raiz3 / 2;
            else if (d.Padrao == Padrao.Rasgo) px = passo * d.Aspecto;
            else if (d.Padrao == Padrao.Chevron) py = passo * 0.55;
            else if (d.Padrao == Padrao.Onda) py = passo * 0.65;
            else if (d.Padrao == Padrao.Cairo) px = py = passo * 0.72;
            int i0 = (int)Math.Floor(x0 / px) - 2, i1 = (int)Math.Ceiling(x1 / px) + 2, j0 = (int)Math.Floor(y0 / py) - 2, j1 = (int)Math.Ceiling(y1 / py) + 2;
            Cabe((i1 - i0 + 1.0) * (j1 - j0 + 1.0));
            for (int j = j0; j <= j1; j++)
                for (int i = i0; i <= i1; i++)
                {
                    bool impar = j % 2 != 0;
                    P2 o = new P2(i * px + (impar && triangular ? passo / 2 : 0), j * py);
                    Action<double, double[]> pol = (k, v) => saida.Add(Pol(Enumerable.Range(0, v.Length / 2).Select(q => o + k * new P2(v[2 * q], v[2 * q + 1]))));
                    double h = raiz3 / 2, w = 0.5 * (raiz3 - 1);
                    switch (d.Padrao)
                    {
                        case Padrao.Hex:
                            saida.Add(Pol(Enumerable.Range(0, 6).Select(k => o + P2.Polar(passo / raiz3, (30 + 60 * k) * Geo.Grau))));
                            break;
                        case Padrao.Isogrid: // dois triângulos fecham o espaço entre os hexágonos
                            saida.Add(Pol(Enumerable.Range(0, 6).Select(k => o + P2.Polar(passo / 2, 60 * k * Geo.Grau))));
                            pol(passo, new[] { 0.5, 0, 0.75, h / 2, 0.25, h / 2 });
                            pol(passo, new[] { 0.5, 0, 0.25, -h / 2, 0.75, -h / 2 });
                            break;
                        case Padrao.Triangulo:
                            pol(passo, new[] { 0, 0, 1, 0, 0.5, h });
                            pol(passo, new[] { 1, 0, 1.5, h, 0.5, h });
                            break;
                        case Padrao.Circulo:
                            saida.Add(new Celula { A = o, B = o, Raio = passo / 2 });
                            break;
                        case Padrao.Rasgo:
                            P2 meia = new P2((d.Aspecto - 1) * passo / 2, 0);
                            saida.Add(new Celula { A = o - meia, B = o + meia, Raio = passo / 2 });
                            break;
                        case Padrao.Chevron:
                            pol(passo, new[] { -0.5, 0, 0, 0.28, 0, 0.83, -0.5, 0.55 });
                            pol(passo, new[] { 0, 0.28, 0.5, 0, 0.5, 0.55, 0, 0.83 });
                            break;
                        case Padrao.Cairo:
                            if ((i + j) % 2 != 0) break;
                            pol(px, new[] { -w, 0, w, 0, 0.5, 0.5, 0, 1 - w, -0.5, 0.5 });
                            pol(px, new[] { w, 0, -w, 0, -0.5, -0.5, 0, w - 1, 0.5, -0.5 });
                            pol(px, new[] { 1, w, 0.5, 0.5, w, 0, 0.5, -0.5, 1, -w });
                            pol(px, new[] { 1, -w, 1.5, -0.5, 2 - w, 0, 1.5, 0.5, 1, w });
                            break;
                        case Padrao.Onda:
                            double sinal = impar ? -1 : 1, xi = o.X + (impar ? passo / 2 : 0);
                            Func<double, double> onda = x => 0.22 * py * Math.Cos(2 * Math.PI * x / passo);
                            var l = new Laco(Geo.EmArcos(t => new P2(xi + t * passo, o.Y + sinal * onda(xi + t * passo)), 0, 1));
                            var volta = Geo.EmArcos(t => new P2(xi + passo - t * passo, o.Y + py - sinal * onda(xi + passo - t * passo)), 0, 1);
                            l.Segs.Add(Seg.Reta(l.Segs[l.Segs.Count - 1].B, volta[0].A));
                            l.Segs.AddRange(volta);
                            l.Segs.Add(Seg.Reta(volta[volta.Count - 1].B, l.Segs[0].A));
                            saida.Add(Pol(l.Pontos(TolArco)));
                            break;
                        default:
                            pol(passo, new[] { -0.5, -0.5, 0.5, -0.5, 0.5, 0.5, -0.5, 0.5 });
                            break;
                    }
                }
            return saida;
        }

        static void Ramifica(List<Celula> saida, List<P2> tudo, double passo, Func<double, double, double> sorteia)
        {
            double alvo = passo * passo * 0.95;
            Cabe(Math.Abs(Geo.Area(tudo)) / alvo);
            var fila = new Queue<List<P2>>();
            fila.Enqueue(tudo);
            int vistas = 1;
            while (fila.Count > 0)
            {
                var p = fila.Dequeue();
                P2 c = Geo.Centroide(p);
                double sxx = 0, syy = 0, sxy = 0;
                foreach (P2 q in p)
                {
                    P2 v = q - c;
                    sxx += v.X * v.X;
                    syy += v.Y * v.Y;
                    sxy += v.X * v.Y;
                }
                P2 e = P2.Polar(1, 0.5 * Math.Atan2(2 * sxy, sxx - syy + 1e-12)), g = new P2(-e.Y, e.X);
                double lo = p.Min(q => P2.Dot(q - c, e)), comp = p.Max(q => P2.Dot(q - c, e)) - lo;
                double lo2 = p.Min(q => P2.Dot(q - c, g)), comp2 = p.Max(q => P2.Dot(q - c, g)) - lo2;
                if (comp2 > comp) { e = g; lo = lo2; comp = comp2; }
                if ((Geo.Area(p) <= alvo && comp <= passo * 1.45) || comp < passo * 0.93 || vistas > 6 * MaxCelulas) { saida.Add(Pol(p)); continue; }
                double corte = lo + sorteia(0.36, 0.64) * comp;
                P2 n = e.Gira(sorteia(-24, 24) * Geo.Grau);
                double lim = P2.Dot(c + corte * e, n);
                var a = MeioPlano(p, n, lim);
                var b = MeioPlano(p, -n, -lim);
                if (a.Count >= 3 && b.Count >= 3 && Geo.Area(a) > alvo * 0.12 && Geo.Area(b) > alvo * 0.12)
                {
                    fila.Enqueue(a);
                    fila.Enqueue(b);
                    vistas += 2;
                }
                else saida.Add(Pol(p));
            }
        }

        /// <summary>Pontos numa grade tremida; só os vizinhos próximos limitam cada célula.</summary>
        static void Voronoi(List<Celula> saida, double x0, double y0, double x1, double y1, double passo, int relaxa, Func<double, double, double> sorteia)
        {
            int nx = (int)Math.Ceiling((x1 - x0) / passo) + 2, ny = (int)Math.Ceiling((y1 - y0) / passo) + 2;
            Cabe((double)nx * ny);
            var s = new P2[nx, ny];
            for (int i = 0; i < nx; i++)
                for (int j = 0; j < ny; j++)
                {
                    double sx = sorteia(-0.42, 0.42), sy = sorteia(-0.42, 0.42);
                    s[i, j] = new P2(x0 + (i - 0.5 + sx) * passo, y0 + (j - 0.5 + sy) * passo);
                }
            for (int volta = 0; volta <= relaxa; volta++)
            {
                saida.Clear();
                var novo = (P2[,])s.Clone();
                for (int i = 0; i < nx; i++)
                    for (int j = 0; j < ny; j++)
                    {
                        P2 c = s[i, j];
                        var p = new List<P2> { new P2(x0 - passo, y0 - passo), new P2(x1 + passo, y0 - passo), new P2(x1 + passo, y1 + passo), new P2(x0 - passo, y1 + passo) };
                        for (int u = Math.Max(0, i - 2); u <= Math.Min(nx - 1, i + 2); u++)
                            for (int w = Math.Max(0, j - 2); w <= Math.Min(ny - 1, j + 2); w++)
                                if (u != i || w != j)
                                {
                                    P2 o = s[u, w];
                                    p = MeioPlano(p, o - c, (P2.Dot(o, o) - P2.Dot(c, c)) / 2);
                                }
                        if (p.Count < 3) continue;
                        novo[i, j] = Geo.Centroide(p);
                        saida.Add(Pol(p));
                    }
                s = novo;
            }
        }

        // ------------------------------------------------------------------ acabamento dos recortes

        /// <summary>Distâncias, ao longo do raio c + t*u, em que ele cruza o contorno.</summary>
        static List<double> Cruza(P2 c, P2 u, PathD p)
        {
            var t = new List<double>();
            for (int i = 0; i < p.Count; i++)
            {
                P2 a = new P2(p[i].x, p[i].y) - c, b = new P2(p[(i + 1) % p.Count].x, p[(i + 1) % p.Count].y) - c;
                double da = P2.Cruz(u, a), db = P2.Cruz(u, b);
                if (da > 0 == db > 0) continue;
                double k = P2.Dot(a + (da / (da - db)) * (b - a), u);
                if (k > 0) t.Add(k);
            }
            t.Sort();
            return t;
        }

        /// <summary>Material solto dentro de um recorte: liga com uma viga reta até a parede mais perto.</summary>
        static List<PathsD> Liga(PathsD recorte, double parede, double giro)
        {
            var fila = new Queue<PathsD>();
            var saida = new List<PathsD>();
            fila.Enqueue(recorte);
            int limite = 4 * recorte.Count + 8;
            while (fila.Count > 0)
            {
                var g = fila.Dequeue();
                double melhor = double.MaxValue;
                PathsD viga = null;
                for (int i = 1; i < g.Count; i++)
                {
                    P2 c = Geo.Centroide(Pontos(g[i]));
                    for (int k = 0; k < 4; k++)
                    {
                        P2 u = P2.Polar(1, giro + k * Math.PI / 2);
                        var sai = Cruza(c, u, g[i]);
                        if (sai.Count == 0) continue;
                        double t0 = sai[sai.Count - 1], t1 = double.MaxValue;
                        for (int j = 0; j < g.Count; j++)
                            if (j != i)
                                foreach (double t in Cruza(c, u, g[j]))
                                    if (t > t0) { t1 = Math.Min(t1, t); break; }
                        if (t1 == double.MaxValue || t1 - t0 >= melhor - 1e-6) continue;
                        melhor = t1 - t0;
                        viga = Traco(new List<P2> { c, c + (t1 + Math.Max(parede, 1)) * u }, parede / 2, EndType.Butt);
                    }
                }
                if (viga == null || limite-- <= 0) { saida.Add(g); continue; }
                foreach (var p in Pedacos(Opera(ClipType.Difference, g, viga))) fila.Enqueue(p);
            }
            return saida;
        }

        /// <summary>
        /// Arredonda os cantos com raio r (ou só limpa pontas finas, com cantos vivos). Se um pescoço fechar, as partes ficam
        /// separadas por pelo menos uma parede. O resultado nunca sai do recorte original.
        /// </summary>
        static List<PathsD> Abre(PathsD recorte, double r, bool redondo, double parede)
        {
            var saida = new List<PathsD>();
            var feitos = new PathsD();
            foreach (var parte in Pedacos(Move(recorte, -r)).OrderByDescending(Area))
            {
                var p = feitos.Count == 0 ? parte : Opera(ClipType.Difference, parte, Move(feitos, 2 * r + parede));
                foreach (var q in Pedacos(p).OrderByDescending(Area))
                {
                    if (saida.Count > 0 && Area(Opera(ClipType.Intersection, q, Move(feitos, 2 * r + parede - 0.01))) > 1e-6) continue;
                    var cheio = Move(q, r, redondo ? JoinType.Round : JoinType.Miter, 6);
                    if (!redondo) cheio = Opera(ClipType.Intersection, cheio, recorte);
                    saida.AddRange(Pedacos(cheio));
                    feitos.AddRange(q);
                }
            }
            return saida;
        }

        static List<PathsD> Acaba(PathsD recorte, ParamTrelica d)
        {
            if (d.Canto != Canto.Redondo) return Abre(recorte, Math.Min(0.1, d.Parede / 4), false, d.Parede);
            double area = Area(recorte);
            List<PathsD> melhor = new List<PathsD>();
            for (int k = 0; k < 3; k++)
            {
                var p = Abre(recorte, d.Raio / (1 << k), true, d.Parede);
                if (p.Sum(Area) > melhor.Sum(Area)) { if (melhor.Count == 0 || melhor.Sum(Area) < 0.6 * area) melhor = p; }
                if (melhor.Sum(Area) >= 0.6 * area) break;
            }
            return melhor;
        }

        /// <summary>Corta os cantos vivos a uma distância d do vértice, medida pelo contorno.</summary>
        static List<P2> Chanfra(List<P2> p, double d)
        {
            int n = p.Count;
            var canto = new List<int>();
            for (int i = 0; i < n; i++)
            {
                P2 a = p[i] - p[(i + n - 1) % n], b = p[(i + 1) % n] - p[i];
                if (Math.Abs(Math.Atan2(P2.Cruz(a, b), P2.Dot(a, b))) > 20 * Geo.Grau) canto.Add(i);
            }
            if (canto.Count < 2) return p;
            var saida = new List<P2>();
            for (int k = 0; k < canto.Count; k++)
            {
                // trecho entre dois cantos, aparado nas duas pontas
                var t = new List<P2> { p[canto[k]] };
                for (int i = canto[k]; i != canto[(k + 1) % canto.Count];)
                {
                    i = (i + 1) % n;
                    t.Add(p[i]);
                }
                double total = 0;
                for (int i = 1; i < t.Count; i++) total += (t[i] - t[i - 1]).Norma;
                double c = Math.Min(d, 0.45 * total), s = 0;
                P2 ini = t[0], fim = t[0];
                var meio = new List<P2>();
                for (int i = 1; i < t.Count; i++)
                {
                    double L = (t[i] - t[i - 1]).Norma;
                    if (s < c && s + L >= c) ini = t[i - 1] + ((c - s) / L) * (t[i] - t[i - 1]);
                    if (s < total - c && s + L >= total - c) fim = t[i - 1] + ((total - c - s) / L) * (t[i] - t[i - 1]);
                    s += L;
                    if (s > c + 1e-6 && s < total - c - 1e-6) meio.Add(t[i]);
                }
                saida.Add(ini);
                saida.AddRange(meio);
                saida.Add(fim);
            }
            return saida;
        }

        /// <summary>Transforma um polígono fino em retas e arcos.</summary>
        public static Laco Ajusta(List<P2> bruto)
        {
            var p = new List<P2>();
            foreach (P2 q in bruto) if (p.Count == 0 || (q - p[p.Count - 1]).Norma > 0.004) p.Add(q);
            while (p.Count > 3 && (p[0] - p[p.Count - 1]).Norma <= 0.004) p.RemoveAt(p.Count - 1);
            int n = p.Count;
            if (n < 3) return null;
            P2 c = Geo.Centroide(p);
            double rm = p.Average(q => (q - c).Norma);
            if (n >= 12 && p.All(q => Math.Abs((q - c).Norma - rm) < TolAjuste) &&
                Enumerable.Range(0, n).All(i => Math.Abs((0.5 * (p[i] + p[(i + 1) % n]) - c).Norma - rm) < 2 * TolAjuste))
                return new Laco(new[] { Seg.Circulo(c, rm) });

            Func<int, double> giro = i =>
            {
                P2 a = p[i] - p[(i + n - 1) % n], b = p[(i + 1) % n] - p[i];
                return Math.Abs(Math.Atan2(P2.Cruz(a, b), P2.Dot(a, b)));
            };
            var reta = new bool[n]; // aresta i -> i+1 reta de verdade, e não a corda de um arco
            int maior = 0;
            for (int i = 0; i < n; i++)
            {
                double L = (p[(i + 1) % n] - p[i]).Norma;
                reta[i] = L * Math.Min(giro(i), giro((i + 1) % n)) / 8 > TolAjuste || L > 8;
                if (L > (p[(maior + 1) % n] - p[maior]).Norma) maior = i;
            }
            reta[maior] = true;
            p = p.Skip(maior).Concat(p.Take(maior)).ToList();
            reta = reta.Skip(maior).Concat(reta.Take(maior)).ToArray();
            p.Add(p[0]);
            var l = new Laco();
            for (int i = 0; i < n;)
            {
                int j = i + 1;
                if (reta[i])
                {
                    // junta arestas quase alinhadas
                    while (j < n && reta[j] && Enumerable.Range(i + 1, j - i).All(k => Math.Abs(P2.Cruz((p[j + 1] - p[i]).Unit(), p[k] - p[i])) < 0.0015 && P2.Dot(p[k] - p[i], p[j + 1] - p[i]) > 0)) j++;
                    l.Segs.Add(Seg.Reta(p[i], p[j]));
                    i = j;
                    continue;
                }
                Seg bom = Seg.Reta(p[i], p[j]);
                for (int k = i + 2; k <= n && !reta[k - 1]; k++)
                {
                    var s = Seg.Arco(p[i], (k - i) % 2 == 0 ? p[(i + k) / 2] : MeioDoArco(p, i, k), p[k]);
                    if (!Serve(p, i, k, s)) break;
                    bom = s;
                    j = k;
                }
                l.Segs.Add(bom);
                i = j;
            }
            return l;
        }

        /// <summary>Número par de pontos: o meio do arco fica entre dois deles.</summary>
        static P2 MeioDoArco(List<P2> p, int i, int k)
        {
            int m = (i + k) / 2;
            if (k - i == 1) return 0.5 * (p[i] + p[k]);
            double r;
            var s = Seg.Arco(p[i], p[m], p[k]);
            if (s.Tipo == TipoSeg.Reta) return 0.5 * (p[i] + p[k]);
            P2 c = s.Centro(out r), u = 0.5 * (p[m] + p[m + 1]) - c;
            return c + (r / u.Norma) * u;
        }

        static bool Serve(List<P2> p, int i, int k, Seg s)
        {
            if (s.Tipo == TipoSeg.Reta)
            {
                P2 u = (s.B - s.A).Unit();
                for (int q = i + 1; q < k; q++) if (Math.Abs(P2.Cruz(u, p[q] - s.A)) > TolAjuste) return false;
                return true;
            }
            double r, soma = 0;
            P2 c = s.Centro(out r);
            double sentido = Math.Sign(P2.Cruz(s.M - s.A, s.B - s.M));
            for (int q = i; q < k; q++)
            {
                P2 a = p[q] - c, b = p[q + 1] - c;
                double t = Math.Atan2(P2.Cruz(a, b), P2.Dot(a, b));
                if (t * sentido <= 0) return false;
                soma += Math.Abs(t);
                if (Math.Abs(b.Norma - r) > TolAjuste || Math.Abs((0.5 * (a + b)).Norma - r) > 1.5 * TolAjuste) return false;
            }
            return soma < 1.6 * Math.PI;
        }

        // ------------------------------------------------------------------ treliça

        public static Receita Gera(FaceLida f, ParamTrelica d)
        {
            if (f.Fora.Count < 3) throw new ErroEasyCad("Escolha uma face plana.");
            double passo = d.Celula / Math.Sqrt(d.Densidade);
            if (d.Padrao != Padrao.Bolsao && d.Parede >= passo * 0.9) throw new ErroEasyCad("A parede precisa ser menor que a célula.");

            // 1. área livre: a face menos a borda, a volta dos furos e tudo o que for protegido
            var face = new PathsD { Orientado(f.Fora) };
            var furos = new PathsD(f.Furos.Select(q => Orientado(q)));
            var guarda = new PathsD();
            var pontos = new List<P2>(f.Pontos);
            P2 alvo = new P2(0, 0);
            if (d.Gradacao == Gradacao.Ponto)
            {
                if (pontos.Count == 0) throw new ErroEasyCad("Para a gradação perto de um ponto, selecione também um vértice ou ponto de esboço antes de abrir a treliça.");
                alvo = pontos[0];
                pontos.RemoveAt(0);
            }
            if (d.ProtegeFuros) guarda.AddRange(Move(furos, d.MargemFuro));
            foreach (var r in f.Regioes) guarda.AddRange(Move(new PathsD(r.Select((q, i) => Orientado(q, i == 0))), Math.Max(d.MargemRegiao, 0.01)));
            foreach (var v in f.Vigas) guarda.AddRange(Traco(v, d.LarguraViga / 2, EndType.Round));
            foreach (var q in pontos) guarda.AddRange(Disco(q, d.RaioPonto));
            var livre = Move(face, -d.Borda);
            if (guarda.Count > 0) livre = Opera(ClipType.Difference, livre, Opera(ClipType.Union, guarda, new PathsD()));
            if (Area(livre) < 0.1) throw new ErroEasyCad("Não sobrou área para recortar. Diminua a borda ou as margens.");

            // 2. células do padrão, no sistema da treliça (giradas e deslocadas em volta do meio da face)
            double fx0 = f.Fora.Min(q => q.X), fx1 = f.Fora.Max(q => q.X), fy0 = f.Fora.Min(q => q.Y), fy1 = f.Fora.Max(q => q.Y);
            P2 meio = new P2((fx0 + fx1) / 2, (fy0 + fy1) / 2), metade = new P2((fx1 - fx0) / 2, (fy1 - fy0) / 2), origem = meio + new P2(d.Dx, d.Dy);
            double giro = d.Rotacao * Geo.Grau + (d.Padrao == Padrao.Losango ? Math.PI / 4 : 0);
            var quinas = new[] { new P2(fx0, fy0), new P2(fx1, fy0), new P2(fx1, fy1), new P2(fx0, fy1) }.Select(q => (q - origem).Gira(-giro)).ToList();
            var lista = Celulas(d, quinas.Min(q => q.X), quinas.Min(q => q.Y), quinas.Max(q => q.X), quinas.Max(q => q.Y), passo);
            Func<P2, double> abertura = p =>
            {
                double v;
                switch (d.Gradacao)
                {
                    case Gradacao.X: v = (p.X - fx0) / (2 * metade.X); break;
                    case Gradacao.Y: v = (p.Y - fy0) / (2 * metade.Y); break;
                    case Gradacao.Radial: v = (p - meio).Norma / metade.Norma; break;
                    case Gradacao.Ponto: v = (p - alvo).Norma / d.Influencia; break;
                    default: return 1;
                }
                return 1 - d.Forca * (1 - Math.Max(0, Math.Min(1, v)));
            };

            // 3. só o que cai na área livre; depois ilhas, cantos e recortes pequenos
            var prontos = new List<PathsD>();
            foreach (var c in lista)
            {
                bool bolsao = d.Padrao == Padrao.Bolsao;
                var p = bolsao ? c.Pts : c.Encolhe(d.Parede / 2, abertura(c.Centro.Gira(giro) + origem));
                if (p == null) continue;
                var cel = new PathsD { Orientado(p.Select(q => q.Gira(giro) + origem)) };
                if (bolsao) cel = livre;
                var dentro = bolsao ? cel : Opera(ClipType.Intersection, cel, livre);
                if (dentro.Count == 0) continue;
                if (!d.Parcial && !bolsao && Area(dentro) < 0.999 * Area(cel)) continue;
                foreach (var pedaco in Pedacos(dentro))
                    foreach (var solto in Liga(pedaco, d.Parede, d.Rotacao * Geo.Grau))
                        prontos.AddRange(Acaba(solto, d).Where(q => Area(q) >= Math.Max(d.AreaMinima, 0.05)));
            }
            if (prontos.Count == 0) throw new ErroEasyCad("Nenhum recorte coube. Aumente a célula ou diminua a borda e a parede.");
            if (prontos.Count > MaxCelulas) throw new ErroEasyCad("São recortes demais (" + prontos.Count + "). O máximo é " + MaxCelulas + ": aumente o tamanho da célula.");

            var passoCorte = new Recorta { Nome = "Treliça", Plano = f.Plano, Fundo = d.Passante ? 0 : d.Fundo };
            foreach (var g in prontos)
                foreach (var q in g)
                {
                    var p = Pontos(q);
                    var l = Ajusta(d.Canto == Canto.Chanfro ? Chanfra(p, d.Raio) : p);
                    if (l != null) passoCorte.Lacos.Add(l);
                }
            var cortado = new PathsD(passoCorte.Lacos.Select(l => Orientado(l.Pontos(TolArco))));
            double areaFace = Area(face) - Area(furos), aberta = Area(Opera(ClipType.Difference, Clipper.BooleanOp(ClipType.Union, cortado, null, FillRule.EvenOdd, Casas), furos));
            var r2 = new Receita
            {
                Nome = "Treliça",
                Info = "Recortes: " + prontos.Count + "\nÁrea aberta: " + Geo.Num(100 * aberta / areaFace, 1) + "% da face"
            };
            r2.Passos.Add(passoCorte);
            r2.Previa.Add(Laco.Poligono(f.Fora));
            r2.Previa.AddRange(f.Furos.Select(q => Laco.Poligono(q)));
            r2.Previa.AddRange(passoCorte.Lacos);
            r2.Volume = d.Passante ? 0 : aberta * d.Fundo;
            return r2;
        }
    }
}
