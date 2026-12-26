// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// As ferramentas e os campos de cada janela, sem depender do SolidWorks nem do Windows Forms.
using System;
using System.Collections.Generic;
using System.Linq;

namespace EasyCad
{
    public enum TipoCampo { Lista, Inteiro, Numero, SimNao }

    public class Campo
    {
        public string Chave, Rotulo, Dica, Grupo;
        public TipoCampo Tipo;
        public double Padrao, Min, Max;
        public string[] Opcoes;
        public Func<Valores, bool> Visivel;
    }

    /// <summary>Valores da janela: listas guardam o índice e sim/não guarda 1 ou 0.</summary>
    public class Valores : Dictionary<string, double>
    {
        public int Int(string k) { return (int)Math.Round(this[k]); }
        public bool Sim(string k) { return this[k] > 0.5; }
    }

    public class Ferramenta
    {
        public string Id, Titulo, Descricao;
        public List<Campo> Campos = new List<Campo>();
        /// <summary>Calcula as peças. A face só é usada pela treliça.</summary>
        public Func<Valores, FaceLida, List<Receita>> Gera;

        public Valores Padroes()
        {
            var v = new Valores();
            foreach (var c in Campos) v[c.Chave] = c.Padrao;
            return v;
        }

        // ------------------------------------------------------------------ montagem dos campos

        string grupo;
        Func<Valores, bool> grupoVisivel;

        Ferramenta Grupo(string nome, Func<Valores, bool> visivel = null) { grupo = nome; grupoVisivel = visivel; return this; }

        Ferramenta Poe(Campo c, Func<Valores, bool> visivel)
        {
            var g = grupoVisivel;
            c.Grupo = grupo;
            c.Visivel = g == null ? visivel : visivel == null ? g : v => g(v) && visivel(v);
            Campos.Add(c);
            return this;
        }

        Ferramenta Lista(string chave, string rotulo, string[] opcoes, int padrao, Func<Valores, bool> visivel = null)
        {
            return Poe(new Campo { Chave = chave, Rotulo = rotulo, Tipo = TipoCampo.Lista, Opcoes = opcoes, Padrao = padrao, Max = opcoes.Length - 1 }, visivel);
        }

        Ferramenta Int(string chave, string rotulo, int min, int padrao, int max, Func<Valores, bool> visivel = null)
        {
            return Poe(new Campo { Chave = chave, Rotulo = rotulo, Tipo = TipoCampo.Inteiro, Min = min, Padrao = padrao, Max = max }, visivel);
        }

        Ferramenta Num(string chave, string rotulo, double min, double padrao, double max, Func<Valores, bool> visivel = null)
        {
            return Poe(new Campo { Chave = chave, Rotulo = rotulo, Tipo = TipoCampo.Numero, Min = min, Padrao = padrao, Max = max }, visivel);
        }

        Ferramenta Sim(string chave, string rotulo, bool padrao, Func<Valores, bool> visivel = null)
        {
            return Poe(new Campo { Chave = chave, Rotulo = rotulo, Tipo = TipoCampo.SimNao, Padrao = padrao ? 1 : 0, Max = 1 }, visivel);
        }

        static readonly double[] Modulos = { 0.75, 0.8, 1, 1.27 };
        static readonly string[] NomesModulo = { "MOD 0,75 (REV plástico)", "MOD 0,8 (goBILDA e REV metal)", "MOD 1", "20DP (REV FRC)", "Personalizado" };

        Ferramenta Modulo(int padrao)
        {
            return Lista("padrao", "Módulo", NomesModulo, padrao).Num("modulo", "Módulo (mm)", 0.2, 2, 20, v => v.Int("padrao") == 4);
        }

        static double LeModulo(Valores v) { return v.Int("padrao") < 4 ? Modulos[v.Int("padrao")] : v["modulo"]; }

        Ferramenta CampoFuro(string rotulo = "Furo central", string s = "")
        {
            return Lista("furo" + s, rotulo, Furo.Nomes, (int)TipoFuro.Rex8)
                .Num("diametro" + s, "Diâmetro do furo (mm)", 0.5, 5, 500, v => v.Int("furo" + s) == (int)TipoFuro.Redondo)
                .Num("folga" + s, "Folga do furo (+ solta, - aperta) (mm)", -2, 0, 2, v => v.Int("furo" + s) != 0);
        }

        static Furo LeFuro(Valores v, string s = "") { return new Furo { Tipo = (TipoFuro)v.Int("furo" + s), Diametro = v["diametro" + s], Folga = v["folga" + s] }; }

        Ferramenta Avancado(bool topo)
        {
            Grupo("Avançado").Num("pressao", "Ângulo de pressão (°)", 10, 20, 35).Num("jogo", "Folga entre dentes (mm)", 0, 0.1, 2).Num("raioPe", "Raio no pé do dente (mm)", 0, 0.2, 10);
            if (topo) Num("raioTopo", "Raio no topo do dente (mm)", 0, 0, 10);
            return Num("addendum", "Altura do topo (addendum)", 0.3, 1, 1.5).Num("folgaPe", "Folga no pé (c)", 0, 0.25, 0.6);
        }

        static ParamDente LeDente(Valores v, string deslocamento = "deslocamento")
        {
            return new ParamDente
            {
                Modulo = LeModulo(v), Pressao = v["pressao"] * Geo.Grau, Jogo = v["jogo"], RaioPe = v["raioPe"], RaioTopo = v.ContainsKey("raioTopo") ? v["raioTopo"] : 0,
                Addendum = v["addendum"], FolgaPe = v["folgaPe"], Deslocamento = v[deslocamento]
            };
        }

        static List<Receita> Uma(Receita r) { return new List<Receita> { r }; }

        static readonly string[] NomesPerfil = PerfilCorreia.Todos.Select(p => p.Nome).ToArray();
        const int Htd5 = 3;

        // ------------------------------------------------------------------ as oito ferramentas

        public static readonly Ferramenta Cilindrica = new Ferramenta
        {
            Id = "cilindrica", Titulo = "Engrenagem Cilíndrica", Descricao = "Engrenagem de dentes retos com furos REV e goBILDA e folga para impressão 3D",
            Gera = (v, f) => Uma(Engrenagens.Cilindrica(LeDente(v), v.Int("dentes"), v["espessura"], LeFuro(v)))
        }.Modulo(1).Int("dentes", "Dentes", 6, 40, 400).Num("espessura", "Espessura (mm)", 0.2, 10, 500).CampoFuro()
         .Avancado(true).Num("deslocamento", "Deslocamento de perfil (x)", -1, 0, 1);

        public static readonly Ferramenta EspinhaDePeixe = new Ferramenta
        {
            Id = "espinha", Titulo = "Engrenagem Espinha de Peixe", Descricao = "Engrenagem com dentes em V. Para um par, crie uma normal e outra espelhada",
            Gera = (v, f) => Uma(Engrenagens.EspinhaDePeixe(LeDente(v), v.Int("dentes"), v["espessura"], v["helice"] * Geo.Grau, v.Sim("espelhada"), LeFuro(v)))
        }.Modulo(1).Int("dentes", "Dentes", 6, 40, 400).Num("espessura", "Espessura (mm)", 1, 12, 500).Num("helice", "Ângulo da hélice (°)", 5, 20, 45)
         .Sim("espelhada", "Espelhada (para formar o par)", false).CampoFuro()
         .Avancado(false).Num("deslocamento", "Deslocamento de perfil (x)", -1, 0, 1);

        public static readonly Ferramenta Conica = new Ferramenta
        {
            Id = "conica", Titulo = "Engrenagem Cônica 90°", Descricao = "Par de engrenagens cônicas para virar o movimento em 90 graus",
            Gera = (v, f) =>
            {
                var r = new List<Receita>();
                foreach (bool pinhao in new[] { true, false })
                    if (v.Int("gerar") != (pinhao ? 2 : 1))
                        r.Add(Engrenagens.Conica(LeDente(v, pinhao ? "deslocamento" : "deslocamento2"), v.Int("dentes"), v.Int("dentes2"), v["face"], pinhao, LeFuro(v, pinhao ? "" : "2")));
                return r;
            }
        }.Lista("gerar", "Gerar", new[] { "Pinhão e coroa (duas peças)", "Só o pinhão", "Só a coroa" }, 0).Modulo(4)
         .Int("dentes", "Dentes do pinhão", 5, 15, 200).Int("dentes2", "Dentes da coroa", 5, 30, 200).Num("face", "Largura da face (mm)", 1, 10, 300)
         .Grupo("Furo do pinhão", v => v.Int("gerar") != 2).CampoFuro("Furo do pinhão").Grupo("Furo da coroa", v => v.Int("gerar") != 1).CampoFuro("Furo da coroa", "2")
         .Avancado(false).Num("deslocamento", "Deslocamento do pinhão (x1)", -1, 0, 1).Num("deslocamento2", "Deslocamento da coroa (x2)", -1, 0, 1);

        public static readonly Ferramenta Polia = new Ferramenta
        {
            Id = "polia", Titulo = "Polia Sincronizadora", Descricao = "Polia dentada GT2, HTD ou XL, com furos REV e goBILDA, folga e flange opcional",
            Gera = (v, f) => Uma(PoliasECorreias.Polia(PerfilCorreia.Todos[v.Int("perfil")], v.Int("dentes"), v["espessura"], v.Sim("flange"), LeFuro(v)))
        }.Lista("perfil", "Perfil da correia", NomesPerfil, Htd5).Int("dentes", "Dentes", 9, 20, 200).Num("espessura", "Espessura da parte dentada (mm)", 0.2, 10, 500)
         .Sim("flange", "Flanges (abas laterais)", false).CampoFuro();

        public static readonly Ferramenta Correia = new Ferramenta
        {
            Id = "correia", Titulo = "Gerador de Correias", Descricao = "Correia em volta de duas polias, com a distância entre centros calculada pelos dentes",
            Gera = (v, f) => Uma(PoliasECorreias.Correia(PerfilCorreia.Todos[v.Int("perfil")], v.Int("dentes1"), v.Int("dentes2"), v.Int("dentes"), v["largura"], v["folga"]))
        }.Lista("perfil", "Perfil da correia", NomesPerfil, Htd5).Int("dentes1", "Dentes da polia 1", 9, 20, 200).Int("dentes2", "Dentes da polia 2", 9, 40, 200)
         .Int("dentes", "Dentes da correia", 10, 80, 400).Num("largura", "Largura da correia (mm)", 2, 9, 100).Num("folga", "Folga nos dentes (mm)", 0, 0, 0.6);

        public static readonly Ferramenta CorreiaTPU = new Ferramenta
        {
            Id = "tpu", Titulo = "Correia Personalizada TPU", Descricao = "Correia redonda e dentada para imprimir em TPU",
            Gera = (v, f) => Uma(PoliasECorreias.CorreiaTPU(PerfilCorreia.Todos[v.Int("perfil")], v.Int("dentes"), v["largura"], v["folga"]))
        }.Lista("perfil", "Perfil da correia", NomesPerfil, Htd5).Int("dentes", "Dentes da correia", 20, 60, 400).Num("largura", "Largura da correia (mm)", 2, 9, 100)
         .Num("folga", "Folga nos dentes (mm)", 0, 0.15, 0.6);

        public static readonly Ferramenta TrelicaDeAlivio = new Ferramenta
        {
            Id = "trelica", Titulo = "Treliça de Alívio", Descricao = "Recorta uma face plana para deixar a peça mais leve, protegendo a borda e os furos",
            Gera = (v, f) => Uma(Trelica.Gera(f, new ParamTrelica
            {
                Padrao = (Padrao)v.Int("padrao"), Celula = v["celula"], Parede = v["parede"], Borda = v["borda"], ProtegeFuros = v.Sim("protege"), MargemFuro = v["margemFuro"],
                Canto = (Canto)v.Int("canto"), Raio = v["raio"], Passante = v.Sim("passante"), Fundo = v["fundo"], Aspecto = v["aspecto"], Semente = v.Int("semente"),
                Relaxa = v.Int("relaxa"), Rotacao = v["rotacao"], Dx = v["dx"], Dy = v["dy"], Parcial = v.Sim("parcial"), MargemRegiao = v["margemRegiao"],
                LarguraViga = v["larguraViga"], RaioPonto = v["raioPonto"], Densidade = v["densidade"], Gradacao = (Gradacao)v.Int("gradacao"), Forca = v["forca"],
                Influencia = v["influencia"], AreaMinima = v["areaMinima"]
            }))
        }.Lista("padrao", "Padrão", ParamTrelica.Padroes, 0).Num("celula", "Tamanho da célula (mm)", 1, 12, 500, v => v.Int("padrao") != (int)Padrao.Bolsao)
         .Num("parede", "Parede entre os recortes (mm)", 0.2, 1.5, 50).Num("borda", "Largura da borda (mm)", 0.2, 3, 200)
         .Sim("protege", "Proteger furos existentes", true).Num("margemFuro", "Parede em volta dos furos (mm)", 0.2, 3, 200, v => v.Sim("protege"))
         .Lista("canto", "Cantos", new[] { "Arredondado", "Chanfrado", "Vivo" }, 0).Num("raio", "Raio ou chanfro (mm)", 0.05, 0.8, 50, v => v.Int("canto") != (int)Canto.Vivo)
         .Sim("passante", "Atravessar a peça", true).Num("fundo", "Profundidade (mm)", 0.05, 3, 500, v => !v.Sim("passante"))
         .Num("aspecto", "Proporção do rasgo", 1.1, 2.5, 20, v => v.Int("padrao") == (int)Padrao.Rasgo)
         .Int("semente", "Semente (muda o desenho)", 1, 42, 99999, v => v.Int("padrao") == (int)Padrao.Voronoi || v.Int("padrao") == (int)Padrao.Ramificado)
         .Int("relaxa", "Suavização", 0, 1, 4, v => v.Int("padrao") == (int)Padrao.Voronoi)
         .Grupo("Posição do desenho").Num("rotacao", "Rotação (°)", -360, 0, 360).Num("dx", "Deslocar em X (mm)", -500, 0, 500).Num("dy", "Deslocar em Y (mm)", -500, 0, 500)
         .Sim("parcial", "Cortar células parciais na borda", true)
         .Grupo("Proteger e reforçar").Num("margemRegiao", "Margem das faces protegidas (mm)", 0, 3, 200).Num("larguraViga", "Largura das vigas (mm)", 0.2, 3, 200)
         .Num("raioPonto", "Raio em volta dos pontos (mm)", 0.5, 7, 200)
         .Grupo("Gradação e densidade").Num("densidade", "Densidade (1 = normal)", 0.2, 1, 5)
         .Lista("gradacao", "Gradação dos furos", new[] { "Sem gradação", "Ao longo de X", "Ao longo de Y", "Do centro para fora", "Perto do 1º ponto selecionado" }, 0)
         .Num("forca", "Intensidade (0 a 0,95)", 0, 0.5, 0.95, v => v.Int("gradacao") != 0).Num("influencia", "Raio de influência (mm)", 1, 30, 1000, v => v.Int("gradacao") == (int)Gradacao.Ponto)
         .Num("areaMinima", "Menor recorte (mm²)", 0, 2, 10000);

        public static readonly Ferramenta Calculadora = new Ferramenta
        {
            Id = "calculadora", Titulo = "Distância entre Centros", Descricao = "Calcula a distância entre eixos para engrenagem, correia ou corrente e marca os dois centros",
            Gera = (v, f) => Uma(Transmissao.Todas[v.Int("tipo")].Calcula(v.Int("dentes1"), v.Int("dentes2"), v.Int("elos"), v["angulo"] * Geo.Grau))
        }.Lista("tipo", "Transmissão", Transmissao.Todas.Select(t => t.Nome).ToArray(), 1).Int("dentes1", "Dentes da peça 1", 8, 20, 500).Int("dentes2", "Dentes da peça 2", 8, 40, 500)
         .Int("elos", "Dentes da correia ou elos da corrente", 8, 80, 500, v => Transmissao.Todas[v.Int("tipo")].Tipo != TipoTransmissao.Engrenagem)
         .Num("angulo", "Direção do segundo centro (°)", -360, 0, 360);

        public static readonly Ferramenta[] Todas = { Cilindrica, EspinhaDePeixe, Conica, Polia, Correia, CorreiaTPU, TrelicaDeAlivio, Calculadora };
    }
}
