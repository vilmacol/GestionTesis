using System;
using System.Collections.Generic;

namespace SistemaBase.Models
{
    public partial class Usuario
    {
        public Usuario()
        {
            HistorialSolicituds = new HashSet<HistorialSolicitud>();
            RevisionDecanos = new HashSet<RevisionDecano>();
            SolicitudDocumentos = new HashSet<SolicitudDocumento>();
        }

        public int IdUsuario { get; set; }
        public string CodigoUsuario { get; set; } = null!;
        public string PasswordHash { get; set; } = null!;
        public DateTime FecCreacion { get; set; }
        public int IdGrupo { get; set; }
        public int IdPersona { get; set; }
        public string? Activo { get; set; }

        public virtual GruposUsuario IdGrupoNavigation { get; set; } = null!;
        public virtual Persona IdPersonaNavigation { get; set; } = null!;
        public virtual ICollection<HistorialSolicitud> HistorialSolicituds { get; set; }
        public virtual ICollection<RevisionDecano> RevisionDecanos { get; set; }
        public virtual ICollection<SolicitudDocumento> SolicitudDocumentos { get; set; }
    }
}
