using System;
using System.Collections.Generic;
using System.Reflection;
using Game.Buildings;
using Game.Common;
using Game.Prefabs;
using Game.UI;
using Unity.Entities;

namespace LilleTotems.Integration
{
    /// <summary>
    /// Station affichée par un totem (nom, lignes) : celle reliée dans le panneau de
    /// Station Pylon, par ses formules GetStation / GetName appelées par réflexion.
    /// Le nombre de lignes vient de LinesUtils.GetLineCount de Station Entrance Visuals.
    ///
    /// Station Pylon est facultatif : sans lui, ou tant que le totem n'est relié à aucune
    /// station, le nom est vide et aucune pastille de ligne n'est dessinée.
    ///
    /// Exception : un totem posé en sous-objet d'un bâtiment (bouche de Lille Bouches, par
    /// exemple) prend la station de ce bâtiment, sans Station Pylon. Le nom vient alors de
    /// BuildingName.GetMainBuildingName de SEV (nom du module pour une amélioration MTS), et
    /// les lignes de SEV appelées sur le bâtiment.
    /// </summary>
    internal static class StationPylonLink
    {
        private const string FormulasType = "StationPylon.Formulas.StationPylonFormulas";
        private const string LinesUtilsType = "StationEntranceVisuals.Formulas.LinesUtils";
        private const string BuildingNameType = "StationEntranceVisuals.Formulas.BuildingName";

        private static NameSystem _nameSystem;
        private static Func<Entity, Dictionary<string, string>, string> _getName;
        private static Func<Entity, Dictionary<string, string>, Entity> _getStation;
        private static Func<Entity, Dictionary<string, string>, int> _getLineCount;
        private static Func<Entity, string> _getMainBuildingName;

        /// <summary>Profondeur maximale de la chaîne des propriétaires (garde-fou contre une boucle).</summary>
        private const int MaxOwnerDepth = 8;

        // Réutilisé à chaque appel (les formules WE tournent sur le fil principal).
        private static readonly Dictionary<string, string> NoVars = new Dictionary<string, string>();

        /// <summary>
        /// Relie les formules de lignes de SEV (requis) puis celles de Station Pylon.
        /// Renvoie false si Station Pylon n'est pas chargé.
        /// </summary>
        public static bool Bind()
        {
            var lines = Dependencies.Find(Dependencies.StationEntranceVisuals)?.GetType(LinesUtilsType)
                ?? throw new TypeLoadException($"{LinesUtilsType} introuvable");
            _getLineCount = Bind<int>(lines, "GetLineCount");

            var buildingName = Dependencies.Find(Dependencies.StationEntranceVisuals)?.GetType(BuildingNameType)
                ?.GetMethod("GetMainBuildingName", BindingFlags.Public | BindingFlags.Static, null, new[] { typeof(Entity) }, null);
            if (buildingName != null)
            {
                _getMainBuildingName = (Func<Entity, string>)Delegate.CreateDelegate(typeof(Func<Entity, string>), buildingName);
            }
            else
            {
                Mod.Log.Warn($"{BuildingNameType}.GetMainBuildingName introuvable : totems en sous-objet sans nom de station");
            }

            var formulas = Dependencies.Find(Dependencies.StationPylon)?.GetType(FormulasType);
            if (formulas == null)
            {
                Mod.Log.Warn("Station Pylon absent : seuls les totems posés en sous-objet d'un bâtiment affichent nom et lignes");
                return false;
            }
            _getStation = Bind<Entity>(formulas, "GetStation");
            _getName = Bind<string>(formulas, "GetName");
            Mod.Log.Info("Formules de Station Pylon reliées");
            return true;
        }

        private static Func<Entity, Dictionary<string, string>, T> Bind<T>(Type type, string name)
        {
            var method = type.GetMethod(name, BindingFlags.Public | BindingFlags.Static, null,
                             new[] { typeof(Entity), typeof(Dictionary<string, string>) }, null)
                         ?? throw new MissingMethodException(type.FullName, name);
            return (Func<Entity, Dictionary<string, string>, T>)Delegate.CreateDelegate(
                typeof(Func<Entity, Dictionary<string, string>, T>), method);
        }

        private static NameSystem Names =>
            _nameSystem ??= World.DefaultGameObjectInjectionWorld?.GetOrCreateSystemManaged<NameSystem>();

        /// <summary>
        /// Entité à passer aux formules de lignes de SEV (GetLineCount, GetLineData), avec
        /// vars["lineType"] renseigné par Station Pylon ; Entity.Null si le totem n'est relié
        /// à aucune station.
        /// </summary>
        public static Entity LineSource(Entity totem, Dictionary<string, string> vars)
        {
            var linked = Entity.Null;
            if (_getStation != null)
            {
                try
                {
                    linked = _getStation(totem, vars ?? NoVars);
                }
                catch (Exception e)
                {
                    Mod.Log.Debug($"Station du totem indisponible : {e.Message}");
                }
            }
            return linked != Entity.Null ? linked : OwnerBuilding(totem);
        }

        /// <summary>
        /// Bâtiment dont le totem est un sous-objet (premier propriétaire qui est un bâtiment),
        /// ou Entity.Null pour un totem posé seul.
        /// </summary>
        public static Entity OwnerBuilding(Entity totem)
        {
            var world = World.DefaultGameObjectInjectionWorld;
            if (world == null || totem == Entity.Null) return Entity.Null;
            var em = world.EntityManager;
            var current = totem;
            for (var i = 0; i < MaxOwnerDepth; i++)
            {
                if (!em.Exists(current) || !em.HasComponent<Owner>(current)) return Entity.Null;
                current = em.GetComponentData<Owner>(current).m_Owner;
                if (current == Entity.Null) return Entity.Null;
                if (em.Exists(current) && em.HasComponent<Building>(current)) return current;
            }
            return Entity.Null;
        }

        private static readonly Dictionary<string, string> TypeVars = new Dictionary<string, string>();

        /// <summary>Résultats de <see cref="Modes"/> de l'image en cours : le cube interroge ses 4 faces.</summary>
        private static readonly Dictionary<Entity, StationModes> ModesCache = new Dictionary<Entity, StationModes>();
        private static int _modesCacheFrame = -1;

        /// <summary>Types de lignes de SEV (vars["lineType"]) et mot cherché dans le nom des quais MTS.</summary>
        private static readonly (StationModes mode, string lineType, string platform)[] ModeKeys =
        {
            (StationModes.Bus, "Bus", "Bus"),
            (StationModes.Tram, "Tram", "Tram"),
            (StationModes.Train, "Train", "Train"),
            (StationModes.Subway, "Subway", "Subway"),
        };

        /// <summary>
        /// Modes de transport de la station d'un totem ou d'un bâtiment : la station reliée par
        /// Station Pylon, sinon le bâtiment propriétaire, sinon l'entité elle-même. Un mode est
        /// présent si SEV y compte au moins une ligne de ce type (LinesUtils.GetLineCount), ou si
        /// le bâtiment principal porte un quai de ce mode parmi ses améliorations (modules de
        /// Modular Transport Station, reconnus à leur nom), pour une station encore sans ligne.
        /// </summary>
        public static StationModes Modes(Entity entity)
        {
            var world = World.DefaultGameObjectInjectionWorld;
            if (world == null || entity == Entity.Null) return StationModes.None;
            var frame = UnityEngine.Time.frameCount;
            if (frame != _modesCacheFrame)
            {
                ModesCache.Clear();
                _modesCacheFrame = frame;
            }
            if (ModesCache.TryGetValue(entity, out var cached)) return cached;

            var modes = StationModes.None;
            try
            {
                var station = LineSource(entity, null);
                if (station == Entity.Null) station = entity;
                if (_getLineCount != null)
                {
                    foreach (var key in ModeKeys)
                    {
                        if (CountLines(station, key.lineType) > 0) modes |= key.mode;
                    }
                }
                modes |= PlatformModes(world, station);
            }
            catch (Exception e)
            {
                Mod.Log.Debug($"Modes de la station indisponibles : {e.Message}");
            }
            ModesCache[entity] = modes;
            return modes;
        }

        private static int CountLines(Entity building, string type)
        {
            TypeVars.Clear();
            TypeVars["lineType"] = type;
            try
            {
                return _getLineCount(building, TypeVars);
            }
            catch (Exception e)
            {
                Mod.Log.Debug($"Lignes {type} indisponibles : {e.Message}");
                return 0;
            }
        }

        private static StationModes PlatformModes(World world, Entity building)
        {
            var em = world.EntityManager;
            var prefabs = world.GetOrCreateSystemManaged<PrefabSystem>();
            // Bâtiment principal : haut de la chaîne des propriétaires
            var main = building;
            for (var i = 0; i < MaxOwnerDepth && em.HasComponent<Owner>(main); i++)
            {
                var owner = em.GetComponentData<Owner>(main).m_Owner;
                if (owner == Entity.Null || !em.Exists(owner)) break;
                main = owner;
            }
            if (!em.HasBuffer<InstalledUpgrade>(main)) return StationModes.None;
            var modes = StationModes.None;
            foreach (var upgrade in em.GetBuffer<InstalledUpgrade>(main, true))
            {
                if (!em.Exists(upgrade.m_Upgrade) || !em.HasComponent<PrefabRef>(upgrade.m_Upgrade)) continue;
                var name = prefabs.GetPrefab<PrefabBase>(em.GetComponentData<PrefabRef>(upgrade.m_Upgrade))?.name ?? string.Empty;
                // Entrées (« …BuildingUpgrade », bouches « …Upgrade ») : pas des quais, même nommées « Subway »
                if (name.EndsWith("Upgrade", StringComparison.Ordinal)) continue;
                foreach (var key in ModeKeys)
                {
                    if (name.IndexOf(key.platform, StringComparison.Ordinal) >= 0) modes |= key.mode;
                }
            }
            return modes;
        }

        /// <summary>Nombre de lignes de la station du totem (0 sans station).</summary>
        public static int LineCount(Entity totem, Dictionary<string, string> vars)
        {
            if (_getLineCount == null) return 0;
            var v = vars ?? NoVars;
            try
            {
                var source = LineSource(totem, v);
                return source == Entity.Null ? 0 : Math.Max(0, _getLineCount(source, v));
            }
            catch (Exception e)
            {
                Mod.Log.Debug($"Lignes indisponibles : {e.Message}");
                return 0;
            }
        }

        /// <summary>
        /// Nom de la station reliée au totem, ou chaîne vide si aucune.
        /// Sans station, GetName de Station Pylon renvoie le nom de l'objet lui-même
        /// (« LilleTotemInfo ») : on ne le garde que si le joueur a renommé le totem,
        /// ce qui correspond à l'option « nom personnalisé » de Station Pylon.
        /// </summary>
        public static string StationName(Entity totem, Dictionary<string, string> vars)
        {
            var building = OwnerBuilding(totem);
            if (building != Entity.Null && _getMainBuildingName != null)
            {
                try
                {
                    return _getMainBuildingName(building) ?? string.Empty;
                }
                catch (Exception e)
                {
                    Mod.Log.Debug($"Nom du bâtiment propriétaire indisponible : {e.Message}");
                }
            }
            if (_getName == null || _getStation == null) return string.Empty;
            try
            {
                var v = vars ?? NoVars;
                if (_getStation(totem, v) == Entity.Null) return string.Empty; // jamais configuré dans le panneau
                var name = _getName(totem, v) ?? string.Empty;
                if (Names == null || Names.TryGetCustomName(totem, out _)) return name;
                return name == Names.GetRenderedLabelName(totem) ? string.Empty : name;
            }
            catch (Exception e)
            {
                Mod.Log.Debug($"Nom de station indisponible : {e.Message}");
                return string.Empty;
            }
        }
    }
}
