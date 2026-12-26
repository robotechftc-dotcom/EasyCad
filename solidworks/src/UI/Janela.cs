// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Janela de uma ferramenta: campos à esquerda, desenho e resultado à direita.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Globalization;
using System.Linq;
using System.Windows.Forms;

namespace EasyCad
{
    public class Janela : Form
    {
        static readonly Color Vermelho = Color.FromArgb(217, 36, 42), Texto = Color.FromArgb(34, 34, 34), Suave = Color.FromArgb(110, 110, 110), Peca = Color.FromArgb(120, 144, 172);

        readonly Ferramenta ferramenta;
        readonly FaceLida face;
        readonly Valores valores;
        readonly bool pecaAberta;
        readonly Dictionary<Campo, Control[]> linhas = new Dictionary<Campo, Control[]>();
        readonly Dictionary<string, Button> grupos = new Dictionary<string, Button>();
        readonly HashSet<string> fechados = new HashSet<string>();
        readonly Panel desenho = new Quadrinho();
        readonly Label info = new Label(), aviso = new Label();
        readonly Button criar = new Button();
        readonly RadioButton nova = new RadioButton(), aberta = new RadioButton();
        readonly TableLayoutPanel tabela = new TableLayoutPanel();
        readonly Timer espera = new Timer { Interval = 180 };
        readonly ToolTip dicas = new ToolTip();

        /// <summary>Peças calculadas com os valores finais. Só vale depois de Criar.</summary>
        public List<Receita> Receitas { get; private set; }
        public Valores Valores { get { return valores; } }
        public bool EmPecaNova { get { return nova.Checked; } }

        class Quadrinho : Panel { public Quadrinho() { DoubleBuffered = true; ResizeRedraw = true; } }

        /// <param name="pecaAberta">Há uma peça aberta onde criar.</param>
        /// <param name="ondeAberta">Texto da opção de criar na peça aberta (plano, face e centro escolhidos).</param>
        public Janela(Ferramenta ferramenta, Valores valores, FaceLida face, bool pecaAberta, string ondeAberta, string resumo)
        {
            this.ferramenta = ferramenta;
            this.valores = valores;
            this.face = face;
            this.pecaAberta = pecaAberta;
            AutoScaleMode = AutoScaleMode.Dpi;
            AutoScaleDimensions = new SizeF(96, 96);
            Font = new Font("Segoe UI", 9f);
            Text = "EasyCad: " + ferramenta.Titulo;
            ClientSize = new Size(880, 600);
            MinimumSize = new Size(700, 460);
            StartPosition = FormStartPosition.CenterParent;
            ShowInTaskbar = false;
            MinimizeBox = MaximizeBox = false;
            BackColor = Color.White;
            ForeColor = Texto;

            var rodape = new FlowLayoutPanel { Dock = DockStyle.Bottom, FlowDirection = FlowDirection.RightToLeft, Height = 52, Padding = new Padding(10, 10, 10, 8), BackColor = Color.FromArgb(245, 245, 245) };
            var cancelar = new Button { Text = "Cancelar", DialogResult = DialogResult.Cancel, Size = new Size(96, 30), FlatStyle = FlatStyle.System };
            criar.Text = ferramenta == Ferramenta.TrelicaDeAlivio ? "Recortar" : ferramenta == Ferramenta.Calculadora ? "Marcar centros" : "Criar";
            criar.Size = new Size(130, 30);
            criar.FlatStyle = FlatStyle.Flat;
            criar.FlatAppearance.BorderSize = 0;
            criar.BackColor = Vermelho;
            criar.ForeColor = Color.White;
            criar.Font = new Font(Font, FontStyle.Bold);
            criar.Click += (s, e) => Confirma();
            var padroes = new Button { Text = "Valores padrão", Size = new Size(120, 30), FlatStyle = FlatStyle.System };
            padroes.Click += (s, e) => Restaura();
            rodape.Controls.Add(cancelar);
            rodape.Controls.Add(criar);
            rodape.Controls.Add(padroes);
            AcceptButton = criar;
            CancelButton = cancelar;

            var topo = new Label { Dock = DockStyle.Top, Height = 38, Padding = new Padding(14, 12, 10, 0), Text = ferramenta.Descricao + ".", ForeColor = Suave };

            var direita = new Panel { Dock = DockStyle.Fill, Padding = new Padding(6, 0, 14, 8) };
            desenho.Dock = DockStyle.Fill;
            desenho.BackColor = Color.FromArgb(250, 250, 250);
            desenho.Paint += Pinta;
            info.Dock = DockStyle.Bottom;
            info.Height = 92;
            info.Padding = new Padding(2, 8, 0, 0);
            aviso.Dock = DockStyle.Bottom;
            aviso.Height = 44;
            aviso.ForeColor = Vermelho;
            aviso.Padding = new Padding(2, 4, 0, 0);
            direita.Controls.Add(desenho);
            direita.Controls.Add(info);
            direita.Controls.Add(aviso);

            var esquerda = new Panel { Dock = DockStyle.Left, Width = 456, AutoScroll = true, Padding = new Padding(12, 0, 24, 8) };
            tabela.Dock = DockStyle.Top;
            tabela.AutoSize = true;
            tabela.ColumnCount = 2;
            tabela.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 52));
            tabela.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 48));
            esquerda.Controls.Add(tabela);
            MontaCampos(ondeAberta, resumo);

            Controls.Add(direita);
            Controls.Add(esquerda);
            Controls.Add(topo);
            Controls.Add(rodape);
            espera.Tick += (s, e) => { espera.Stop(); Calcula(); };
            Mostra();
            Calcula();
        }

        protected override void Dispose(bool tudo)
        {
            if (tudo) { espera.Dispose(); dicas.Dispose(); }
            base.Dispose(tudo);
        }

        // ------------------------------------------------------------------ campos

        void MontaCampos(string ondeAberta, string resumo)
        {
            tabela.SuspendLayout();
            if (!string.IsNullOrEmpty(resumo)) LinhaInteira(new Label { Text = resumo, AutoSize = true, ForeColor = Suave, Margin = new Padding(3, 2, 3, 8) });
            foreach (var c in ferramenta.Campos)
            {
                if (c.Grupo != null && !grupos.ContainsKey(c.Grupo))
                {
                    string g = c.Grupo;
                    if (!g.StartsWith("Furo")) fechados.Add(g);
                    var b = new Button { FlatStyle = FlatStyle.Flat, TextAlign = ContentAlignment.MiddleLeft, Height = 28, Dock = DockStyle.Fill, Margin = new Padding(0, 10, 0, 2), BackColor = Color.FromArgb(240, 240, 240), Font = new Font(Font, FontStyle.Bold) };
                    b.FlatAppearance.BorderSize = 0;
                    b.Click += (s, e) => { if (!fechados.Remove(g)) fechados.Add(g); Mostra(); };
                    grupos[g] = b;
                    LinhaInteira(b);
                }
                Control entrada = Entrada(c);
                if (c.Tipo == TipoCampo.SimNao) { LinhaInteira(entrada); linhas[c] = new[] { entrada }; continue; }
                var rotulo = new Label { Text = c.Rotulo, AutoSize = true, Anchor = AnchorStyles.Left, Margin = new Padding(3, 7, 3, 5) };
                entrada.Anchor = AnchorStyles.Left | AnchorStyles.Right;
                entrada.Margin = new Padding(3, 4, 3, 3);
                int linha = tabela.RowCount++;
                tabela.RowStyles.Add(new RowStyle(SizeType.AutoSize));
                tabela.Controls.Add(rotulo, 0, linha);
                tabela.Controls.Add(entrada, 1, linha);
                linhas[c] = new[] { rotulo, entrada };
            }
            if (ferramenta != Ferramenta.TrelicaDeAlivio)
            {
                nova.Text = "Criar numa peça nova";
                aberta.Text = "Criar na peça aberta" + (string.IsNullOrEmpty(ondeAberta) ? "" : " (" + ondeAberta + ")");
                nova.AutoSize = aberta.AutoSize = true;
                nova.Margin = new Padding(3, 12, 3, 0);
                nova.Checked = true;
                aberta.Enabled = pecaAberta;
                LinhaInteira(nova);
                LinhaInteira(aberta);
            }
            tabela.ResumeLayout();
        }

        void LinhaInteira(Control c)
        {
            int linha = tabela.RowCount++;
            tabela.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            tabela.Controls.Add(c, 0, linha);
            tabela.SetColumnSpan(c, 2);
        }

        Control Entrada(Campo c)
        {
            if (c.Tipo == TipoCampo.Lista)
            {
                var l = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList };
                l.Items.AddRange(c.Opcoes);
                l.SelectedIndex = valores.Int(c.Chave);
                l.SelectedIndexChanged += (s, e) => { valores[c.Chave] = l.SelectedIndex; Mudou(); };
                return l;
            }
            if (c.Tipo == TipoCampo.SimNao)
            {
                var m = new CheckBox { Text = c.Rotulo, AutoSize = true, Checked = valores.Sim(c.Chave), Margin = new Padding(6, 5, 3, 3) };
                m.CheckedChanged += (s, e) => { valores[c.Chave] = m.Checked ? 1 : 0; Mudou(); };
                return m;
            }
            var t = new TextBox { Text = Escreve(valores[c.Chave]) };
            dicas.SetToolTip(t, "De " + Escreve(c.Min) + " a " + Escreve(c.Max));
            t.TextChanged += (s, e) => Mudou();
            return t;
        }

        static string Escreve(double v) { return Geo.Num(v, 4); }

        /// <summary>Aceita vírgula ou ponto. Devolve false com a mensagem se o número não serve.</summary>
        static bool Le(Campo c, string texto, out double v, out string erro)
        {
            erro = null;
            bool ok = double.TryParse(texto.Trim().Replace(',', '.'), NumberStyles.AllowLeadingSign | NumberStyles.AllowDecimalPoint, CultureInfo.InvariantCulture, out v);
            if (!ok) erro = c.Rotulo + ": digite um número.";
            else if (c.Tipo == TipoCampo.Inteiro && v != Math.Round(v)) erro = c.Rotulo + ": use um número inteiro.";
            else if (v < c.Min || v > c.Max) erro = c.Rotulo + ": use de " + Escreve(c.Min) + " a " + Escreve(c.Max) + ".";
            return erro == null;
        }

        void Mudou()
        {
            Mostra();
            espera.Stop();
            espera.Start();
        }

        void Mostra()
        {
            tabela.SuspendLayout();
            foreach (var g in grupos)
            {
                g.Value.Text = (fechados.Contains(g.Key) ? "+  " : "-  ") + g.Key;
                g.Value.Visible = ferramenta.Campos.Any(c => c.Grupo == g.Key && (c.Visivel == null || c.Visivel(valores)));
            }
            foreach (var l in linhas)
            {
                bool ve = (l.Key.Visivel == null || l.Key.Visivel(valores)) && (l.Key.Grupo == null || !fechados.Contains(l.Key.Grupo));
                foreach (var c in l.Value) c.Visible = ve;
            }
            tabela.ResumeLayout();
        }

        void Restaura()
        {
            var p = ferramenta.Padroes();
            foreach (var l in linhas)
            {
                var c = l.Value[l.Value.Length - 1];
                double v = p[l.Key.Chave];
                if (c is ComboBox) ((ComboBox)c).SelectedIndex = (int)v;
                else if (c is CheckBox) ((CheckBox)c).Checked = v > 0.5;
                else c.Text = Escreve(v);
            }
        }

        // ------------------------------------------------------------------ resultado

        void Calcula()
        {
            Receitas = null;
            string erro = null;
            foreach (var l in linhas)
            {
                var c = l.Key;
                if (c.Tipo != TipoCampo.Inteiro && c.Tipo != TipoCampo.Numero || c.Visivel != null && !c.Visivel(valores)) continue;
                double v;
                string e;
                if (Le(c, l.Value[1].Text, out v, out e)) valores[c.Chave] = v;
                else if (erro == null) erro = e;
                l.Value[1].ForeColor = e == null ? Texto : Vermelho;
            }
            if (erro == null)
            {
                try { Receitas = ferramenta.Gera(valores, face); }
                catch (ErroEasyCad e) { erro = e.Message; }
                catch (Exception e)
                {
                    Registro.Anota("cálculo de " + ferramenta.Id + ": " + e);
                    erro = "Esses valores não dão uma peça válida.";
                }
            }
            info.Text = Receitas == null ? "" : Receitas[0].Info;
            aviso.Text = erro ?? (Receitas[0].Aviso ?? "");
            criar.Enabled = Receitas != null;
            criar.BackColor = criar.Enabled ? Vermelho : Color.FromArgb(200, 200, 200);
            bool soNova = Receitas != null && Receitas.Any(r => r.SoPecaNova);
            aberta.Enabled = pecaAberta && !soNova;
            if (soNova) nova.Checked = true;
            desenho.Invalidate();
        }

        void Confirma()
        {
            espera.Stop();
            Calcula();
            if (Receitas == null) return;
            DialogResult = DialogResult.OK;
        }

        void Pinta(object quem, PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            if (Receitas == null) return;
            // peças lado a lado
            float x = 0, largura = desenho.ClientSize.Width / (float)Receitas.Count;
            foreach (var r in Receitas)
            {
                Pinta(g, r, new RectangleF(x + 14, 14, largura - 28, desenho.ClientSize.Height - 28));
                x += largura;
            }
        }

        static void Pinta(Graphics g, Receita r, RectangleF area)
        {
            var c = r.Previa.Select(l => l.Pontos(0.02)).ToList();
            if (c.Count == 0 || area.Width < 10 || area.Height < 10) return;
            var todos = c.SelectMany(p => p).ToList();
            double x0 = todos.Min(p => p.X), x1 = todos.Max(p => p.X), y0 = todos.Min(p => p.Y), y1 = todos.Max(p => p.Y);
            double k = Math.Min(area.Width / Math.Max(x1 - x0, 1e-6), area.Height / Math.Max(y1 - y0, 1e-6));
            float mx = area.X + area.Width / 2, my = area.Y + area.Height / 2;
            using (var caminho = new GraphicsPath(FillMode.Alternate))
            using (var tinta = new SolidBrush(Color.FromArgb(70, Peca)))
            using (var caneta = new Pen(Color.FromArgb(60, 84, 112), 1.2f))
            {
                Func<List<P2>, PointF[]> tela = p => p.Select(q => new PointF(mx + (float)(k * (q.X - (x0 + x1) / 2)), my - (float)(k * (q.Y - (y0 + y1) / 2)))).ToArray();
                foreach (var p in c) caminho.AddPolygon(tela(p));
                g.FillPath(tinta, caminho);
                g.DrawPath(caneta, caminho);
                foreach (var l in r.Linhas) g.DrawPolygon(caneta, tela(l.Pontos(0.02)));
            }
        }
    }
}
