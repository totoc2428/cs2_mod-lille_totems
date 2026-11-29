using Colossal.Serialization.Entities;
using Game;
using Game.Prefabs;
using LilleTotems.Integration;

namespace LilleTotems.Systems
{
    /// <summary>
    /// Ajoute les totems à l'onglet Métro au chargement d'une partie ou de l'éditeur,
    /// une fois tous les prefabs (y compris les modèles importés) chargés.
    /// </summary>
    public class TotemMenuSystem : GameSystemBase
    {
        private PrefabSystem _prefabSystem;
        private bool _done;

        protected override void OnCreate()
        {
            base.OnCreate();
            _prefabSystem = World.GetOrCreateSystemManaged<PrefabSystem>();
        }

        protected override void OnGamePreload(Purpose purpose, GameMode mode)
        {
            base.OnGamePreload(purpose, mode);
            if (_done || (mode & GameMode.GameOrEditor) == 0) return;
            _done = TotemMenu.Apply(_prefabSystem);
        }

        protected override void OnUpdate()
        {
        }
    }
}
