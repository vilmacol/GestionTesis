using System;
using System.Collections.Generic;

namespace SistemaBase.Models
{
    public partial class Forma
    {
        public Forma()
        {
            GruposUsuarios = new HashSet<GruposUsuario>();
        }

        public int IdForma { get; set; }
        public int IdModulo { get; set; }
        public string NomForma { get; set; } = null!;
        public string? Descripcion { get; set; }

        public virtual Modulo IdModuloNavigation { get; set; } = null!;

        public virtual ICollection<GruposUsuario> GruposUsuarios { get; set; }
    }
}
