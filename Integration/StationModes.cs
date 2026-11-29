using System;

namespace LilleTotems.Integration
{
    /// <summary>Modes de transport d'une station (voir <see cref="StationPylonLink.Modes"/>).</summary>
    [Flags]
    internal enum StationModes
    {
        None = 0,
        Bus = 1,
        Tram = 2,
        Train = 4,
        Subway = 8,
    }

    internal static class StationModesExtensions
    {
        /// <summary>
        /// Mode principal, dans l'ordre bus &lt; tram &lt; train &lt; métro (les valeurs du drapeau
        /// suivent cet ordre). Une station sans mode connu compte comme une station de métro.
        /// </summary>
        public static StationModes Top(this StationModes modes)
        {
            if (modes.Has(StationModes.Subway)) return StationModes.Subway;
            if (modes.Has(StationModes.Train)) return StationModes.Train;
            if (modes.Has(StationModes.Tram)) return StationModes.Tram;
            if (modes.Has(StationModes.Bus)) return StationModes.Bus;
            return StationModes.Subway;
        }

        public static bool Has(this StationModes modes, StationModes mode) => (modes & mode) != 0;
    }
}
