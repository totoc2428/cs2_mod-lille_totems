using System;
using System.Collections.Generic;
using System.Reflection;
using LilleTotems.Domain;
using LilleTotems.Systems;
using Unity.Entities;

namespace LilleTotems.Integration
{
    /// <summary>Couleur d'un logo, selon le fond sur lequel il est dessiné.</summary>
    internal enum LogoColour
    {
        /// <summary>Blanc, pour fond sombre (cube rouge du totem d'information).</summary>
        White,
        /// <summary>Marron de l'exploitant, pour fond clair (plaques blanches des bouches). « Black » chez SEV.</summary>
        Black,
        /// <summary>Rouge, pour les faces lumineuses du cube M.</summary>
        Red,
    }

    /// <summary>
    /// Logos de mode (métro, tram, train, bus) de l'exploitant de la ville. Les noms renvoyés sont
    /// des images de l'atlas « StationEntranceVisuals:main ».
    ///
    /// L'image vient d'abord de Lille Transport (rôle « &lt;Mode&gt;&lt;Couleur&gt; », par exemple
    /// « TrainRed »). Sans elle (Lille Transport absent, ou exploitant qui ne la fournit pas),
    /// on prend les formules de Station Entrance Visuals (SEV), puis ses icônes génériques.
    /// </summary>
    internal static class SevLogos
    {
        private const string DisplaySettingsType = "StationEntranceVisuals.Formulas.DisplaySettings";
        private const string Transparent = "Transparent";

        private static Func<Entity, Dictionary<string, string>, string> _subwayIcon;
        private static Func<Entity, Dictionary<string, string>, string> _trainIcon;
        private static Func<Entity, Dictionary<string, string>, string> _operatorIconWhite;

        // Réutilisé à chaque appel (les formules WE tournent sur le fil principal).
        private static readonly Dictionary<string, string> Vars = new Dictionary<string, string>();

        public static void Bind()
        {
            var display = Dependencies.Find(Dependencies.StationEntranceVisuals)?.GetType(DisplaySettingsType)
                ?? throw new TypeLoadException($"{DisplaySettingsType} introuvable");
            _subwayIcon = Bind(display, "GetSubwayOperatorIcon");
            _operatorIconWhite = Bind(display, "GetOperatorIconWhite");
            _trainIcon = TryBind(display, "GetTrainOperatorIcon");
            Mod.Log.Info("Formules de logos de Station Entrance Visuals reliées");
        }

        private static Func<Entity, Dictionary<string, string>, string> TryBind(Type type, string name)
        {
            try
            {
                return Bind(type, name);
            }
            catch (MissingMethodException)
            {
                Mod.Log.Warn($"{type.FullName}.{name} introuvable : logo générique à la place");
                return null;
            }
        }

        private static Func<Entity, Dictionary<string, string>, string> Bind(Type type, string name)
        {
            var method = type.GetMethod(name, BindingFlags.Public | BindingFlags.Static, null,
                             new[] { typeof(Entity), typeof(Dictionary<string, string>) }, null)
                         ?? throw new MissingMethodException(type.FullName, name);
            return (Func<Entity, Dictionary<string, string>, string>)Delegate.CreateDelegate(
                typeof(Func<Entity, Dictionary<string, string>, string>), method);
        }

        /// <summary>Logo du mode principal de la station (bus &lt; tram &lt; train &lt; métro).</summary>
        public static string Station(Entity entity, LogoColour colour) =>
            Logo(entity, StationPylonLink.Modes(entity).Top(), colour);

        /// <summary>
        /// Logo d'une face du cube M, en rouge. Le choix fait dans le panneau du cube
        /// (<see cref="CubeLogoData"/>) l'emporte : un mode sur les quatre faces, ou une paire
        /// (premier mode au nord-sud, sur les faces avant et arrière ; second à l'est-ouest, sur les côtés).
        /// En automatique, les modes de la station parmi métro, train et tram, dans cet ordre : les
        /// deux premiers présents forment la paire, un seul occupe les quatre faces, aucun donne le M.
        /// </summary>
        public static string Cube(Entity entity, bool northSouth)
        {
            var (first, second) = CubeModes(entity);
            return Logo(entity, northSouth ? first : second, LogoColour.Red);
        }

        private static readonly StationModes[] CubeOrder = { StationModes.Subway, StationModes.Train, StationModes.Tram };

        private static (StationModes northSouth, StationModes eastWest) CubeModes(Entity entity)
        {
            var world = World.DefaultGameObjectInjectionWorld;
            var choice = world == null ? CubeLogoChoice.Auto : CubeLogoSection.Choice(world.EntityManager, entity);
            switch (choice)
            {
                case CubeLogoChoice.Subway: return (StationModes.Subway, StationModes.Subway);
                case CubeLogoChoice.Tram: return (StationModes.Tram, StationModes.Tram);
                case CubeLogoChoice.Train: return (StationModes.Train, StationModes.Train);
                case CubeLogoChoice.SubwayTram: return (StationModes.Subway, StationModes.Tram);
                case CubeLogoChoice.SubwayTrain: return (StationModes.Subway, StationModes.Train);
                case CubeLogoChoice.TrainTram: return (StationModes.Train, StationModes.Tram);
            }
            var modes = StationPylonLink.Modes(entity);
            StationModes a = StationModes.None, b = StationModes.None;
            foreach (var mode in CubeOrder)
            {
                if (!modes.Has(mode)) continue;
                if (a == StationModes.None) a = mode;
                else if (b == StationModes.None) b = mode;
            }
            if (a == StationModes.None) a = StationModes.Subway;
            return (a, b == StationModes.None ? a : b);
        }

        /// <summary>Logo d'un mode dans une couleur, avec repli sur SEV puis sur l'icône générique.</summary>
        public static string Logo(Entity entity, StationModes mode, LogoColour colour)
        {
            var image = OperatorBranding.Image(RoleName(mode) + colour);
            if (image != OperatorBranding.Transparent) return image;
            // Pas de rouge chez SEV : le cube prend alors la version foncée
            return FromSev(entity, mode, colour == LogoColour.White);
        }

        private static string RoleName(StationModes mode) => mode switch
        {
            StationModes.Bus => "Bus",
            StationModes.Tram => "Tram",
            StationModes.Train => "Train",
            _ => "Subway",
        };

        private static string FromSev(Entity entity, StationModes mode, bool white)
        {
            var generic = Generic(mode, white);
            try
            {
                string icon = null;
                // SEV n'a le tram et le bus qu'en blanc : on les garde aussi sur fond clair (bon
                // mode, contraste faible) plutôt que de montrer un autre mode.
                var whiteOnly = mode == StationModes.Tram || mode == StationModes.Bus;
                if ((white || whiteOnly) && _operatorIconWhite != null)
                {
                    Vars.Clear();
                    Vars["lineType"] = RoleName(mode);
                    icon = _operatorIconWhite(entity, Vars);
                }
                else if (!white && mode == StationModes.Subway && _subwayIcon != null)
                {
                    Vars.Clear();
                    icon = _subwayIcon(entity, Vars);
                }
                else if (!white && mode == StationModes.Train && _trainIcon != null)
                {
                    Vars.Clear();
                    icon = _trainIcon(entity, Vars);
                }
                return string.IsNullOrEmpty(icon) || icon == Transparent ? generic : icon;
            }
            catch (Exception e)
            {
                Mod.Log.Debug($"Logo {RoleName(mode)} indisponible : {e.Message}");
                return generic;
            }
        }

        /// <summary>
        /// Icônes génériques de l'atlas « main » de SEV (le tram et le bus n'existent qu'en blanc).
        /// </summary>
        private static string Generic(StationModes mode, bool white) => mode switch
        {
            StationModes.Tram => "TramGenericWhite",
            StationModes.Bus => "BusGenericWhite",
            StationModes.Train => white ? "GenericTrainOperatorWhite" : "GenericTrainOperatorBlack",
            _ => white ? "GenericSubwayOperatorWhite" : "GenericSubwayOperatorBlack",
        };
    }
}
