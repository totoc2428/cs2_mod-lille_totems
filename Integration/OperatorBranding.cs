using System;
using System.Reflection;

namespace LilleTotems.Integration
{
    /// <summary>
    /// Logo de marque et plan du réseau de l'exploitant de la ville, fournis par Lille Transport
    /// (LilleTransport.OperatorImages.GetCurrent), appelé par réflexion. Les modèles des totems
    /// restent ainsi sans marque : sans Lille Transport, ou pour un exploitant qui ne fournit
    /// pas ces images, la zone affiche l'image transparente de SEV.
    /// </summary>
    internal static class OperatorBranding
    {
        private const string ApiType = "LilleTransport.OperatorImages";
        public const string Transparent = "Transparent";

        private static Func<string, string> _getCurrent;

        public static void Bind()
        {
            var method = Dependencies.Find(Dependencies.LilleTransport)?.GetType(ApiType)
                ?.GetMethod("GetCurrent", BindingFlags.Public | BindingFlags.Static, null, new[] { typeof(string) }, null);
            if (method == null)
            {
                Mod.Log.Warn("Lille Transport absent : pas de logo de marque ni de plan sur les totems");
                return;
            }
            _getCurrent = (Func<string, string>)Delegate.CreateDelegate(typeof(Func<string, string>), method);
            Mod.Log.Info("Images de l'exploitant (Lille Transport) reliées");
        }

        /// <summary>Image du rôle (« BrandOnDark », « Map ») dans l'atlas StationEntranceVisuals:main, ou Transparent.</summary>
        public static string Image(string role)
        {
            if (_getCurrent == null) return Transparent;
            try
            {
                var name = _getCurrent(role);
                return string.IsNullOrEmpty(name) ? Transparent : name;
            }
            catch (Exception e)
            {
                Mod.Log.Debug($"Image {role} indisponible : {e.Message}");
                return Transparent;
            }
        }
    }
}
