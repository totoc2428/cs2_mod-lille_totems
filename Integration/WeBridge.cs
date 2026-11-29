using System;
using System.IO;
using System.Reflection;

namespace LilleTotems.Integration
{
    /// <summary>
    /// Enregistre nos gabarits auprès de Write Everywhere, comme Station Pylon
    /// (StationPylon.Mod.RegisterModFiles), mais par réflexion : la classe pont de WE
    /// est marquée [Obsolete(error)] pour interdire la référence directe.
    ///
    /// WE charge alors :
    /// - layouts/*.welayout.xml : sous-gabarits, appelables en « LilleTotems:Nom » ;
    /// - layouts/**/&lt;Prefab&gt;.wedefault.xml : gabarit appliqué automatiquement à
    ///   chaque objet du prefab de ce nom (LilleTotemCube, LilleTotemInfo).
    /// </summary>
    internal static class WeBridge
    {
        private const string BridgeType = "BelzontWE.Bridge.TemplatesManagementBridge";

        public static void RegisterLayouts(Assembly mainAssembly, string layoutsFolder)
        {
            if (!Directory.Exists(layoutsFolder))
            {
                Mod.Log.Error($"Dossier des gabarits introuvable : {layoutsFolder}");
                return;
            }
            var bridge = Dependencies.Find(Dependencies.WriteEverywhere)?.GetType(BridgeType)
                ?? throw new TypeLoadException($"{BridgeType} introuvable dans Write Everywhere");

            var registerTemplates = bridge.GetMethod("RegisterCustomTemplates", new[] { typeof(Assembly), typeof(string) })
                ?? throw new MissingMethodException(BridgeType, "RegisterCustomTemplates");
            var ok = (bool)registerTemplates.Invoke(null, new object[] { mainAssembly, layoutsFolder });

            // Rend aussi les gabarits visibles dans la liste « charger un gabarit » de WE.
            bridge.GetMethod("RegisterLoadableTemplatesFolder", new[] { typeof(Assembly), typeof(string) })
                ?.Invoke(null, new object[] { mainAssembly, layoutsFolder });

            Mod.Log.Info(ok
                ? $"Gabarits Write Everywhere enregistrés depuis {layoutsFolder}"
                : $"Write Everywhere a refusé le dossier {layoutsFolder}");
        }
    }
}
