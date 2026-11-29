using System.IO;
using Colossal.UI;
using Game.Prefabs;

namespace LilleTotems.Integration
{
    /// <summary>
    /// Place les deux totems dans l'onglet Métro du menu Transports, avec leur icône.
    ///
    /// Les prefabs importés depuis l'éditeur n'ont aucun composant d'interface : on leur
    /// ajoute un UIObject (onglet, ordre, icône) et, s'il manque, un PlaceableObject, comme
    /// sur les pylônes de Station Pylon. Les icônes (créées avec Asset Icon Creator) sont
    /// livrées dans le dossier « icons » du mod et servies par l'interface du jeu sous
    /// « coui://lilletotems/icons/… ».
    /// </summary>
    internal static class TotemMenu
    {
        /// <summary>Catégorie de l'onglet Métro (menu Transports) du jeu.</summary>
        public const string SubwayCategory = "TransportationSubway";

        private const string IconHost = "lilletotems";
        private const string IconFolder = "icons";

        /// <summary>Ordre dans l'onglet : juste après les pylônes de Station Pylon (priorité 10).</summary>
        private const int FirstPriority = 11;

        /// <summary>Prix de pose, comme les pylônes de Station Pylon.</summary>
        private const uint ConstructionCost = 1000;

        private static bool _hostRegistered;

        /// <summary>Rend le dossier du mod accessible à l'interface du jeu (coui://lilletotems/...).</summary>
        public static void RegisterIconHost(string modPath)
        {
            if (_hostRegistered || string.IsNullOrEmpty(modPath)) return;
            var ui = UIManager.defaultUISystem;
            if (ui == null)
            {
                Mod.Log.Warn("Interface du jeu indisponible : icônes des totems non enregistrées");
                return;
            }
            ui.AddHostLocation(IconHost, modPath, shouldWatch: false);
            _hostRegistered = true;
        }

        public static void UnregisterIconHost()
        {
            if (!_hostRegistered) return;
            UIManager.defaultUISystem?.RemoveHostLocation(IconHost);
            _hostRegistered = false;
        }

        /// <summary>
        /// Met les totems dans l'onglet Métro. Renvoie false tant que leurs prefabs ne sont
        /// pas chargés (modèles pas encore importés dans l'éditeur, par exemple).
        /// </summary>
        public static bool Apply(PrefabSystem prefabSystem)
        {
            var group = PrefabLookup.Find<UIAssetCategoryPrefab>(prefabSystem, SubwayCategory);
            if (group == null)
            {
                Mod.Log.Error($"Onglet {SubwayCategory} introuvable : totems non ajoutés au menu Métro");
            }

            var found = 0;
            for (var i = 0; i < Mod.PrefabNames.Length; i++)
            {
                var name = Mod.PrefabNames[i];
                var prefab = PrefabLookup.Find<StaticObjectPrefab>(prefabSystem, name);
                if (prefab == null)
                {
                    Mod.Log.Warn($"Prefab {name} introuvable : importer le modèle dans l'éditeur sous ce nom");
                    continue;
                }
                found++;

                var icon = Icon(name);
                var ui = prefab.GetComponent<UIObject>() ?? prefab.AddComponent<UIObject>();
                if (group != null) ui.m_Group = group;
                ui.m_Priority = FirstPriority + i;
                ui.m_IsDebugObject = false;
                if (icon != null) ui.m_Icon = icon;

                if (prefab.GetComponent<PlaceableObject>() == null)
                {
                    var placeable = prefab.AddComponent<PlaceableObject>();
                    placeable.m_ConstructionCost = ConstructionCost;
                    placeable.m_XPReward = 0;
                }

                prefabSystem.UpdatePrefab(prefab);
                Mod.Log.Info($"{name} ajouté à l'onglet Métro ({ui.m_Icon})");
            }
            return found == Mod.PrefabNames.Length;
        }

        /// <summary>Adresse coui:// de l'icône du totem, ou null si le fichier manque dans le mod.</summary>
        private static string Icon(string name)
        {
            if (File.Exists(Path.Combine(Mod.ModPath ?? string.Empty, IconFolder, name + ".png")))
            {
                return $"coui://{IconHost}/{IconFolder}/{name}.png";
            }
            Mod.Log.Warn($"Icône {IconFolder}/{name}.png absente du mod : icône par défaut");
            return null;
        }
    }
}
