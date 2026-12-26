// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
// Receita da peça: o que desenhar e quais recursos criar, sem depender do SolidWorks.
using System.Collections.Generic;

namespace EasyCad
{
    /// <summary>Plano de desenho em mm: um ponto (x, y) do contorno vira O + x*X + y*Y no espaço da peça.</summary>
    public class Quadro
    {
        public P3 O, X, Y;
        public P3 N { get { return P3.Cruz(X, Y); } }
        public Quadro(P3 o, P3 x, P3 y) { O = o; X = x; Y = y; }
        public P3 Leva(P2 p) { return O + p.X * X + p.Y * Y; }
        public Quadro Sobe(double d) { return new Quadro(O + d * N, X, Y); }

        static readonly P3 Zero = new P3(0, 0, 0), Ex = new P3(1, 0, 0), Ey = new P3(0, 1, 0), Ez = new P3(0, 0, 1);

        /// <summary>Peça com eixo em +Z (Plano Frontal).</summary>
        public static readonly Quadro EixoZ = new Quadro(Zero, Ex, Ey);
        /// <summary>Peça com eixo em +X (Plano Direito). O contorno começa em +Z.</summary>
        public static readonly Quadro EixoX = new Quadro(Zero, Ez, new P3(0, -1, 0));

        /// <summary>Plano que contém o eixo, para girar: o contorno é (raio, altura no eixo).</summary>
        public Quadro Meridiano() { return new Quadro(O, X, N); }
    }

    public abstract class Passo
    {
        public string Nome;
        public Quadro Plano;
        public List<Laco> Lacos = new List<Laco>();
    }

    /// <summary>Extruda o contorno na direção da normal do plano. Contornos internos viram furos.</summary>
    public class Extruda : Passo { public double Altura; public bool Une; }

    /// <summary>Gira (raio, altura) uma volta inteira em torno do eixo x = 0 do plano.</summary>
    public class Gira : Passo { }

    /// <summary>Corta atravessando tudo, nos dois sentidos.</summary>
    public class Fura : Passo { }

    /// <summary>Corta da face para dentro da peça. Fundo 0 = atravessa.</summary>
    public class Recorta : Passo { public double Fundo; }

    /// <summary>Corta um vão entre seções paralelas e repete em volta do eixo. Cada trecho vira um corte por loft.</summary>
    public class CortaVaos : Passo
    {
        public class Secao { public double Altura; public Laco Contorno; }
        public List<List<Secao>> Trechos = new List<List<Secao>>();
        public int Quantos;
    }

    /// <summary>Esboço de referência: círculos de construção e pontos.</summary>
    public class Marca : Passo { public List<P2> Pontos = new List<P2>(); }

    public class Receita
    {
        public string Nome, Info = "";
        /// <summary>Aviso que não impede de criar.</summary>
        public string Aviso;
        public List<Passo> Passos = new List<Passo>();
        /// <summary>Contornos para o desenho da janela.</summary>
        public List<Laco> Previa = new List<Laco>();
        /// <summary>Contornos só em linha, por cima do desenho.</summary>
        public List<Laco> Linhas = new List<Laco>();
        /// <summary>Volume esperado em mm³, para conferir a peça pronta. 0 = não confere.</summary>
        public double Volume;
        /// <summary>Só pode nascer numa peça nova (tem cortes que pegariam outros corpos).</summary>
        public bool SoPecaNova;
    }
}
