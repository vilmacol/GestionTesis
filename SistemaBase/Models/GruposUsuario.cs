using System;
using System.Collections.Generic;

namespace SistemaBase.Models
{
    public partial class GruposUsuario
    {
        public GruposUsuario()
        {
            EstadoSolicituds = new HashSet<EstadoSolicitud>();
            CarreraFlujoTransicions = new HashSet<CarreraFlujoTransicion>();
            Usuarios = new HashSet<Usuario>();
            Formas = new HashSet<Forma>();
        }

        public int IdGrupo { get; set; }
        public string CodigoGrupo { get; set; } = null!;
        public string? Descripcion { get; set; }
        public int? IdFacultad { get; set; }

        public virtual Facultad? IdFacultadNavigation { get; set; }
        public virtual ICollection<EstadoSolicitud> EstadoSolicituds { get; set; }
        public virtual ICollection<CarreraFlujoTransicion> CarreraFlujoTransicions { get; set; }
        public virtual ICollection<Usuario> Usuarios { get; set; }

        public virtual ICollection<Forma> Formas { get; set; }
    }
}
