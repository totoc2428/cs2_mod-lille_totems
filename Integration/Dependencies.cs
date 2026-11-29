using System;
using System.Linq;
using System.Reflection;
using Colossal.Core;

namespace LilleTotems.Integration
{
    /// <summary>
    /// Attend que les mods requis soient chargés, puis lance l'intégration. Aucun n'est
    /// référencé à la compilation : tout passe par réflexion.
    ///
    /// Requis : Write Everywhere (dessin) et Station Entrance Visuals (atlas, logos).
    /// Facultatifs : Station Pylon (nom de la station, lignes, panneau de sélection) et
    /// Lille Transport (logo de marque et plan de l'exploitant). Sans eux, ces zones restent vides.
    /// </summary>
    internal static class Dependencies
    {
        public const string WriteEverywhere = "BelzontWE";
        public const string StationEntranceVisuals = "StationEntranceVisuals";
        public const string StationPylon = "StationPylon";
        public const string LilleTransport = "LilleTransport";

        private static readonly string[] Required = { WriteEverywhere, StationEntranceVisuals };

        /// <summary>Nombre d'images à attendre avant d'abandonner (environ 10 s).</summary>
        private const int MaxFrames = 600;

        public static Assembly Find(string name) =>
            AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a => a.GetName().Name == name);

        /// <summary>Exécute <paramref name="action"/> dès que les dépendances sont chargées.</summary>
        public static void WhenLoaded(Action action)
        {
            var frames = 0;
            // L'updater est rappelé à chaque image tant qu'il renvoie false.
            MainThreadDispatcher.RegisterUpdater(() =>
            {
                var missing = Required.Where(n => Find(n) == null).ToArray();
                if (missing.Length > 0)
                {
                    if (++frames < MaxFrames) return false;
                    Mod.Log.Error($"Mod(s) requis introuvable(s) : {string.Join(", ", missing)}. Les totems resteront vierges.");
                    return true;
                }
                try
                {
                    action();
                    Mod.Log.Info("Intégration terminée (Write Everywhere, Station Entrance Visuals"
                                 + (Find(StationPylon) != null ? ", Station Pylon" : ", sans Station Pylon : nom et lignes non affichés")
                                 + (Find(LilleTransport) != null ? ", Lille Transport)" : ", sans Lille Transport : ni logo de marque ni plan)"));
                }
                catch (Exception e)
                {
                    Mod.Log.Error(e, "Échec de l'intégration des totems");
                }
                return true;
            });
        }
    }
}
