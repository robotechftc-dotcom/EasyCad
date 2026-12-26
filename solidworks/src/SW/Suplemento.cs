// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Suplemento: registra-se no SolidWorks, cria os botões e abre as janelas.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using Microsoft.Win32;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swpublished;

namespace EasyCad
{
    [ComVisible(true)]
    [Guid(Id)]
    [ProgId("EasyCad.Suplemento")]
    [ClassInterface(ClassInterfaceType.AutoDispatch)]
    public class Suplemento : ISwAddin
    {
        public const string Id = "7D0B7C5E-3B1F-4E57-9C0A-26914EA5CAD1";
        const string Nome = "EasyCad", Aba = "EasyCad";
        const int Grupo = 26914;

        // a ordem dos botões é a ordem das imagens nas tiras de ícones
        static readonly Ferramenta[] Botoes = Ferramenta.Todas;
        static readonly string[] Chamadas = { "Cilindrica", "EspinhaDePeixe", "Conica", "Polia", "Correia", "CorreiaTPU", "Trelica", "Calculadora" };
        static readonly int[] Tamanhos = { 20, 32, 40, 64, 96, 128 };

        ISldWorks app;
        ICommandManager comandos;

        // ------------------------------------------------------------------ ligação com o SolidWorks

        public bool ConnectToSW(object ThisSW, int Cookie)
        {
            try
            {
                app = (ISldWorks)ThisSW;
                Registro.Anota("EasyCad " + typeof(Suplemento).Assembly.GetName().Version + " no SolidWorks " + app.RevisionNumber());
                app.SetAddinCallbackInfo2(0, this, Cookie);
                comandos = app.GetCommandManager(Cookie);
                CriaBotoes();
                return true;
            }
            catch (Exception e)
            {
                Registro.Anota("não iniciou: " + e);
                return false;
            }
        }

        public bool DisconnectFromSW()
        {
            try { if (comandos != null) comandos.RemoveCommandGroup2(Grupo, true); }
            catch (COMException e) { Registro.Anota("ao sair: " + e.Message); }
            comandos = null;
            app = null;
            GC.Collect();
            GC.WaitForPendingFinalizers();
            return true;
        }

        void CriaBotoes()
        {
            // se os botões mudaram desde a última vez, o SolidWorks precisa esquecer a barra antiga
            var ids = Enumerable.Range(0, Botoes.Length).ToArray();
            object salvos;
            bool havia = comandos.GetGroupDataFromRegistry(Grupo, out salvos);
            bool mudou = havia && !Sw.Lista(salvos).Select(Convert.ToInt32).OrderBy(i => i).SequenceEqual(ids);
            int erro = 0;
            ICommandGroup g = comandos.CreateCommandGroup2(Grupo, Nome, "Ferramentas EasyCad da Robotech", "Ferramentas EasyCad da Robotech", -1, mudou, ref erro);
            if (g == null) throw new InvalidOperationException("CreateCommandGroup2 devolveu o erro " + erro);
            string pasta = Path.Combine(Path.GetDirectoryName(typeof(Suplemento).Assembly.Location), "icones");
            g.IconList = Tamanhos.Select(t => Path.Combine(pasta, "botoes_" + t + ".png")).ToArray();
            g.MainIconList = Tamanhos.Select(t => Path.Combine(pasta, "easycad_" + t + ".png")).ToArray();
            for (int i = 0; i < Botoes.Length; i++)
                g.AddCommandItem2(Botoes[i].Titulo, -1, Botoes[i].Descricao, Botoes[i].Titulo, i, Chamadas[i], "Habilitado", ids[i], 3);
            g.HasToolbar = true;
            g.HasMenu = true;
            g.Activate();

            // aba no gerenciador de comandos, na janela de peça
            var velha = comandos.GetCommandTab(Sw.Peca, Aba);
            if (velha != null && !mudou && havia) return;
            if (velha != null) comandos.RemoveCommandTab(velha);
            var aba = comandos.AddCommandTab(Sw.Peca, Aba);
            if (aba == null) { Registro.Anota("a aba não foi criada; os botões ficam no menu EasyCad"); return; }
            aba.AddCommandTabBox().AddCommands(ids.Select(i => g.get_CommandID(i)).ToArray(), ids.Select(i => 2).ToArray()); // 2 = texto embaixo do ícone
        }

        // chamados pelo SolidWorks pelo nome
        public int Habilitado() { return 1; }
        public void Cilindrica() { Abre(Ferramenta.Cilindrica); }
        public void EspinhaDePeixe() { Abre(Ferramenta.EspinhaDePeixe); }
        public void Conica() { Abre(Ferramenta.Conica); }
        public void Polia() { Abre(Ferramenta.Polia); }
        public void Correia() { Abre(Ferramenta.Correia); }
        public void CorreiaTPU() { Abre(Ferramenta.CorreiaTPU); }
        public void Trelica() { Abre(Ferramenta.TrelicaDeAlivio); }
        public void Calculadora() { Abre(Ferramenta.Calculadora); }

        // ------------------------------------------------------------------ uma ferramenta, do clique à peça

        class Dono : IWin32Window { public IntPtr Handle { get; set; } }

        void Abre(Ferramenta f)
        {
            IWin32Window dono = null;
            try
            {
                var quadro = app.Frame() as IFrame;
                if (quadro != null) dono = new Dono { Handle = new IntPtr(quadro.GetHWndx64()) };
                var doc = app.ActiveDoc as IModelDoc2;
                bool peca = doc != null && doc.GetType() == Sw.Peca;
                if (doc != null && doc.SketchManager.ActiveSketch != null) throw new ErroEasyCad("Saia do esboço antes de usar o EasyCad.");
                bool trelica = f == Ferramenta.TrelicaDeAlivio;
                if (trelica && !peca) throw new ErroEasyCad("Abra a peça e selecione uma face plana antes de clicar em Treliça de Alívio.");
                var sel = peca ? new Selecao(doc) : null;
                if (trelica && sel.Face == null)
                    throw new ErroEasyCad("Selecione uma face plana da peça e clique de novo em Treliça de Alívio.\n\nPara proteger algo, segure Ctrl e selecione também, depois da face: outras faces, arestas ou linhas de esboço (viram vigas) e vértices ou pontos.");

                using (var j = new Janela(f, Memoria.Carrega(f), trelica ? sel.Face : null, peca, Onde(sel), trelica ? sel.Resumo : null))
                {
                    if (j.ShowDialog(dono) != DialogResult.OK) return;
                    Memoria.Guarda(f, j.Valores);
                    Registro.Anota(f.Id + " " + string.Join(" ", j.Valores.Select(v => v.Key + "=" + v.Value.ToString(System.Globalization.CultureInfo.InvariantCulture))));
                    var cursor = Cursor.Current;
                    Cursor.Current = Cursors.WaitCursor;
                    try { Cria(j, doc, sel, trelica, quadro); }
                    finally { Cursor.Current = cursor; }
                }
            }
            catch (ErroEasyCad e) { Avisa(dono, e.Message, MessageBoxIcon.Warning); }
            catch (Exception e)
            {
                Registro.Anota("erro em " + f.Id + ": " + e);
                Avisa(dono, "Algo deu errado: " + e.Message + "\n\nO registro está em:\n" + Registro.Arquivo, MessageBoxIcon.Error);
            }
        }

        void Cria(Janela j, IModelDoc2 doc, Selecao sel, bool trelica, IFrame quadro)
        {
            var d = new Desenhista(app);
            double antes = trelica ? Sw.Volume(doc) : 0;
            foreach (var r in j.Receitas)
            {
                if (trelica) d.EmPecaAberta(r, doc, sel.LugarDaFace);
                else if (j.EmPecaNova) d.EmPecaNova(r);
                else
                {
                    foreach (var p in r.Passos) p.Plano = sel.Lugar.Plano;
                    d.EmPecaAberta(r, doc, sel.Lugar);
                }
            }
            string fim = "EasyCad: " + string.Join(" e ", j.Receitas.Select(r => r.Nome)) + (j.Receitas.Count > 1 ? " criados." : " pronto.");
            if (trelica && antes > 0) fim = "EasyCad: peça " + Geo.Num(100 * (1 - Sw.Volume(doc) / antes), 1) + "% mais leve.";
            if (quadro != null) quadro.SetStatusBarText(fim);
        }

        static string Onde(Selecao s)
        {
            if (s == null) return null;
            return s.Lugar.Base is IFace2 ? "na face selecionada" : s.Lugar.Base != null ? "no plano selecionado" : "no Plano Frontal";
        }

        static void Avisa(IWin32Window dono, string texto, MessageBoxIcon icone) { MessageBox.Show(dono, texto, "EasyCad", MessageBoxButtons.OK, icone); }

        // ------------------------------------------------------------------ registro no Windows (RegAsm)

        const string ChaveMaquina = @"SOFTWARE\SolidWorks\Addins\{" + Id + "}", ChaveUsuario = @"Software\SolidWorks\AddInsStartup\{" + Id + "}";

        [ComRegisterFunction]
        public static void Registra(Type t)
        {
            using (var k = Registry.LocalMachine.CreateSubKey(ChaveMaquina))
            {
                k.SetValue(null, 0);
                k.SetValue("Title", Nome);
                k.SetValue("Description", "Engrenagens, polias, correias e treliça de alívio para FTC. Robotech FTC 26914");
            }
            using (var k = Registry.CurrentUser.CreateSubKey(ChaveUsuario)) k.SetValue(null, 1);
        }

        [ComUnregisterFunction]
        public static void Remove(Type t)
        {
            Registry.LocalMachine.DeleteSubKey(ChaveMaquina, false);
            Registry.CurrentUser.DeleteSubKey(ChaveUsuario, false);
        }
    }
}
