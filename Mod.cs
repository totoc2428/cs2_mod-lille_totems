using System.IO;
using Colossal.Logging;
using Game;
using Game.Modding;
using Game.SceneFlow;
using HarmonyLib;
using LilleTotems.Integration;
using LilleTotems.Systems;

namespace LilleTotems
{
    /// <summary>
    /// Totems de station au design lillois (cube M sur mât, totem d'information),
    /// affichés comme les pylônes de Station Pylon Asset :
    /// - leurs gabarits Write Everywhere (layouts/prefabLayouts/*.wedefault.xml) posent
    ///   le logo de l'exploitant, le nom de la station et les pastilles des lignes ;
    /// - le panneau de Station Pylon (choix de la station, du type de lignes) s'ouvre
    ///   aussi quand on sélectionne un de ces totems.
    /// </summary>
    public class Mod : IMod
    {
        public const string Id = "LilleTotems";
        public const string HarmonyId = "fr.lilletotems.pylons";

        /// <summary>Noms des prefabs, identiques aux noms donnés à l'import dans l'éditeur.</summary>
        public static readonly string[] PrefabNames = { "LilleTotemCube", "LilleTotemInfo" };

        public static readonly ILog Log = LogManager.GetLogger($"{Id}.{nameof(Mod)}").SetShowsErrorsInUI(false);
        public static string ModPath { get; private set; }

        private Harmony _harmony;

        public void OnLoad(UpdateSystem updateSystem)
        {
            Log.Info(nameof(OnLoad));
            if (GameManager.instance.modManager.TryGetExecutableAsset(this, out var asset))
            {
                ModPath = Path.GetDirectoryName(asset.path);
                Log.Info($"Mod chargé depuis {ModPath}");
            }

            // Onglet Métro : icônes servies depuis le dossier du mod, noms traduits, et
            // placement des prefabs au chargement d'une partie (TotemMenuSystem).
            TotemMenu.RegisterIconHost(ModPath);
            var french = new LocaleSource(french: true);
            var english = new LocaleSource(french: false);
            foreach (var localeId in GameManager.instance.localizationManager.GetSupportedLocales())
            {
                GameManager.instance.localizationManager.AddSource(localeId, localeId.StartsWith("fr") ? french : english);
            }
            updateSystem.UpdateAt<TotemMenuSystem>(SystemUpdatePhase.MainLoop);
            // Menu « Logos du cube » du panneau d'information (module d'interface LilleTotems.mjs)
            updateSystem.UpdateAt<CubeLogoSection>(SystemUpdatePhase.UIUpdate);

            _harmony = new Harmony(HarmonyId);
            Dependencies.WhenLoaded(() =>
            {
                WeBridge.RegisterLayouts(typeof(Mod).Assembly, Path.Combine(ModPath ?? string.Empty, "layouts"));
                SevLogos.Bind();
                OperatorBranding.Bind();
                if (StationPylonLink.Bind())
                {
                    StationPylonPanel.Patch(_harmony);
                }
            });
        }

        public void OnDispose()
        {
            Log.Info(nameof(OnDispose));
            _harmony?.UnpatchAll(HarmonyId);
            TotemMenu.UnregisterIconHost();
        }
    }
}
