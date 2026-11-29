using Colossal.Serialization.Entities;
using Unity.Entities;

namespace LilleTotems.Domain
{
    /// <summary>
    /// Logos choisis pour un cube M, dans le menu de son panneau d'information.
    /// Les paires mettent le premier mode sur les faces nord-sud (avant, arrière) et le second
    /// sur les faces est-ouest (côtés). Valeurs enregistrées dans les sauvegardes : ne pas les renuméroter.
    /// </summary>
    public enum CubeLogoChoice : uint
    {
        /// <summary>Selon les modes de la station (comportement par défaut, sans composant).</summary>
        Auto = 0,
        Subway = 1,
        Tram = 2,
        Train = 3,
        SubwayTram = 4,
        SubwayTrain = 5,
        TrainTram = 6,
    }

    /// <summary>
    /// Choix de logo d'un cube M, posé sur l'objet quand le joueur choisit autre chose
    /// qu'« Automatique ». Enregistré dans la sauvegarde avec l'objet.
    /// </summary>
    public struct CubeLogoData : IComponentData, ISerializable
    {
        private const uint Version = 1;

        public CubeLogoChoice m_Choice;

        public CubeLogoData(CubeLogoChoice choice)
        {
            m_Choice = choice;
        }

        public void Serialize<TWriter>(TWriter writer) where TWriter : IWriter
        {
            writer.Write(Version);
            writer.Write((uint)m_Choice);
        }

        public void Deserialize<TReader>(TReader reader) where TReader : IReader
        {
            reader.Read(out uint version);
            reader.Read(out uint choice);
            m_Choice = choice <= (uint)CubeLogoChoice.TrainTram ? (CubeLogoChoice)choice : CubeLogoChoice.Auto;
        }
    }
}
