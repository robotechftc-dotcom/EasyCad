// SolidWorks de mentira: guarda planos, esboços, seleção e recursos, e reclama de qualquer uso errado.
using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq; using System.Reflection; using System.Text;
using SolidWorks.Interop.sldworks; using EasyCad;

public interface FRec : Feature, IRefPlane, Sketch { }
public interface FFace : Face2, IEntity { }
public interface FSeg : SketchSegment, ISketchLine { }
public class Px : DispatchProxy {
  public Dictionary<string, Func<object[], object>> M; public string Nome; public object Dono;
  protected override object Invoke(MethodInfo m, object[] a) { if (M.TryGetValue(m.Name, out var f)) return f(a); if (m.Name.StartsWith("set_") ) return null; throw new Exception("simulado: " + Nome + "." + m.Name + " não previsto"); }
  public static T Cria<T>(string n, Dictionary<string, Func<object[], object>> m, object dono = null) { object o = Create<T, Px>(); ((Px)o).M = m; ((Px)o).Nome = n; ((Px)o).Dono = dono; return (T)o; }
}
class Rec { public string Tipo, Nome; public double[] T; public List<double[]> Segs = new List<double[]>(); public FRec P; public bool Oculto; public List<string> Uso = new List<string>(); }
class Falso {
  static readonly CultureInfo I = CultureInfo.InvariantCulture;
  public List<Rec> F = new List<Rec>(); public List<(object o, int m)> Sel = new(); public Rec Ativo; public double Vol; public List<double> VolExtr = new();
  public List<string> Ops = new List<string>(); public bool AddDb; public IModelDoc2 Doc; public ISldWorks App; public int Corpos; public bool ExtInverte, RefVira, CorteVira; public double PorVao = 5; public object Faces;
  int k; public double VolumeAlvo;
  static void Exige(bool c, string m) { if (!c) throw new Exception("USO ERRADO: " + m); }
  Rec Novo(string tipo, string nome) {
    var r = new Rec { Tipo = tipo, Nome = nome };
    r.P = Px.Cria<FRec>("Recurso " + nome, new() {
      ["get_Name"] = a => r.Nome, ["set_Name"] = a => { Exige(!F.Any(f => f != r && f.Nome == (string)a[0]), "nome repetido " + a[0]); r.Nome = (string)a[0]; return null; }, ["GetTypeName2"] = a => r.Tipo, ["GetSpecificFeature2"] = a => r.P,
      ["get_Transform"] = a => Trf(r.T), ["get_ModelToSketchTransform"] = a => Trf(Inv(r.T)), ["Select2"] = a => { if (!(bool)a[0]) Sel.Clear(); Sel.Add((r, (int)a[1])); return true; },
      ["GetNextFeature"] = a => { int i = F.IndexOf(r); return i + 1 < F.Count ? F[i + 1].P : null; }, ["MergePoints"] = a => true, ["GetFaces"] = a => new object[] { Px.Cria<FFace>("face", new() { ["GetBody"] = b => Corpo(r) }) } }, r);
    F.Add(r); return r; }
  public Rec UltExt; 
  Body2 Corpo(Rec r) => Px.Cria<Body2>("corpo", new() { ["GetExtremePoint"] = a => { double s = r.Uso.Contains("inv") ? -1 : 1; var t = r.T; double nd = (double)a[0]*t[6]+(double)a[1]*t[7]+(double)a[2]*t[8]; double h = double.Parse(r.Uso[0], I); double al = Math.Max(0, nd * s * h); 
      a[3] = t[9] + (double)a[0]*al; a[4] = t[10] + (double)a[1]*al; a[5] = t[11] + (double)a[2]*al; return true; }, ["GetMassProperties"] = a => new double[] { 0, 0, 0, Vol / 1e9 / Math.Max(1, Corpos) } });
  static MathTransform Trf(double[] t) => Px.Cria<MathTransform>("transf", new() { ["get_ArrayData"] = a => t.Concat(new double[] { 1, 0, 0, 0 }).ToArray() });
  static double[] Inv(double[] t) { var r = new double[12]; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) r[3 * i + j] = t[3 * j + i]; for (int j = 0; j < 3; j++) r[9 + j] = -(t[9] * r[j] + t[10] * r[3 + j] + t[11] * r[6 + j]); return r; }
  string Esb(Rec s) => "{\"T\":[" + string.Join(",", s.T.Select(x => x.ToString("R", I))) + "],\"segs\":[" + string.Join(",", s.Segs.Select(q => "[" + string.Join(",", q.Select(x => x.ToString("R", I))) + "]")) + "]}";
  Rec SoEsboco(string op, int marca) { var l = Sel.Where(x => x.m == marca && (x.o as Rec)?.Tipo == "ProfileFeature").Select(x => (Rec)x.o).ToList(); Exige(l.Count == 1, op + " precisa de 1 esboço selecionado, tem " + l.Count); Exige(Ativo == null, op + " com esboço aberto"); return l[0]; }
  Rec Op(string tipo, string json) { Ops.Add("{\"tipo\":\"" + tipo + "\"," + json + "}"); Sel.Clear(); return Novo(tipo, tipo + (++k)); }
  FSeg Seg(params double[] v) { Exige(Ativo != null && AddDb, "desenhar sem esboço ou sem AddToDB"); foreach (var x in v.Skip(1)) Exige(Math.Abs(x) < 1, "coordenada fora de escala (m?) " + x); Ativo.Segs.Add(v); var dono = Ativo; int ix = Ativo.Segs.Count - 1;
    FSeg s = null; s = Px.Cria<FSeg>("traço", new() { ["set_ConstructionGeometry"] = a => { v[0] = 9; return null; }, ["Select4"] = a => { if (!(bool)a[0]) Sel.Clear(); Sel.Add((s, a[1] == null ? 0 : ((SelectData)a[1]).Mark)); return true; } }, dono); return s; }
  public Falso() {
    foreach (var (n, t) in new[] { ("Plano frontal", new double[] { 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0 }), ("Plano superior", new double[] { 1, 0, 0, 0, 0, -1, 0, 1, 0, 0, 0, 0 }), ("Plano direito", new double[] { 0, 0, -1, 0, 1, 0, 1, 0, 0, 0, 0, 0 }) }) Novo("RefPlane", n).T = t;
    var sk = Px.Cria<SketchManager>("SketchManager", new() { ["get_AddToDB"] = a => AddDb, ["set_AddToDB"] = a => { AddDb = (bool)a[0]; return null; }, ["get_DisplayWhenAdded"] = a => true, ["get_ActiveSketch"] = a => Ativo?.P,
      ["InsertSketch"] = a => { if (Ativo != null) { if (Ativo.Segs.Count == 0) F.Remove(Ativo); Ativo = null; } else { Exige(Sel.Count == 1, "abrir esboço precisa de 1 plano"); var o = Sel[0].o; double[] t = o is Rec r ? r.T : FaceT; Exige(t != null, "plano sem transformação"); Ativo = Novo("ProfileFeature", "Esboço" + (++k)); Ativo.T = t; } Sel.Clear(); return null; },
      ["CreateLine"] = a => Seg(0, (double)a[0], (double)a[1], 0, 0, (double)a[3], (double)a[4], 0), ["CreateCenterLine"] = a => Seg(8, (double)a[0], (double)a[1], 0, 0, (double)a[3], (double)a[4], 0),
      ["Create3PointArc"] = a => Seg(1, (double)a[0], (double)a[1], (double)a[6], (double)a[7], (double)a[3], (double)a[4], 0), ["CreateCircleByRadius"] = a => Seg(2, 0, 0, (double)a[0], (double)a[1], 0, 0, (double)a[3]), ["CreatePoint"] = a => { Exige(Ativo != null, "ponto sem esboço"); Ativo.Uso.Add("ponto " + ((double)a[0] * 1000).ToString("0.###", I) + "," + ((double)a[1] * 1000).ToString("0.###", I)); return null; } });
    var fm = Px.Cria<FeatureManager>("FeatureManager", new() {
      ["InsertRefPlane"] = a => { Exige(Sel.Count == 1, "plano paralelo precisa de 1 plano"); var b = (Rec)Sel[0].o; int c = (int)a[0]; double d = (double)a[1]; Exige(d > 0 && (c & 255) == 8, "distância"); if ((c & 256) != 0 ^ RefVira) d = -d; var t = (double[])b.T.Clone(); for (int i = 0; i < 3; i++) t[9 + i] += d * t[6 + i]; var r = Novo("RefPlane", "Plano" + (++k)); r.T = t; Sel.Clear(); return r.P; },
      ["FeatureExtrusion3"] = a => { var s = SoEsboco("extrusão", 0); bool inv = (bool)a[2] ^ ExtInverte; double h = (double)a[5]; var r = Op("Extruda", $"\"e\":{Esb(s)},\"h\":{(inv ? -h : h).ToString("R", I)}"); r.T = s.T; r.Uso.Add(h.ToString("R", I)); if (inv) r.Uso.Add("inv"); if (!((bool)a[17] && Corpos > 0)) Corpos++; Vol += VolExtr.Count > 0 ? VolExtr[0] : VolumeAlvo; if (VolExtr.Count > 0) VolExtr.RemoveAt(0); return r.P; },
      ["FeatureRevolve2"] = a => { var s = SoEsboco("revolução", 0); var ax = Sel.Where(x => x.m == 16).ToList(); Exige(ax.Count == 1 && ((Px)ax[0].o).Dono == s, "revolução sem eixo do próprio esboço"); Exige(Math.Abs((double)a[8] - 2 * Math.PI) < 1e-9, "volta inteira"); var r = Op("Gira", $"\"e\":{Esb(s)}"); if (Corpos == 0) Corpos = 1; Vol += VolExtr[0]; VolExtr.RemoveAt(0); return r.P; },
      ["FeatureCut4"] = a => { var s = SoEsboco("corte", 0); bool um = (bool)a[0]; int fim = (int)a[3]; bool inv = (bool)a[2]; double d = um ? (inv ^ CorteVira ? 1 : -1) : 0; var r = Op("Corta", $"\"e\":{Esb(s)},\"lado\":{d},\"fundo\":{(fim == 0 ? (double)a[5] : 0).ToString("R", I)}"); if (um && d > 0) { return r.P; } Vol -= VolExtr[0]; VolExtr.RemoveAt(0); return r.P; },
      ["InsertCutBlend"] = a => { Exige(Ativo == null, "loft com esboço aberto"); var l = Sel.Select(x => (Rec)x.o).ToList(); Exige(l.Count >= 2 && Sel.All(x => x.m == 1), "loft precisa de perfis com marca 1"); var r = Op("Loft", "\"p\":[" + string.Join(",", l.Select(Esb)) + "]"); Vol -= PorVao; return r.P; },
      ["FeatureCircularPattern5"] = a => { Exige(Sel.Count(x => x.m == 1 && ((Rec)x.o).Tipo == "RefAxis") == 1, "padrão sem eixo"); var c = Sel.Where(x => x.m == 4).ToList(); Exige(c.Count >= 1 && c.All(x => ((Rec)x.o).Tipo == "Loft"), "padrão sem cortes"); var ei = (Rec)Sel.First(x => x.m == 1).o; int n = (int)a[0]; var r = Op("Padrao", $"\"n\":{n},\"cortes\":{c.Count},\"eixo\":[{string.Join(",", ei.T.Select(x => x.ToString(I)))}]"); if ((bool)a[4] && RecusaGeo) { return r.P; } Vol -= (n - 1) * PorVao * c.Count; return r.P; } });
    var ext = Px.Cria<ModelDocExtension>("Extension", new() { ["GetLastFeatureAdded"] = a => F.Last().P, ["StartRecordingUndoObject"] = a => null, ["FinishRecordingUndoObject"] = a => true,
      ["DeleteSelection2"] = a => { foreach (var (o, m) in Sel) { var r = (Rec)o; Exige(F.Last() == r, "apagar só o último"); F.Remove(r); if (r.Tipo == "Extruda") { Vol = 0; Corpos--; VolExtr.Clear(); } if (r.Tipo != "RefPlane") Ops.RemoveAt(Ops.Count - 1); } Sel.Clear(); return true; },
      ["SelectByID2"] = a => { var r = F.FirstOrDefault(f => f.Nome == (string)a[0]); Exige(r != null && (string)a[1] == "SKETCH", "SelectByID2"); 
          // o ponto clicado precisa estar mesmo no esboço
          var t = Inv(r.T); double x = (double)a[2], y = (double)a[3], z = (double)a[4]; double sx = x*t[0]+y*t[3]+z*t[6]+t[9], sy = x*t[1]+y*t[4]+z*t[7]+t[10], sz = x*t[2]+y*t[5]+z*t[8]+t[11]; Exige(Math.Abs(sz) < 1e-9 && Math.Abs(sx - r.Segs[0][1]) + Math.Abs(sy - r.Segs[0][2]) < 1e-9, "clique fora do perfil");
          if (!(bool)a[5]) Sel.Clear(); Sel.Add((r, (int)a[6])); return true; } });
    Doc = Px.Cria<ModelDoc2>("Doc", new() { ["get_SketchManager"] = a => sk, ["get_FeatureManager"] = a => fm, ["get_Extension"] = a => ext, ["get_ActiveView"] = a => null, ["FirstFeature"] = a => F[0].P, ["ClearSelection2"] = a => { Sel.Clear(); return null; }, ["SetTitle2"] = a => true, ["ShowNamedView2"] = a => null, ["ViewZoomtofit2"] = a => null, ["GraphicsRedraw2"] = a => null,
      ["BlankRefGeom"] = a => { foreach (var (o, m) in Sel) ((Rec)o).Oculto = true; return null; }, ["get_SelectionManager"] = a => Mgr,
      ["InsertAxis2"] = a => { Exige(Sel.Count == 2, "eixo precisa de 2 planos"); var p = Sel.Select(x => ((Rec)x.o).T).ToList(); var d = P3.Cruz(new P3(p[0][6], p[0][7], p[0][8]), new P3(p[1][6], p[1][7], p[1][8])); var r = Novo("RefAxis", "Eixo" + (++k)); r.T = new[] { d.X, d.Y, d.Z }; Sel.Clear(); return true; } });
    var peca = Doc; Doc = Px.Cria<FDoc>("Doc", ((Px)(object)peca).M); ((Px)(object)Doc).M["GetBodies2"] = a => Corpos == 0 ? null : Enumerable.Range(0, Corpos).Select(i => (object)Corpo(new Rec())).ToArray();
    App = Px.Cria<ISldWorks>("App", new() { ["GetUserPreferenceStringValue"] = a => "", ["NewPart"] = a => Doc, ["RevisionNumber"] = a => "31.0.0" });
  }
  public bool RecusaGeo; public double[] FaceT; public object Mgr = Px.Cria<SelectionMgr>("Mgr", new() { ["CreateSelectData"] = a => { int mk = 0; return Px.Cria<SelectData>("SelData", new() { ["set_Mark"] = b => { mk = (int)b[0]; return null; }, ["get_Mark"] = b => mk }); } });
}
public interface FDoc : ModelDoc2, IPartDoc { }
static class Prova {
  static int falhas, n; static void Ok(bool c, string m) { n++; if (!c) { falhas++; Console.WriteLine("FALHOU " + m); } }
  static P2 Arco(double cx, double cy, double r, double a) => new P2(cx + r * Math.Cos(a), cy + r * Math.Sin(a));
  static void Main(string[] arg) {
    Directory.CreateDirectory(arg[0]); int k = 0; var ci = CultureInfo.InvariantCulture;
    void Roda(string nome, Receita r, Action<Falso> muda = null, bool aberta = false, Lugar lug = null) {
      var f = new Falso { VolumeAlvo = r.Volume }; double bloco = 0;
      if (r.Passos.Any(p => p is CortaVaos)) { var cv = (CortaVaos)r.Passos.First(p => p is CortaVaos); bloco = r.Volume + 7 + cv.Quantos * f.PorVao * cv.Trechos.Count; f.VolExtr = new() { bloco, 7 }; if (!r.Passos.Any(p => p is Fura)) f.VolExtr[0] = bloco - 7; }
      else if (r.Passos.Any(p => p is Gira)) f.VolExtr = new() { r.Volume + 7 - 20, 10, 10, 7 }; else if (r.Passos.Any(p => p is Recorta)) { f.Vol = 10000; f.Corpos = 1; f.VolExtr = new() { 500 }; }
      muda?.Invoke(f);
      try { var d = new Desenhista(f.App); if (aberta) d.EmPecaAberta(r, f.Doc, lug); else d.EmPecaNova(r); Ok(f.Ativo == null && !f.AddDb, nome + ": esboço ficou aberto"); Ok(f.F.Where(q => q.Nome.StartsWith("Plano") && q.Tipo == "RefPlane").Skip(3).All(q => q.Oculto), nome + ": plano auxiliar visível"); }
      catch (Exception e) { Ok(false, nome + ": " + (e is ErroEasyCad ? e.Message : e.ToString())); }
      if (arg.Length > 1) return; string js = "{\"nome\":" + System.Text.Json.JsonSerializer.Serialize(nome) + ",\"volume\":" + r.Volume.ToString("R", ci) + ",\"ops\":[" + string.Join(",", f.Ops) + "]}"; File.WriteAllText(Path.Combine(arg[0], (k++).ToString("00") + ".json"), js);
      Console.WriteLine(nome + ": " + string.Join(" ", f.Ops.Select(o => o.Split('"')[3])) + (f.F.SelectMany(q => q.Uso).Any(u => u.StartsWith("ponto")) ? " | " + string.Join(" ; ", f.F.SelectMany(q => q.Uso).Where(u => u.StartsWith("ponto"))) : "")); }
    List<Receita> G(Ferramenta fe, params (string, double)[] m) { var v = fe.Padroes(); foreach (var (a, b) in m) v[a] = b; return fe.Gera(v, null); }
    Roda("cilindrica", G(Ferramenta.Cilindrica, ("dentes", 20))[0]); Roda("cilindrica extrusão invertida", G(Ferramenta.Cilindrica, ("dentes", 20))[0], f => f.ExtInverte = true);
    Roda("espinha", G(Ferramenta.EspinhaDePeixe, ("dentes", 12), ("furo", 1))[0]); Roda("espinha plano virado", G(Ferramenta.EspinhaDePeixe, ("dentes", 12), ("furo", 1))[0], f => { f.RefVira = true; f.RecusaGeo = true; });
    foreach (var r in G(Ferramenta.Conica)) Roda(r.Nome, r);
    Roda("polia flange", G(Ferramenta.Polia, ("flange", 1))[0]); Roda("polia", G(Ferramenta.Polia)[0]); Roda("correia", G(Ferramenta.Correia)[0]); Roda("tpu", G(Ferramenta.CorreiaTPU)[0]);
    Roda("calculadora", G(Ferramenta.Calculadora, ("angulo", 30))[0]);

    // seleção: face inclinada com furo, aresta com sentido invertido, viga, ponto de esboço num plano girado
    P3 nn = new P3(0.6, 0, 0.8), o0 = new P3(10, 5, 20); var q0 = Sw.QuadroDe(o0, nn);
    double[] A(P3 p) => new[] { p.X / 1000, p.Y / 1000, p.Z / 1000 };
    Edge Reta(P2 a, P2 b, bool inv) { double L = (b - a).Norma / 1000; Func<double, P3> em = u => q0.Leva(a + ((inv ? -u : u) / L) * (b - a)); 
      var cd = Px.Cria<CurveParamData>("param", new() { ["get_UMinValue"] = x => 0.0, ["get_UMaxValue"] = x => L, ["get_StartPoint"] = x => A(q0.Leva(a)), ["get_EndPoint"] = x => A(q0.Leva(b)) });
      return Px.Cria<Edge>("aresta", new() { ["GetCurveParams3"] = x => cd, ["GetCurve"] = x => Px.Cria<Curve>("curva", new() { ["IsLine"] = y => true, ["IsCircle"] = y => false, ["Evaluate2"] = y => A(em((double)y[0])) }) }); }
    Edge Circ(P2 c, double r, double g0, double g1, bool inv) { Func<double, P3> em = u => q0.Leva(Arco(c.X, c.Y, r, inv ? -u : u)); double u0 = g0, u1 = g1;
      var cd = Px.Cria<CurveParamData>("param", new() { ["get_UMinValue"] = x => u0, ["get_UMaxValue"] = x => u1, ["get_StartPoint"] = x => A(q0.Leva(Arco(c.X, c.Y, r, g0))), ["get_EndPoint"] = x => A(q0.Leva(Arco(c.X, c.Y, r, g1))) });
      return Px.Cria<Edge>("aresta", new() { ["GetCurveParams3"] = x => cd, ["GetCurve"] = x => Px.Cria<Curve>("curva", new() { ["IsLine"] = y => false, ["IsCircle"] = y => true, ["get_CircleParams"] = y => new double[] { 0, 0, 0, 0, 0, 1, r / 1000 }, ["Evaluate2"] = y => A(em((double)y[0])) }) }); }
    FFace Face(params Edge[][] loops) { FFace fc = null; fc = Px.Cria<FFace>("face", new() { ["GetSurface"] = x => Px.Cria<Surface>("sup", new() { ["IsPlane"] = y => true, ["get_PlaneParams"] = y => new[] { -nn.X, -nn.Y, -nn.Z, A(o0)[0], A(o0)[1], A(o0)[2] } }), ["get_Normal"] = x => new[] { nn.X, nn.Y, nn.Z },
        ["GetLoops"] = x => loops.Select(l => (object)Px.Cria<Loop2>("laço", new() { ["GetEdges"] = y => l.Cast<object>().ToArray() })).ToArray(), ["Select4"] = x => true }); return fc; }
    // contorno em D: reta, reta, meia volta, reta; fora de ordem
    var face = Face(new[] { Circ(new P2(30, 20), 4, 0, 2 * Math.PI, false) }, new[] { Reta(new P2(80, 0), new P2(0, 0), true), Circ(new P2(80, 20), 20, -Math.PI / 2, Math.PI / 2, false), Reta(new P2(0, 0), new P2(0, 40), false), Reta(new P2(0, 40), new P2(80, 40), false) });
    var viga = Reta(new P2(0, 0), new P2(80, 40), false);
    var skT = new double[] { 0, 0, -1, 0, 1, 0, 1, 0, 0, 0.01, 0, 0 }; // esboço no plano direito, a 10 mm
    var sket = Px.Cria<Sketch>("esboço", new() { ["Is3D"] = x => false, ["get_ModelToSketchTransform"] = x => Px.Cria<MathTransform>("t", new() { ["get_ArrayData"] = y => { var t = skT; var r = new double[16]; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) r[3 * i + j] = t[3 * j + i]; for (int j = 0; j < 3; j++) r[9 + j] = -(t[9] * r[j] + t[10] * r[3 + j] + t[11] * r[6 + j]); r[12] = 1; return r; } }) });
    var pt = Px.Cria<SketchPoint>("ponto", new() { ["GetSketch"] = x => sket, ["get_X"] = x => -0.020, ["get_Y"] = x => 0.012, ["get_Z"] = x => 0.0 }); // = (10, 12, 20) no modelo
    var itens = new (int, object)[] { (2, face), (1, viga), (11, pt) };
    var fs = new Falso(); fs.Mgr = Px.Cria<SelectionMgr>("Mgr", new() { ["GetSelectedObjectCount2"] = x => itens.Length, ["GetSelectedObjectType3"] = x => itens[(int)x[0] - 1].Item1, ["GetSelectedObject6"] = x => itens[(int)x[0] - 1].Item2 });
    var sel = new Selecao(fs.Doc); double area = Math.Abs(Geo.Area(sel.Face.Fora)), certo = 80 * 40 + Math.PI * 200, furo = Math.Abs(Geo.Area(sel.Face.Furos[0]));
    Ok(Math.Abs(area - certo) < 0.2 && Math.Abs(furo - Math.PI * 16) < 0.05 && sel.Face.Furos.Count == 1, $"área da face {area} {certo} furo {furo}"); Ok(sel.Face.Vigas.Count == 1 && Math.Abs((sel.Face.Vigas[0][0] - sel.Face.Vigas[0][1]).Norma - Math.Sqrt(8000)) < 1e-6, "viga");
    P3 pm = sel.LugarDaFace.Plano.Leva(sel.Face.Pontos[0]), pr = new P3(10, 12, 20); Ok((pm - (pr - P3.Dot(pr - o0, nn) * nn)).Norma < 1e-6, "ponto protegido no lugar errado " + pm.X + " " + pm.Y + " " + pm.Z); Ok(Math.Abs(P3.Dot(sel.LugarDaFace.Plano.O - o0, nn)) < 1e-9, "plano da face"); Ok((sel.Lugar.Plano.O - pm).Norma < 1e-6, "centro no ponto"); Console.WriteLine(sel.Resumo);
    var vt = Ferramenta.TrelicaDeAlivio.Padroes(); vt["raioPonto"] = 5; var tr = Ferramenta.TrelicaDeAlivio.Gera(vt, sel.Face)[0];
    double[] TF(Quadro q) => new[] { q.X.X, q.X.Y, q.X.Z, q.Y.X, q.Y.Y, q.Y.Z, q.N.X, q.N.Y, q.N.Z, q.O.X / 1000, q.O.Y / 1000, q.O.Z / 1000 };
    foreach (bool v in new[] { false, true }) Roda("treliça" + (v ? " corte virado" : ""), tr, f => { f.FaceT = TF(Sw.QuadroDe(o0 + 13 * q0.X, nn)); f.CorteVira = v; ((Px)(object)face).M["Select4"] = x => { f.Sel.Clear(); f.Sel.Add((face, 0)); return true; }; }, true, sel.LugarDaFace);
    // engrenagem numa face da peça aberta
    var eng = G(Ferramenta.Cilindrica, ("dentes", 20))[0]; foreach (var p in eng.Passos) p.Plano = sel.Lugar.Plano;
    Roda("cilíndrica na face", eng, f => { f.Corpos = 1; f.Vol = 1000; f.FaceT = TF(q0); ((Px)(object)face).M["Select4"] = x => { f.Sel.Clear(); f.Sel.Add((face, 0)); return true; }; }, true, sel.Lugar);
    Console.WriteLine(n + " verificações, " + falhas + " falhas"); }
}
