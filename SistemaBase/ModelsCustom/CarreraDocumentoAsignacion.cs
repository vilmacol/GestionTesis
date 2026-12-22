namespace SistemaBase.ModelsCustom
{
    public class CarreraDocumentoAsignacion
    {
        public int IdCarrera { get; set; }
        public string Carrera { get; set; } = string.Empty;
        public List<CarreraDocumentoAsignacionItem> Documentos { get; set; } = new();
    }

    public class CarreraDocumentoAsignacionItem
    {
        public int IdTipoDocumento { get; set; }
        public string Nombre { get; set; } = string.Empty;
        public string? Descripcion { get; set; }
        public bool Seleccionado { get; set; }
        public bool Obligatorio { get; set; }
        public string? Observacion { get; set; }
    }
}
