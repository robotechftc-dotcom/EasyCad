using System; using System.Collections.Generic; using System.Drawing; using System.Linq; using System.Windows.Forms; using EasyCad;
static class Fotos {
  static IEnumerable<Control> Todos(Control c) { yield return c; foreach (Control f in c.Controls) foreach (var x in Todos(f)) yield return x; }
  static void Foto(Janela j, string arq, Action<Janela> antes = null) { j.StartPosition = FormStartPosition.Manual; j.Location = new Point(0, 0); j.Show(); if (antes != null) antes(j); var t = DateTime.Now; while ((DateTime.Now - t).TotalMilliseconds < 700) { Application.DoEvents(); System.Threading.Thread.Sleep(10); }
    using (var b = new Bitmap(j.Width, j.Height)) { using (var g = Graphics.FromImage(b)) g.CopyFromScreen(0, 0, 0, 0, b.Size); b.Save(arq); } var a = Todos(j).OfType<Button>().First(x => x.Text == "Criar" || x.Text == "Recortar" || x.Text == "Marcar centros"); Console.WriteLine(arq + " botao " + a.Enabled + " | " + string.Join(" / ", Todos(j).OfType<Label>().Where(l => l.Dock == DockStyle.Bottom).Select(l => l.Text.Replace("\n", " ; "))) + " | aberta " + string.Join(",", Todos(j).OfType<RadioButton>().Select(r => r.Enabled + ":" + r.Checked))); j.Close(); j.Dispose(); }
  static void Clica(Janela j, string g) { Todos(j).OfType<Button>().First(b => b.Text.EndsWith(g)).PerformClick(); }
  [STAThread] static void Main(string[] a) { Application.EnableVisualStyles();
    var face = new FaceLida { Plano = Quadro.EixoZ, Fora = new List<P2> { new P2(0, 0), new P2(120, 0), new P2(120, 40), new P2(60, 80), new P2(0, 80) } }; face.Furos.Add(new Laco(new[] { Seg.Circulo(new P2(60, 40), 7) }).Pontos(0.002)); face.Furos.Add(new Laco(new[] { Seg.Circulo(new P2(20, 20), 4) }).Pontos(0.002));
    foreach (var f in Ferramenta.Todas) Foto(new Janela(f, f.Padroes(), f == Ferramenta.TrelicaDeAlivio ? face : null, true, "na face selecionada", f == Ferramenta.TrelicaDeAlivio ? "Protegendo: 2 furos" : null), a[0] + "/" + f.Id + ".png");
    Foto(new Janela(Ferramenta.Cilindrica, Ferramenta.Cilindrica.Padroes(), null, false, null, null), a[0] + "/x_avancado.png", j => Clica(j, "Avançado"));
    Foto(new Janela(Ferramenta.Cilindrica, Ferramenta.Cilindrica.Padroes(), null, true, null, null), a[0] + "/x_erro.png", j => Todos(j).OfType<TextBox>().First(t => t.Text == "40").Text = "abc");
    Foto(new Janela(Ferramenta.Cilindrica, Ferramenta.Cilindrica.Padroes(), null, true, null, null), a[0] + "/x_ponto.png", j => Todos(j).OfType<TextBox>().First(t => t.Text == "10").Text = "7.5");
    Foto(new Janela(Ferramenta.Polia, Ferramenta.Polia.Padroes(), null, true, null, null), a[0] + "/x_flange.png", j => { var r = Todos(j).OfType<RadioButton>().Last(); r.Checked = true; Todos(j).OfType<CheckBox>().First().Checked = true; });
    Foto(new Janela(Ferramenta.TrelicaDeAlivio, Ferramenta.TrelicaDeAlivio.Padroes(), face, true, null, null), a[0] + "/x_voronoi.png", j => { Todos(j).OfType<ComboBox>().First().SelectedIndex = 11; Clica(j, "Gradação e densidade"); });
  } }
