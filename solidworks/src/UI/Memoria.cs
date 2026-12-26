// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;

namespace EasyCad
{
    /// <summary>Lembra os últimos valores de cada janela em %APPDATA%\EasyCad\valores.txt.</summary>
    static class Memoria
    {
        static readonly string Arquivo = Path.Combine(Registro.Pasta, "valores.txt");

        static Dictionary<string, string> Le()
        {
            var d = new Dictionary<string, string>();
            try
            {
                if (File.Exists(Arquivo))
                    foreach (string l in File.ReadAllLines(Arquivo))
                    {
                        int i = l.IndexOf('=');
                        if (i > 0) d[l.Substring(0, i)] = l.Substring(i + 1);
                    }
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
            return d;
        }

        public static Valores Carrega(Ferramenta f)
        {
            var v = f.Padroes();
            var d = Le();
            foreach (var c in f.Campos)
            {
                string t;
                double x;
                if (d.TryGetValue(f.Id + "." + c.Chave, out t) && double.TryParse(t, NumberStyles.Float, CultureInfo.InvariantCulture, out x) && x >= c.Min && x <= c.Max) v[c.Chave] = x;
            }
            return v;
        }

        public static void Guarda(Ferramenta f, Valores v)
        {
            var d = Le();
            foreach (var k in v) d[f.Id + "." + k.Key] = k.Value.ToString("R", CultureInfo.InvariantCulture);
            try
            {
                Directory.CreateDirectory(Registro.Pasta);
                File.WriteAllLines(Arquivo, d.Select(k => k.Key + "=" + k.Value));
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }
    }
}
