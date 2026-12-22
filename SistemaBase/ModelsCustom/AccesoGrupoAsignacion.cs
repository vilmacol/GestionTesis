namespace SistemaBase.ModelsCustom
{
    public class AccesoGrupoAsignacion
    {
        public int IdGrupo { get; set; }
        public string? CodigoGrupo { get; set; }
        public string? DescripcionGrupo { get; set; }
        public List<AccesoGrupoForma> Formas { get; set; } = new();
        public List<AccesoGrupoEstadoSolicitud> EstadosSolicitud { get; set; } = new();
        public List<AccesoGrupoTransicion> Transiciones { get; set; } = new();
        public List<int> FormasSeleccionadas { get; set; } = new();
        public List<int> EstadosSolicitudSeleccionados { get; set; } = new();
        public List<int> TransicionesSeleccionadas { get; set; } = new();
    }

    public class AccesoGrupoForma
    {
        public int IdForma { get; set; }
        public string CodigoModulo { get; set; } = string.Empty;
        public string NomForma { get; set; } = string.Empty;
        public string? Modulo { get; set; }
        public string? Descripcion { get; set; }
        public bool Seleccionada { get; set; }
    }

    public class AccesoGrupoEstadoSolicitud
    {
        public int IdEstadoSolicitud { get; set; }
        public string Nombre { get; set; } = string.Empty;
        public string? Descripcion { get; set; }
        public bool Seleccionado { get; set; }
    }

    public class AccesoGrupoTransicion
    {
        public int IdCarreraFlujoTransicion { get; set; }
        public string Carrera { get; set; } = string.Empty;
        public string EstadoOrigen { get; set; } = string.Empty;
        public string Accion { get; set; } = string.Empty;
        public string EstadoDestino { get; set; } = string.Empty;
        public bool Seleccionada { get; set; }
    }
}
