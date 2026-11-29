using System;
using Colossal.UI.Binding;
using Game.Common;
using Game.SceneFlow;
using Game.UI;
using Game.UI.InGame;
using LilleTotems.Domain;
using Unity.Entities;

namespace LilleTotems.Systems
{
    /// <summary>
    /// Section « Logos du cube » du panneau d'information, visible quand un LilleTotemCube est
    /// sélectionné. Le menu déroulant est dessiné par le module d'interface Resources/LilleTotems.mjs,
    /// qui associe son composant au nom complet de cette classe.
    ///
    /// Liaisons (groupe « LilleTotems ») :
    ///   CubeLogo        valeur : choix du cube sélectionné (<see cref="CubeLogoChoice"/>) ;
    ///   CubeLogoLabels  valeur : titre puis libellés des choix, séparés par « | », dans la langue du jeu ;
    ///   SetCubeLogo     déclencheur : nouveau choix pour le cube sélectionné.
    /// </summary>
    public class CubeLogoSection : InfoSectionBase
    {
        public const string Group = "LilleTotems";
        private const string CubePrefab = "LilleTotemCube";

        private NameSystem _nameSystem;
        private ValueBinding<int> _choice;
        private ValueBinding<string> _labels;
        private string _labelsLocale;

        protected override string group => Group;

        protected override void OnCreate()
        {
            base.OnCreate();
            m_InfoUISystem.AddMiddleSection(this);
            _nameSystem = World.GetOrCreateSystemManaged<NameSystem>();
            AddBinding(_choice = new ValueBinding<int>(Group, "CubeLogo", 0));
            AddBinding(_labels = new ValueBinding<string>(Group, "CubeLogoLabels", string.Empty));
            AddBinding(new TriggerBinding<int>(Group, "SetCubeLogo", OnSetChoice));
        }

        protected override void OnUpdate()
        {
            base.OnUpdate();
            var entity = selectedEntity;
            visible = entity != Entity.Null && (_nameSystem.GetDebugName(entity)?.Contains(CubePrefab) ?? false);
            if (!visible) return;
            UpdateLabels();
            _choice.Update((int)Choice(EntityManager, entity));
            RequestUpdate();
        }

        /// <summary>Choix enregistré sur un cube, Auto sans composant.</summary>
        public static CubeLogoChoice Choice(EntityManager em, Entity entity) =>
            entity != Entity.Null && em.Exists(entity) && em.HasComponent<CubeLogoData>(entity)
                ? em.GetComponentData<CubeLogoData>(entity).m_Choice
                : CubeLogoChoice.Auto;

        private void OnSetChoice(int value)
        {
            var entity = selectedEntity;
            if (entity == Entity.Null || !EntityManager.Exists(entity)) return;
            if (value < 0 || value > (int)CubeLogoChoice.TrainTram) return;
            var choice = (CubeLogoChoice)value;
            if (choice == CubeLogoChoice.Auto)
            {
                if (EntityManager.HasComponent<CubeLogoData>(entity)) EntityManager.RemoveComponent<CubeLogoData>(entity);
            }
            else if (EntityManager.HasComponent<CubeLogoData>(entity))
            {
                EntityManager.SetComponentData(entity, new CubeLogoData(choice));
            }
            else
            {
                EntityManager.AddComponentData(entity, new CubeLogoData(choice));
            }
            // Signale la modification : Write Everywhere redessine alors le cube.
            if (!EntityManager.HasComponent<Updated>(entity)) EntityManager.AddComponent<Updated>(entity);
            _choice.Update(value);
            Mod.Log.Info($"Cube {entity.Index} : logos « {choice} »");
        }

        private void UpdateLabels()
        {
            var locale = GameManager.instance?.localizationManager?.activeLocaleId ?? string.Empty;
            if (locale == _labelsLocale) return;
            _labelsLocale = locale;
            var french = locale.StartsWith("fr", StringComparison.OrdinalIgnoreCase);
            _labels.Update(string.Join("|", french
                ? new[] { "Logos du cube", "Automatique (selon la station)", "Métro", "Tram", "Train", "Métro et tram", "Métro et train", "Train et tram" }
                : new[] { "Cube logos", "Automatic (from the station)", "Metro", "Tram", "Train", "Metro and tram", "Metro and train", "Train and tram" }));
        }

        protected override void Reset() { }

        protected override void OnProcess() { }

        public override void OnWriteProperties(IJsonWriter writer) { }
    }
}
