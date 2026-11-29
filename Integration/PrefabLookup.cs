using System.Collections.Generic;
using System.Linq;
using Game.Prefabs;
using HarmonyLib;

namespace LilleTotems.Integration
{
    /// <summary>
    /// Recherche de prefabs par nom.
    ///
    /// PrefabSystem.TryGetPrefab(PrefabID) ne convient pas aux modèles importés : leur
    /// PrefabID contient le hachage de leur asset (PrefabID(PrefabBase) prend l'id de l'asset),
    /// et un PrefabID construit avec seulement le type et le nom ne les retrouve donc pas.
    /// On parcourt la liste interne des prefabs chargés.
    /// </summary>
    internal static class PrefabLookup
    {
        private static readonly AccessTools.FieldRef<PrefabSystem, List<PrefabBase>> Prefabs =
            AccessTools.FieldRefAccess<PrefabSystem, List<PrefabBase>>("m_Prefabs");

        /// <summary>Prefabs chargés exactement du type <typeparamref name="T"/> (sous-classes exclues).</summary>
        public static IEnumerable<T> All<T>(PrefabSystem prefabSystem) where T : PrefabBase =>
            Prefabs(prefabSystem).Where(p => p != null && p.GetType() == typeof(T)).Cast<T>();

        /// <summary>Prefab du type exact <typeparamref name="T"/> et de ce nom, ou null.</summary>
        public static T Find<T>(PrefabSystem prefabSystem, string name) where T : PrefabBase =>
            All<T>(prefabSystem).FirstOrDefault(p => p.name == name);
    }
}
