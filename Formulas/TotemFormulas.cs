using System.Collections.Generic;
using LilleTotems.Integration;
using Unity.Entities;

namespace LilleTotems.Formulas
{
    /// <summary>
    /// Formules Write Everywhere des totems, appelées depuis les gabarits sous la forme
    /// « &amp;LilleTotems.Formulas.TotemFormulas;NomDeLaMethode ».
    /// WE accepte toute méthode publique statique (Entity[, Dictionary]) qui renvoie une valeur.
    ///
    /// Les gabarits n'appellent que ces formules, jamais celles des mods facultatifs
    /// (Station Pylon, Lille Transport) : chacune renvoie une valeur neutre si son mod manque.
    /// </summary>
    public static class TotemFormulas
    {
        /// <summary>
        /// Logo des faces nord-sud (avant, arrière) du cube M, en rouge : métro si la station en a,
        /// sinon tram, sinon métro.
        /// </summary>
        public static string GetCubeLogoNS(Entity entity, Dictionary<string, string> vars) => SevLogos.Cube(entity, northSouth: true);

        /// <summary>
        /// Logo des faces est-ouest (côtés) du cube M, en rouge : tram si la station en a, sinon
        /// métro. Une station qui a les deux montre donc le M sur deux faces et le T sur les deux autres.
        /// </summary>
        public static string GetCubeLogoEW(Entity entity, Dictionary<string, string> vars) => SevLogos.Cube(entity, northSouth: false);

        /// <summary>
        /// Logo du mode principal de la station (bus &lt; tram &lt; train &lt; métro) en marron, pour
        /// fond clair (plaques blanches des bouches de Lille Bouches).
        /// </summary>
        public static string GetStationLogo(Entity entity, Dictionary<string, string> vars) => SevLogos.Station(entity, LogoColour.Black);

        /// <summary>Logo du mode principal de la station en blanc, pour le cube rouge du totem d'information.</summary>
        public static string GetStationLogoWhite(Entity entity, Dictionary<string, string> vars) => SevLogos.Station(entity, LogoColour.White);

        /// <summary>Ancien nom de <see cref="GetCubeLogoNS"/>, gardé pour les gabarits déjà enregistrés dans les villes.</summary>
        public static string GetMetroLogo(Entity entity, Dictionary<string, string> vars) => GetCubeLogoNS(entity, vars);

        /// <summary>Ancien nom de <see cref="GetStationLogoWhite"/>, gardé pour les gabarits déjà enregistrés dans les villes.</summary>
        public static string GetMetroLogoWhite(Entity entity, Dictionary<string, string> vars) => GetStationLogoWhite(entity, vars);

        /// <summary>Logo de marque de l'exploitant sur fond sombre (bandeau du totem d'information).</summary>
        public static string GetBrandLogo(Entity entity, Dictionary<string, string> vars) => OperatorBranding.Image("BrandOnDark");

        /// <summary>Plan du réseau de l'exploitant (cadre du totem d'information).</summary>
        public static string GetNetworkMap(Entity entity, Dictionary<string, string> vars) => OperatorBranding.Image("Map");

        /// <summary>Nom de la station du bâtiment propriétaire (totem en sous-objet), sinon de la station reliée par Station Pylon, ou vide.</summary>
        public static string GetStationName(Entity entity, Dictionary<string, string> vars) => StationPylonLink.StationName(entity, vars);

        /// <summary>Nombre de pastilles de lignes à dessiner (0 sans station).</summary>
        public static int GetLineCount(Entity entity, Dictionary<string, string> vars) => StationPylonLink.LineCount(entity, vars);

        /// <summary>
        /// Entité à donner aux formules de lignes de SEV dans le sous-gabarit LilleTotems:LineIcon
        /// (GetStation de Station Pylon, ou Entity.Null quand Station Pylon manque).
        /// </summary>
        public static Entity GetLineSource(Entity entity, Dictionary<string, string> vars) => StationPylonLink.LineSource(entity, vars);
    }
}
