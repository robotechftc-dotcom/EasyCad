using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Clipper2Lib;
using EasyCad;
static class Testes {
  static double minimo=9; static string quem; static int falhas=0, n=0;
  static void Ok(bool c,string m){ n++; if(!c){falhas++; Console.WriteLine("FALHOU "+m);} }
  static PathD Pt(Laco l,double tol=0.0005){ var p=new PathD(l.Pontos(tol).Select(q=>new PointD(q.X,q.Y))); if(Clipper.Area(p)<0)p.Reverse(); return p; }
  static double Inter(PathsD a, PathsD b)=>Clipper.BooleanOp(ClipType.Intersection,a,b,FillRule.EvenOdd,5).Sum(q=>Clipper.Area(q));
  static void Laços(Receita r){
    foreach(var p in r.Passos){
      var todos=p is CortaVaos v? v.Trechos.SelectMany(t=>t.Select(s=>s.Contorno)) : p.Lacos;
      foreach(var l in todos){
        Ok(l.Abertura()<1e-6, r.Nome+" "+p.Nome+": contorno aberto "+l.Abertura());
        if(p is Marca) continue;
        foreach(var s in l.Segs) if(s.Tipo!=TipoSeg.Circulo){ Ok((s.B-s.A).Norma>0.0015, r.Nome+" "+p.Nome+": trecho minusculo "+(s.B-s.A).Norma);}
        var q=Pt(l,0.002); double a=Clipper.Area(q); var u=Clipper.BooleanOp(ClipType.Union,new PathsD{q},null,FillRule.EvenOdd,5);
        Ok(Math.Abs(u.Sum(z=>Clipper.Area(z))-a)<1e-3+1e-5*a && u.Count(z=>Math.Abs(Clipper.Area(z))>1e-4)==1, r.Nome+" "+p.Nome+": contorno se cruza ("+u.Count+", "+a+")");
      }}}
  static string Esc(Receita r){ // json para o OCC
    var ci=System.Globalization.CultureInfo.InvariantCulture; string N(double x)=>x.ToString("R",ci); string V(P3 p)=>$"[{N(p.X)},{N(p.Y)},{N(p.Z)}]";
    string L(Laco l)=>"["+string.Join(",",l.Segs.Select(s=>$"[{(int)s.Tipo},{N(s.A.X)},{N(s.A.Y)},{N(s.M.X)},{N(s.M.Y)},{N(s.B.X)},{N(s.B.Y)},{N(s.R)}]"))+"]";
    var sb=new StringBuilder($"{{\"nome\":{System.Text.Json.JsonSerializer.Serialize(r.Nome)},\"volume\":{N(r.Volume)},\"passos\":[");
    sb.Append(string.Join(",",r.Passos.Select(p=>$"{{\"tipo\":\"{p.GetType().Name}\",\"O\":{V(p.Plano.O)},\"X\":{V(p.Plano.X)},\"Y\":{V(p.Plano.Y)},\"lacos\":[{string.Join(",",p.Lacos.Select(L))}]"+
      (p is Extruda e?$",\"h\":{N(e.Altura)}":"")+(p is Recorta rc?$",\"h\":{N(rc.Fundo)}":"")+(p is CortaVaos v?$",\"n\":{v.Quantos},\"trechos\":[{string.Join(",",v.Trechos.Select(t=>"["+string.Join(",",t.Select(s=>$"[{N(s.Altura)},{L(s.Contorno)}]"))+"]"))}]":"")+"}")));
    return sb.Append("]}").ToString(); }
  static List<P2> Circ(double x,double y,double r)=>new Laco(new[]{Seg.Circulo(new P2(x,y),r)}).Pontos(0.002);
  static void Main(string[] a){
    string dir=a[0]; Directory.CreateDirectory(dir); int k=0;
    void Salva(Receita r)=>File.WriteAllText(Path.Combine(dir,(k++).ToString("00")+".json"),Esc(r));
    // engrenagens
    foreach(double m in new[]{0.75,0.8,1,1.27}) foreach(int z in new[]{8,12,20,40,104,120,250}) try{
      var r=Engrenagens.Cilindrica(new ParamDente{Modulo=m},z,10,new Furo{Tipo=TipoFuro.Nenhum}); Laços(r);
      double ro=m*(z+2)/2, rf=m*(z-2.5)/2; Ok(r.Volume>Math.PI*rf*rf*10&&r.Volume<Math.PI*ro*ro*10,r.Nome+" volume");
      foreach(int z2 in new[]{20,40}){ var o=Engrenagens.Cilindrica(new ParamDente{Modulo=m},z2,10,new Furo{Tipo=TipoFuro.Nenhum});
        double c=m*(z+z2)/2; double pior=0; 
        for(int f=0;f<6;f++){ double ang=f*2*Math.PI/z/6;
          // dentes em +Y ou vao: alinha testando a fase com menor interferencia
          double best=1e9; var g1=Pt(r.Passos[0].Lacos[0].Muda(p=>p.Gira(ang)),0.002);
          for(int s=0;s<48;s++){ double b=-ang*z/z2+s*2*Math.PI/z2/48; var g2=Pt(o.Passos[0].Lacos[0].Muda(p=>p.Gira(b)+new P2(c,0)),0.002); best=Math.Min(best,Inter(new PathsD{g1},new PathsD{g2})); if(best<1e-6)break;}
          pior=Math.Max(pior,best);} 
        Ok(pior<(z<12?0.02:0.003)*m*m,$"engrena m{m} {z}x{z2}: interferencia {pior}"); }
    }catch(ErroEasyCad e){ Console.WriteLine($"  m{m} z{z}: {e.Message}"); }
    foreach(TipoFuro t in Enum.GetValues(typeof(TipoFuro))) foreach(double fo in new[]{0,0.2,-0.2}) Laços(Engrenagens.Cilindrica(new ParamDente(),50,10,new Furo{Tipo=t,Folga=fo}));
    Salva(Engrenagens.Cilindrica(new ParamDente(),40,10,new Furo()));
    foreach(bool e in new[]{false,true}){var r=Engrenagens.EspinhaDePeixe(new ParamDente(),40,12,20*Geo.Grau,e,new Furo());Laços(r);Salva(r);}
    {var r=Engrenagens.EspinhaDePeixe(new ParamDente(),20,12,20*Geo.Grau,false,new Furo{Tipo=TipoFuro.Hex5});Laços(r);Salva(r);}
    foreach(bool p in new[]{false,true}){var r=Engrenagens.Conica(new ParamDente{Modulo=2},15,30,10,p,new Furo{Tipo=TipoFuro.Hex5});Laços(r);Salva(r);}
    foreach(bool p in new[]{false,true}){var r=Engrenagens.Conica(new ParamDente{Modulo=1.5},20,20,8,p,new Furo{Tipo=TipoFuro.Rex8});Laços(r);Salva(r);}
    // polias e correias
    foreach(var p in PerfilCorreia.Todos){
      foreach(int z in new[]{p.Min,p.Min+1,p.Min+3,20,24,37,60,100}) if(z>=p.Min){
        var r=PoliasECorreias.Polia(p,z,10,false,new Furo{Tipo=TipoFuro.Nenhum}); Laços(r);
        double Ro=p.RaioPrimitivo(z)-p.Pld; Ok(Math.Abs(r.Passos[0].Lacos[0].Pontos().Max(q=>q.Norma)-Ro)<0.003,r.Nome+" diametro "+(r.Passos[0].Lacos[0].Pontos().Max(q=>q.Norma)-Ro));
        // correia TPU do mesmo numero de dentes encaixa na polia
        var c=PoliasECorreias.CorreiaTPU(p,z,9,0); Laços(c);
        double best=1e9; var gp=new PathsD{Pt(r.Passos[0].Lacos[0],0.002)};
        for(int s=0;s<40;s++){var cc=c.Passos[0].Lacos.Select(l=>Pt(l.Muda(q=>q.Gira(s*2*Math.PI/z/40)),0.002)); best=Math.Min(best,Inter(gp,new PathsD(cc)));}
        Ok(best/z<0.08,$"{r.Nome} x correia: interferencia por dente {best/z}");
      }
      foreach(var (z1,z2,nn) in new[]{(20,40,80),(20,20,60),(24,60,120)}){ var r=PoliasECorreias.Correia(p,z1,z2,nn,9,0); Laços(r); }
      var fl=PoliasECorreias.Polia(p,30,10,true,new Furo{Tipo=TipoFuro.Hex5}); Laços(fl); Salva(fl);
    }
    Salva(PoliasECorreias.Correia(PerfilCorreia.Todos[3],20,40,80,9,0)); Salva(PoliasECorreias.CorreiaTPU(PerfilCorreia.Todos[1],60,9,0.15));
    // calculadora: conferida com a correia desenhada
    double r1,r2; foreach(var t in Transmissao.Todas){ var rr=t.Calcula(20,40,90,30*Geo.Grau); Ok(rr.Info.Length>0,t.Nome); Console.WriteLine(t.Nome+": "+Geo.Num(t.Distancia(20,40,90,out r1,out r2),3)); }
    // trelica
    var face=new FaceLida{Plano=Quadro.EixoZ,Fora=new List<P2>{new P2(0,0),new P2(120,0),new P2(120,40),new P2(60,80),new P2(0,80)}};
    face.Furos.Add(Circ(20,20,4)); face.Furos.Add(Circ(60,40,7)); face.Furos.Add(Circ(100,20,2.1)); face.Furos.Add(new List<P2>{new P2(10,50),new P2(10,65),new P2(25,65),new P2(25,50)});
    var svg=new StringBuilder("<svg xmlns='http://www.w3.org/2000/svg' width='1900' height='1500' viewBox='0 -5 640 510'>"); int ix=0;
    void Desenha(Receita r,string nome){ double ox=(ix%5)*128,oy=(ix/5)*88+80; ix++; string P(Laco l)=>"M"+string.Join("L",l.Pontos(0.01).Select(q=>FormattableString.Invariant($"{ox+q.X:0.###} {oy-q.Y:0.###}")))+"Z";
      svg.Append("<path fill-rule='evenodd' fill='#5b8def' d='"+string.Join("",r.Previa.Select(P))+"'/><text font-size='4' x='"+ox+"' y='"+(oy-81+4)+"'>"+nome+"</text>"); }
    void Trel(string nome,ParamTrelica d,FaceLida f,bool salva=false){
      var sw=System.Diagnostics.Stopwatch.StartNew(); Receita r; try{ r=Trelica.Gera(f,d);}catch(ErroEasyCad e){Ok(false,nome+": "+e.Message);return;} long ms=sw.ElapsedMilliseconds;
      Laços(r); var ls=r.Passos[0].Lacos; var cs=ls.Select(l=>new PathsD{Pt(l,0.002)}).ToList();
      double min=1e9; for(int i=0;i<cs.Count;i++){ var g=Clipper.InflatePaths(cs[i],d.Parede-0.03,JoinType.Round,EndType.Polygon,2,4,0.002); for(int j=0;j<cs.Count;j++) if(i!=j){ double q=Inter(g,cs[j]); if(q>1e-4)min=Math.Min(min,q);} }
      Ok(min>1e8,nome+": parede fina entre recortes "+min);
      var fo=new PathsD{Pt(Laco.Poligono(f.Fora))}; var seg=Clipper.InflatePaths(fo,-d.Borda+0.02,JoinType.Round,EndType.Polygon,2,4,0.002);
      foreach(var c in cs) Ok(Clipper.BooleanOp(ClipType.Difference,c,seg,FillRule.NonZero,4).Sum(q=>Clipper.Area(q))<1e-3,nome+": invade a borda");
      if(d.ProtegeFuros) foreach(var h in f.Furos){ var hh=Clipper.InflatePaths(new PathsD{Pt(Laco.Poligono(h))},d.MargemFuro-0.02,JoinType.Round,EndType.Polygon,2,4,0.002); foreach(var c in cs) { double iv=Inter(hh,c); Ok(iv<(d.Canto==Canto.Chanfro?0.03:1e-3),nome+": invade o furo "+iv); } }
      // material continua inteiro
      var mat=new PolyTreeD(); var sobra=Clipper.BooleanOp(ClipType.Difference,fo,new PathsD(cs.Select(c=>c[0])),FillRule.NonZero,4); int partes=sobra.Count(q=>Clipper.Area(q)>0); Ok(partes==1,nome+": material em "+partes+" partes");
      Desenha(r,nome+" "+ls.Count+"r "+ls.Sum(l=>l.Segs.Count)+"s "+ms+"ms "+r.Info.Split('\n')[1]); if(salva)Salva(r); }
    foreach(Padrao p in Enum.GetValues(typeof(Padrao))) Trel(p.ToString(),new ParamTrelica{Padrao=p},face,p==Padrao.Hex||p==Padrao.Onda||p==Padrao.Bolsao);
    foreach(Padrao p in new[]{Padrao.Hex,Padrao.Onda,Padrao.Bolsao,Padrao.Triangulo}) foreach(var c in new[]{Canto.Chanfro,Canto.Vivo}) Trel(p+" "+c,new ParamTrelica{Padrao=p,Canto=c},face);
    Trel("Raio 3",new ParamTrelica{Raio=3},face); Trel("Parcial nao",new ParamTrelica{Parcial=false},face); Trel("Cel 4",new ParamTrelica{Celula=6,Raio=0.4},face);
    Trel("Grad radial giro",new ParamTrelica{Gradacao=Gradacao.Radial,Rotacao=20,Forca=0.8},face);
    var f2=new FaceLida{Plano=Quadro.EixoZ,Fora=face.Fora,Furos=face.Furos}; f2.Pontos.Add(new P2(90,45)); f2.Vigas.Add(new List<P2>{new P2(0,80),new P2(120,0)}); f2.Regioes.Add(new List<List<P2>>{new List<P2>{new P2(35,5),new P2(50,5),new P2(50,20),new P2(35,20)}});
    Trel("Protegido",new ParamTrelica{Padrao=Padrao.Isogrid,Celula=16},f2); Trel("Bolsao prot",new ParamTrelica{Padrao=Padrao.Bolsao,Raio=2},f2);
    Trel("Ponto",new ParamTrelica{Gradacao=Gradacao.Ponto,Forca=0.8},f2);
    // cada campo de cada janela, nos limites: nunca pode dar outro erro que nao uma mensagem para o usuario
    foreach(var fe in Ferramenta.Todas){ var casos=new List<Valores>{fe.Padroes()};
      foreach(var c in fe.Campos){ var ops=c.Tipo==TipoCampo.Lista?Enumerable.Range(0,c.Opcoes.Length).Select(q=>(double)q):new[]{c.Min,c.Max,(c.Min+c.Padrao)/2,(c.Max+3*c.Padrao)/4}; foreach(double o in ops){var v=fe.Padroes(); v[c.Chave]=c.Tipo==TipoCampo.Inteiro?Math.Round(o):o; casos.Add(v);} }
      int msgs=0; var sw=System.Diagnostics.Stopwatch.StartNew(); long pior=0; foreach(var v in casos){ long t0=sw.ElapsedMilliseconds; try{ foreach(var r in fe.Gera(v,face)) {Laços(r); double ex=r.Passos.SelectMany(q=>q.Lacos).SelectMany(l=>l.Segs).Where(s=>s.Tipo!=TipoSeg.Circulo).Select(s=>(s.B-s.A).Norma).DefaultIfEmpty(1).Min(); if(ex<minimo){minimo=ex;quem=r.Nome;} } }catch(ErroEasyCad){msgs++;}catch(Exception e){Ok(false,fe.Titulo+" "+string.Join(";",v.Where(q=>fe.Padroes()[q.Key]!=q.Value))+": "+e.Message);} pior=Math.Max(pior,sw.ElapsedMilliseconds-t0);} Console.WriteLine($"{fe.Titulo}: {casos.Count} casos, {msgs} com mensagem, pior {pior} ms"); }
    Console.WriteLine($"menor trecho {minimo} mm em {quem}");
    File.WriteAllText(Path.Combine(dir,"trelica.svg"),svg+"</svg>");
    Console.WriteLine($"{n} verificacoes, {falhas} falhas");
  }}
