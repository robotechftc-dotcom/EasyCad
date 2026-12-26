// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Executa uma receita no SolidWorks: esboços, extrusões, revoluções, cortes, lofts e padrões.
using System;
using System.Collections.Generic;
using System.Linq;
using SolidWorks.Interop.sldworks;

namespace EasyCad
{
    /// <summary>Onde criar numa peça aberta: o plano ou a face escolhida. Base null = plano padrão.</summary>
    public class Lugar
    {
        public Quadro Plano;
        public object Base;
    }

    public class Desenhista
    {
        readonly ISldWorks app;
        IModelDoc2 doc;
        Lugar lugar;
        readonly List<IFeature> esconder = new List<IFeature>();

        public Desenhista(ISldWorks app) { this.app = app; }

        // ------------------------------------------------------------------ entrada

        /// <summary>Cria a receita numa peça nova.</summary>
        public void EmPecaNova(Receita r)
        {
            string modelo = app.GetUserPreferenceStringValue(8); // modelo padrão de peça
            doc = null;
            if (!string.IsNullOrEmpty(modelo) && System.IO.File.Exists(modelo)) doc = app.NewDocument(modelo, 0, 0, 0) as IModelDoc2;
            if (doc == null) doc = app.NewPart() as IModelDoc2;
            if (doc == null) throw new ErroEasyCad("O SolidWorks não abriu uma peça nova. Confira o modelo padrão de peça em Opções > Modelos padrão.");
            lugar = null;
            doc.SetTitle2(r.Nome);
            Executa(r, true);
            doc.ShowNamedView2("", 7); // isométrica
            doc.ViewZoomtofit2();
        }

        /// <summary>Cria a receita na peça aberta. Um único Ctrl+Z desfaz tudo.</summary>
        public void EmPecaAberta(Receita r, IModelDoc2 peca, Lugar onde)
        {
            doc = peca;
            lugar = onde;
            doc.Extension.StartRecordingUndoObject();
            try { Executa(r, false); }
            finally { doc.Extension.FinishRecordingUndoObject("EasyCad: " + r.Nome); }
        }

        void Executa(Receita r, bool nova)
        {
            Registro.Anota("SolidWorks " + app.RevisionNumber() + " | " + r.Nome + (nova ? " | peça nova" : " | peça aberta"));
            esconder.Clear();
            double antes = Sw.Volume(doc);
            int corposAntes = Sw.Corpos(doc).Count;
            var vista = doc.ActiveView as IModelView;
            bool banco = doc.SketchManager.AddToDB, mostra = doc.SketchManager.DisplayWhenAdded;
            if (vista != null) vista.EnableGraphicsUpdate = false;
            doc.FeatureManager.EnableFeatureTree = false;
            try
            {
                foreach (var p in r.Passos)
                {
                    Registro.Anota("  " + p.GetType().Name + " " + p.Nome);
                    if (p is Extruda) FazExtrusao((Extruda)p, nova);
                    else if (p is Gira) FazRevolucao(p);
                    else if (p is Fura) FazFuro(p);
                    else if (p is Recorta) FazRecorte((Recorta)p);
                    else if (p is CortaVaos) FazVaos((CortaVaos)p, r, nova);
                    else FazMarca((Marca)p);
                }
                Esconde();
                doc.ClearSelection2(true);
            }
            catch (Exception e)
            {
                Registro.Anota("  FALHOU: " + e);
                if (doc.SketchManager.ActiveSketch != null) doc.SketchManager.InsertSketch(true);
                throw;
            }
            finally
            {
                doc.SketchManager.AddToDB = banco;
                doc.SketchManager.DisplayWhenAdded = mostra;
                doc.FeatureManager.EnableFeatureTree = true;
                if (vista != null) vista.EnableGraphicsUpdate = true;
                doc.GraphicsRedraw2();
            }

            // confere a peça pronta com o volume calculado
            double feito = Math.Abs(Sw.Volume(doc) - antes);
            int corpos = Sw.Corpos(doc).Count - corposAntes;
            Registro.Anota("  volume " + Geo.Num(feito) + " mm³, esperado " + Geo.Num(r.Volume) + ", corpos novos " + corpos);
            bool solido = r.Passos.Any(p => p is Extruda || p is Gira);
            if (solido && corpos != 1) throw new ErroEasyCad("A peça foi criada, mas ficou com " + corpos + " corpos em vez de 1. Confira antes de usar.");
            if (r.Volume > 0 && Math.Abs(feito / r.Volume - 1) > 0.02)
                throw new ErroEasyCad("A peça foi criada, mas o volume (" + Geo.Num(feito) + " mm³) não bate com o calculado (" + Geo.Num(r.Volume) + " mm³). Confira antes de usar.");
        }

        // ------------------------------------------------------------------ planos

        /// <summary>Plano da peça que passa pela origem com a normal na direção n.</summary>
        IFeature PlanoPadrao(P3 n)
        {
            var planos = Sw.Recursos(doc).Where(f => f.GetTypeName2() == "RefPlane").Take(3).ToList();
            foreach (var f in planos)
            {
                P3 o, z;
                if (LePlano(f, out o, out z) && Math.Abs(P3.Dot(z, n)) > 0.999999 && Math.Abs(P3.Dot(o, n)) < 1e-6) return f;
            }
            // sem a transformação, vale a ordem fixa: Frontal (Z), Superior (Y), Direito (X)
            int i = Math.Abs(n.Z) > 0.9 ? 0 : Math.Abs(n.Y) > 0.9 ? 1 : 2;
            if (i >= planos.Count) throw new ErroEasyCad("Não achei os planos padrão da peça.");
            return planos[i];
        }

        public static bool LePlano(IFeature f, out P3 origem, out P3 normal)
        {
            origem = normal = new P3(0, 0, 0);
            var p = f.GetSpecificFeature2() as IRefPlane;
            var t = p == null ? null : p.Transform;
            var a = t == null ? new double[0] : Sw.Numeros((object)t.ArrayData);
            if (a.Length < 12) return false;
            normal = new P3(a[6], a[7], a[8]);
            origem = new P3(1000 * a[9], 1000 * a[10], 1000 * a[11]);
            return true;
        }

        /// <summary>Seleciona o plano do quadro, criando um plano paralelo quando ele não passa pela origem.</summary>
        void SelecionaPlano(Quadro q)
        {
            doc.ClearSelection2(true);
            if (lugar != null && lugar.Base != null)
            {
                var face = lugar.Base as IFace2;
                bool ok = face != null ? ((IEntity)face).Select4(false, null) : ((IFeature)lugar.Base).Select2(false, 0);
                if (!ok) throw new ErroEasyCad("Não consegui selecionar a face ou o plano escolhido.");
                return;
            }
            var pai = PlanoPadrao(q.N);
            double d = P3.Dot(q.O, q.N);
            if (Math.Abs(d) < 1e-7) { pai.Select2(false, 0); return; }
            foreach (int inverte in new[] { 0, 256 })
            {
                pai.Select2(false, 0);
                doc.FeatureManager.InsertRefPlane(8 | inverte, Math.Abs(d) / 1000, 0, 0, 0, 0);
                var novo = doc.Extension.GetLastFeatureAdded();
                P3 o, z;
                if (novo == null || novo.GetTypeName2() != "RefPlane") break;
                if (!LePlano(novo, out o, out z) || Math.Abs(P3.Dot(o, q.N) - d) < 1e-5)
                {
                    esconder.Add(novo);
                    doc.ClearSelection2(true);
                    novo.Select2(false, 0);
                    return;
                }
                Apaga(novo); // nasceu do outro lado
            }
            throw new ErroEasyCad("Não consegui criar um plano paralelo a " + Geo.Num(d) + " mm.");
        }

        void Apaga(IFeature f)
        {
            doc.ClearSelection2(true);
            f.Select2(false, 0);
            doc.Extension.DeleteSelection2(0);
        }

        void Esconde()
        {
            if (esconder.Count == 0) return;
            doc.ClearSelection2(true);
            foreach (var f in esconder) f.Select2(true, 0);
            doc.BlankRefGeom();
        }

        // ------------------------------------------------------------------ esboço

        class Esboco
        {
            public IFeature Recurso;
            public bool MesmoLado; // a normal do esboço aponta para o mesmo lado da normal do quadro
            public ISketchSegment Eixo;
        }

        Esboco Desenha(Quadro q, IEnumerable<Laco> lacos, string nome, IList<P2> pontos = null, bool construcao = false, double[] eixo = null)
        {
            SelecionaPlano(q);
            var sm = doc.SketchManager;
            sm.InsertSketch(true);
            var sk = sm.ActiveSketch;
            if (sk == null) throw new ErroEasyCad("O SolidWorks não abriu o esboço " + nome + ".");
            var t = Sw.Numeros((object)sk.ModelToSketchTransform.ArrayData);
            P3 o = Sw.Aplica(t, q.O), n = Sw.Aplica(t, q.O + q.N) - o;
            if (Math.Abs(o.Z) > 1e-4 || Math.Abs(Math.Abs(n.Z) - 1) > 1e-6) throw new ErroEasyCad("O esboço " + nome + " abriu no plano errado.");
            Func<P2, P2> m = p =>
            {
                P3 s = Sw.Aplica(t, q.Leva(p));
                return new P2(s.X / 1000, s.Y / 1000);
            };
            // direto no banco de dados: rápido e sem os encaixes automáticos do cursor
            sm.AddToDB = true;
            sm.DisplayWhenAdded = false;
            var e = new Esboco { MesmoLado = n.Z > 0 };
            int falhas = 0;
            Action<ISketchSegment> conta = s =>
            {
                if (s == null) falhas++;
                else if (construcao) s.ConstructionGeometry = true;
            };
            try
            {
                foreach (var l in lacos)
                    foreach (var s in l.Segs)
                    {
                        P2 a = m(s.A), b = m(s.B), c = m(s.M);
                        if (s.Tipo == TipoSeg.Circulo) conta(sm.CreateCircleByRadius(c.X, c.Y, 0, s.R / 1000));
                        else if (s.Tipo == TipoSeg.Reta) conta(sm.CreateLine(a.X, a.Y, 0, b.X, b.Y, 0));
                        else conta(sm.Create3PointArc(a.X, a.Y, 0, b.X, b.Y, 0, c.X, c.Y, 0));
                    }
                if (eixo != null)
                {
                    P2 a = m(new P2(0, eixo[0])), b = m(new P2(0, eixo[1]));
                    e.Eixo = sm.CreateCenterLine(a.X, a.Y, 0, b.X, b.Y, 0);
                }
                if (pontos != null)
                    foreach (P2 p in pontos)
                    {
                        P2 a = m(p);
                        sm.CreatePoint(a.X, a.Y, 0);
                    }
            }
            finally
            {
                sm.AddToDB = false;
                sm.DisplayWhenAdded = true;
            }
            if (falhas > 0) throw new ErroEasyCad("O SolidWorks recusou " + falhas + " traços do esboço " + nome + ".");
            sk.MergePoints(1e-7);
            e.Recurso = (IFeature)sk;
            sm.InsertSketch(true);
            doc.ClearSelection2(true);
            return e;
        }

        static T Feito<T>(T f, string nome) where T : class
        {
            if (f == null) throw new ErroEasyCad("O SolidWorks não conseguiu criar o recurso \"" + nome + "\".");
            return f;
        }

        static void Nomeia(IFeature f, string nome)
        {
            // se já existir um recurso com esse nome, fica o nome automático
            try { f.Name = nome; } catch (System.Runtime.InteropServices.COMException) { }
        }

        void Seleciona(Esboco e)
        {
            doc.ClearSelection2(true);
            e.Recurso.Select2(false, 0);
        }

        // ------------------------------------------------------------------ recursos

        void FazExtrusao(Extruda p, bool nova)
        {
            var e = Desenha(p.Plano, p.Lacos, p.Nome);
            bool inverte = !e.MesmoLado;
            for (int vez = 0; vez < 2; vez++, inverte = !inverte)
            {
                Seleciona(e);
                var f = Feito(doc.FeatureManager.FeatureExtrusion3(true, false, inverte, 0, 0, p.Altura / 1000, 0, false, false, false, false, 0, 0, false, false, false, false,
                    nova, true, true, 0, 0, false), p.Nome);
                if (vez == 1 || LadoCerto(f, p)) { Nomeia(f, p.Nome); return; }
                Registro.Anota("  extrusão saiu para o outro lado; refazendo");
                Apaga(f);
            }
        }

        /// <summary>O corpo precisa ficar do lado da normal do plano.</summary>
        static bool LadoCerto(IFeature f, Extruda p)
        {
            var faces = Sw.Lista((object)f.GetFaces());
            var corpo = faces.Length == 0 ? null : ((IFace2)faces[0]).GetBody() as IBody2;
            if (corpo == null) return true;
            P3 n = p.Plano.N;
            double x, y, z;
            if (!corpo.GetExtremePoint(n.X, n.Y, n.Z, out x, out y, out z)) return true;
            return P3.Dot(new P3(1000 * x, 1000 * y, 1000 * z) - p.Plano.O, n) > p.Altura / 2;
        }

        void FazRevolucao(Passo p)
        {
            var todos = p.Lacos.SelectMany(l => l.Pontos()).ToList();
            var e = Desenha(p.Plano, p.Lacos, p.Nome, null, false, new[] { todos.Min(q => q.Y) - 1, todos.Max(q => q.Y) + 1 });
            IFeature f = null;
            foreach (bool comEixo in new[] { true, false })
            {
                Seleciona(e);
                if (comEixo)
                {
                    if (e.Eixo == null) continue;
                    var d = ((ISelectionMgr)(object)doc.SelectionManager).CreateSelectData();
                    d.Mark = 16;
                    if (!e.Eixo.Select4(true, d)) continue;
                }
                f = doc.FeatureManager.FeatureRevolve2(true, true, false, false, false, false, 0, 0, 2 * Math.PI, 0, false, false, 0, 0, 0, 0, 0, true, true, true);
                if (f != null) break;
            }
            Nomeia(Feito(f, p.Nome), p.Nome);
        }

        IFeature Corta(Esboco e, bool umLado, bool inverte, int fim, double fundo)
        {
            Seleciona(e);
            return doc.FeatureManager.FeatureCut4(umLado, false, inverte, fim, umLado ? 0 : fim, fundo / 1000, fundo / 1000, false, false, false, false, 0, 0, false, false, false, false,
                false, true, true, false, false, false, 0, 0, false, false);
        }

        void FazFuro(Passo p)
        {
            var e = Desenha(p.Plano, p.Lacos, p.Nome);
            double antes = Sw.Volume(doc);
            // atravessa tudo nos dois sentidos; se não der, um sentido de cada vez com folga
            var f = Corta(e, false, false, 1, 0) ?? Corta(e, true, false, 9, 0) ?? Corta(e, false, false, 0, 1000);
            Feito(f, p.Nome);
            if (Sw.Volume(doc) >= antes - 1e-6) throw new ErroEasyCad("O corte \"" + p.Nome + "\" não tirou material.");
            Nomeia(f, p.Nome);
        }

        void FazRecorte(Recorta p)
        {
            var e = Desenha(p.Plano, p.Lacos, p.Nome);
            double antes = Sw.Volume(doc);
            // num esboço sobre a face, o corte entra na peça por padrão; confere pelo volume
            foreach (bool inverte in new[] { !e.MesmoLado, e.MesmoLado })
            {
                var f = Corta(e, true, inverte, p.Fundo > 0 ? 0 : 1, p.Fundo);
                if (f == null) continue;
                if (Sw.Volume(doc) < antes - 1e-6) { Nomeia(f, p.Nome); return; }
                Registro.Anota("  corte não tirou material; tentando o outro lado");
                Apaga(f);
            }
            throw new ErroEasyCad("O SolidWorks não conseguiu cortar a treliça. Tente uma célula maior, um raio menor ou menos profundidade.");
        }

        void FazVaos(CortaVaos p, Receita r, bool nova)
        {
            double bloco = Sw.Volume(doc);
            var cortes = new List<IFeature>();
            foreach (var trecho in p.Trechos)
            {
                var perfis = trecho.Select((s, i) => Desenha(p.Plano.Sobe(s.Altura), new[] { s.Contorno }, p.Nome + " " + (i + 1))).ToList();
                IFeature f = null;
                foreach (bool comPonto in new[] { true, false })
                {
                    doc.ClearSelection2(true);
                    for (int i = 0; i < perfis.Count; i++)
                    {
                        // clicar no mesmo canto de cada perfil evita que o loft torça
                        P3 c = p.Plano.Sobe(trecho[i].Altura).Leva(trecho[i].Contorno.Segs[0].A);
                        bool ok = comPonto && doc.Extension.SelectByID2(perfis[i].Recurso.Name, "SKETCH", c.X / 1000, c.Y / 1000, c.Z / 1000, i > 0, 1, null, 0);
                        if (!ok) perfis[i].Recurso.Select2(i > 0, 1);
                    }
                    f = doc.FeatureManager.InsertCutBlend(false, true, false, 1, 0, 0, false, 0, 0, 0, true, true);
                    if (f != null) break;
                }
                cortes.Add(Feito(f, p.Nome));
            }
            double porVao = bloco - Sw.Volume(doc);
            Registro.Anota("  um vão tirou " + Geo.Num(porVao) + " mm³");
            if (porVao <= 1e-6) throw new ErroEasyCad("O corte do dente não tirou material.");

            var eixo = CriaEixo(p.Plano.N);
            double esperado = bloco - p.Quantos * porVao, folga = 0.02 * bloco;
            foreach (bool geometrico in new[] { true, false })
            {
                doc.ClearSelection2(true);
                eixo.Select2(false, 1);
                foreach (var f in cortes) f.Select2(true, 4);
                var padrao = doc.FeatureManager.FeatureCircularPattern5(p.Quantos, 2 * Math.PI, false, "NULL", geometrico, true, false, false, false, false, 1, 0, "NULL", false);
                double v = Sw.Volume(doc);
                Registro.Anota("  padrão circular " + (padrao == null ? "recusado" : "feito") + ", volume " + Geo.Num(v) + ", esperado " + Geo.Num(esperado));
                if (padrao == null) continue;
                if (Math.Abs(v - esperado) < folga) { Nomeia(padrao, p.Nome); return; }
                Apaga(padrao);
            }
            throw new ErroEasyCad("O SolidWorks não conseguiu repetir os dentes em volta do eixo.");
        }

        IFeature CriaEixo(P3 n)
        {
            // o eixo é o encontro dos dois planos padrão que contêm a direção n
            var lados = new[] { new P3(1, 0, 0), new P3(0, 1, 0), new P3(0, 0, 1) }.Where(k => Math.Abs(P3.Dot(k, n)) < 0.5).ToList();
            doc.ClearSelection2(true);
            PlanoPadrao(lados[0]).Select2(false, 0);
            PlanoPadrao(lados[1]).Select2(true, 0);
            bool ok = doc.InsertAxis2(true);
            var f = doc.Extension.GetLastFeatureAdded();
            if (!ok || f == null || f.GetTypeName2() != "RefAxis") throw new ErroEasyCad("Não consegui criar o eixo da engrenagem.");
            esconder.Add(f);
            return f;
        }

        void FazMarca(Marca p) { Nomeia(Desenha(p.Plano, p.Lacos, p.Nome, p.Pontos, true).Recurso, p.Nome); }
    }
}
