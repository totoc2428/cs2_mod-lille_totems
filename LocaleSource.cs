using System.Collections.Generic;
using Colossal;

namespace LilleTotems
{
    /// <summary>
    /// Noms et descriptions des totems dans le menu du jeu, en français (langues « fr-* »)
    /// ou en anglais (toutes les autres).
    /// </summary>
    public class LocaleSource : IDictionarySource
    {
        private readonly bool _french;

        public LocaleSource(bool french)
        {
            _french = french;
        }

        public IEnumerable<KeyValuePair<string, string>> ReadEntries(IList<IDictionaryEntryError> errors, Dictionary<string, int> indexCounts)
        {
            string T(string french, string english) => _french ? french : english;

            return new Dictionary<string, string>
            {
                { "Assets.NAME[LilleTotemCube]", T("Totem métro lillois (cube M)", "Lille metro totem (M cube)") },
                { "Assets.DESCRIPTION[LilleTotemCube]", T(
                    "Cube lumineux sur mât qui signale les stations du métro de Lille. Il porte le logo métro de l'exploitant de la ville, qui s'allume en rouge la nuit. Sélectionner le totem pour le relier à une station (Station Pylon).",
                    "Lit cube on a pole marking Lille metro stations. It shows the city operator's subway logo, glowing red at night. Select the totem to link it to a station (Station Pylon).") },
                { "Assets.NAME[LilleTotemInfo]", T("Totem d'information de station", "Station information totem") },
                { "Assets.DESCRIPTION[LilleTotemInfo]", T(
                    "Totem d'information au style lillois : logo de l'exploitant, nom de la station, lignes desservies et plan du réseau. Sélectionner le totem pour le relier à une station (Station Pylon).",
                    "Lille-style information totem: operator logo, station name, served lines and network map. Select the totem to link it to a station (Station Pylon).") },            };
        }

        public void Unload() { }
    }
}
