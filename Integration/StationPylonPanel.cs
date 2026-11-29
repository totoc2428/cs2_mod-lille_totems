using System;
using System.Linq;
using System.Reflection;
using Game.UI;
using Game.UI.InGame;
using HarmonyLib;
using Unity.Entities;

namespace LilleTotems.Integration
{
    /// <summary>
    /// Ouvre le panneau de Station Pylon Asset sur nos totems.
    ///
    /// Station Pylon n'affiche son panneau (choix de la station, type de lignes, fauteuil,
    /// petites icônes) que si le nom de l'objet sélectionné contient « NewStationPylonCube »
    /// ou « NewStationPylonPrism » (SelectedBuildingUISystem.OnUpdate). Un postfix rend le
    /// panneau visible aussi pour LilleTotemCube et LilleTotemInfo. Tout le reste est le
    /// code de Station Pylon : le sélecteur de station, les données enregistrées sur l'objet
    /// (StationPylonData) et les formules GetStation / GetName lues par nos gabarits.
    /// </summary>
    internal static class StationPylonPanel
    {
        private const string SystemType = "StationPylon.System.SelectedBuildingUISystem";

        private static NameSystem _nameSystem;
        private static Func<object, Entity> _selectedEntity;
        private static Action<object, bool> _setVisible;
        private static Func<object, object> _getPylonData;
        private static Func<object, object> _getBinding;
        private static PropertyInfo _bindingValue;
        private static bool _warned;

        public static void Patch(Harmony harmony)
        {
            var system = Dependencies.Find(Dependencies.StationPylon)?.GetType(SystemType)
                ?? throw new TypeLoadException($"{SystemType} introuvable dans Station Pylon");

            var selected = AccessTools.PropertyGetter(typeof(InfoSectionBase), "selectedEntity")
                ?? throw new MissingMemberException(nameof(InfoSectionBase), "selectedEntity");
            var visible = AccessTools.PropertySetter(typeof(InfoSectionBase), nameof(InfoSectionBase.visible))
                ?? throw new MissingMemberException(nameof(InfoSectionBase), "visible");
            var getPylonData = AccessTools.Method(system, "GetPylonData")
                ?? throw new MissingMethodException(SystemType, "GetPylonData");
            var bindingField = AccessTools.Field(system, "_stationUiPylonDataBinding")
                ?? throw new MissingFieldException(SystemType, "_stationUiPylonDataBinding");
            _bindingValue = AccessTools.Property(bindingField.FieldType, "Value")
                ?? throw new MissingMemberException(bindingField.FieldType.Name, "Value");

            _selectedEntity = o => (Entity)selected.Invoke(o, null);
            _setVisible = (o, v) => visible.Invoke(o, new object[] { v });
            _getPylonData = o => getPylonData.Invoke(o, null);
            _getBinding = bindingField.GetValue;

            var onUpdate = AccessTools.Method(system, "OnUpdate")
                ?? throw new MissingMethodException(SystemType, "OnUpdate");
            harmony.Patch(onUpdate, postfix: new HarmonyMethod(typeof(StationPylonPanel), nameof(OnUpdatePostfix)));
            Mod.Log.Info("Panneau de Station Pylon ouvert aux totems lillois");
        }

        private static void OnUpdatePostfix(InfoSectionBase __instance)
        {
            if (__instance.visible) return;
            try
            {
                var entity = _selectedEntity(__instance);
                if (entity == Entity.Null) return;
                _nameSystem ??= World.DefaultGameObjectInjectionWorld?.GetOrCreateSystemManaged<NameSystem>();
                var name = _nameSystem?.GetDebugName(entity);
                if (name == null || !Mod.PrefabNames.Any(name.Contains)) return;

                // Même chose que Station Pylon pour ses propres pylônes.
                _setVisible(__instance, true);
                _bindingValue.SetValue(_getBinding(__instance), _getPylonData(__instance));
                __instance.RequestUpdate();
            }
            catch (Exception e)
            {
                // OnUpdate tourne à chaque image : on ne journalise l'erreur qu'une fois.
                if (_warned) return;
                _warned = true;
                Mod.Log.Warn($"Panneau Station Pylon indisponible sur les totems : {e.GetBaseException().Message}");
            }
        }
    }
}
