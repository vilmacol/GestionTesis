using System.Globalization;
using System.Text;
using Microsoft.EntityFrameworkCore;
using SistemaBase.Models;

namespace SistemaBase.Helpers
{
    /// <summary>
    /// Reglas de negocio de la solicitud de tesis compartidas entre la carga (EntradaDoc) y la revisión.
    /// </summary>
    public static class SolicitudReglas
    {
        public const string MensajeNoEditable = "Solo se pueden editar solicitudes que estén en el estado inicial de su carrera o en estado rechazado.";

        /// <summary>
        /// Estado con el que nace una solicitud de la carrera: el configurado en la carrera o, si no hay, PENDIENTE.
        /// </summary>
        public static async Task<int?> ObtenerIdEstadoInicialAsync(UAADbContext context, int idCarrera)
        {
            var idConfigurado = await context.Carreras
                .AsNoTracking()
                .Where(c => c.IdCarrera == idCarrera)
                .Select(c => c.IdEstadoInicialTesis)
                .FirstOrDefaultAsync();

            if (idConfigurado.HasValue)
            {
                return idConfigurado;
            }

            return await context.EstadoSolicituds
                .AsNoTracking()
                .Where(e => (e.Activo == null || e.Activo == "S") && e.Nombre.Contains("PENDIENTE"))
                .Select(e => (int?)e.IdEstadoSolicitud)
                .FirstOrDefaultAsync();
        }

        /// <summary>
        /// Secretaría solo puede editar la solicitud cuando está en el estado inicial de su carrera o fue rechazada.
        /// </summary>
        public static async Task<bool> PuedeEditarseAsync(UAADbContext context, int idEstadoActual, int idCarrera)
        {
            if (await ObtenerIdEstadoInicialAsync(context, idCarrera) == idEstadoActual)
            {
                return true;
            }

            var nombreEstado = await context.EstadoSolicituds
                .AsNoTracking()
                .Where(e => e.IdEstadoSolicitud == idEstadoActual)
                .Select(e => e.Nombre)
                .FirstOrDefaultAsync();

            return Normalizar(nombreEstado).Contains("RECHAZ");
        }

        /// <summary>
        /// La carrera de una solicitud se toma del alumno. Si el alumno ya tiene solicitudes activas en otra carrera,
        /// no se permite cambiarla porque esas solicitudes cambiarían de flujo y de documentos requeridos.
        /// Devuelve el mensaje de error, o null si el cambio es válido.
        /// </summary>
        public static async Task<string?> ValidarCambioCarreraAlumnoAsync(UAADbContext context, int idAlumno, int idCarreraNueva, int? idSolicitudExcluida = null)
        {
            var alumno = await context.Alumnos
                .AsNoTracking()
                .Where(a => a.IdAlumno == idAlumno)
                .Select(a => new { a.IdCarrera, Carrera = a.IdCarreraNavigation.Descripcion })
                .FirstOrDefaultAsync();

            if (alumno == null || alumno.IdCarrera == idCarreraNueva)
            {
                return null;
            }

            var tieneOtrasSolicitudes = await context.SolicitudTeses
                .AsNoTracking()
                .AnyAsync(s => s.IdAlumno == idAlumno
                    && (s.Activo == null || s.Activo == "S")
                    && (!idSolicitudExcluida.HasValue || s.IdSolicitudTesis != idSolicitudExcluida.Value));

            return tieneOtrasSolicitudes
                ? $"El alumno ya tiene solicitudes registradas en la carrera {alumno.Carrera}. No se puede cambiar su carrera porque esas solicitudes dependen de ella."
                : null;
        }

        public static string Normalizar(string? texto)
        {
            if (string.IsNullOrWhiteSpace(texto))
            {
                return string.Empty;
            }

            var sinAcentos = new string(texto.Normalize(NormalizationForm.FormD)
                .Where(c => CharUnicodeInfo.GetUnicodeCategory(c) != UnicodeCategory.NonSpacingMark)
                .ToArray());

            return sinAcentos.ToUpperInvariant();
        }
    }
}
