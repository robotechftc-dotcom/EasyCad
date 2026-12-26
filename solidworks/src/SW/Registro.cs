// EasyCad para SolidWorks - Robotech FTC 26914 - licença MIT
using System;
using System.IO;

namespace EasyCad
{
    /// <summary>Anotações em %APPDATA%\EasyCad\easycad.log, para achar o motivo quando algo falha.</summary>
    public static class Registro
    {
        public static readonly string Pasta = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "EasyCad");
        public static readonly string Arquivo = Path.Combine(Pasta, "easycad.log");

        public static void Anota(string texto)
        {
            try
            {
                Directory.CreateDirectory(Pasta);
                if (File.Exists(Arquivo) && new FileInfo(Arquivo).Length > 1000000) File.Delete(Arquivo);
                File.AppendAllText(Arquivo, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss.fff") + "  " + texto + Environment.NewLine);
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
        }
    }
}
