using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;
using SistemaBase.Filters;
using SistemaBase.Helpers;
using SistemaBase.Models;
using SistemaBase.ModelsCustom;
using System.Globalization;
using System.Security.Claims;
using System.Text;

namespace SistemaBase.Controllers
{
    [Authorize]
    [AccesoPantalla("ENTDOC")]
    public class EntradaDocController : Controller
    {
        private const long MaxFileSize = 20 * 1024 * 1024;
        // Límite total del envío: permite varios documentos de hasta 20 MB cada uno (el límite por defecto es 30 MB en total).
        private const int MaxRequestSize = 200 * 1024 * 1024;
        private readonly UAADbContext _context;
        private readonly IWebHostEnvironment _environment;

        public EntradaDocController(UAADbContext context, IWebHostEnvironment environment)
        {
            _context = context;
            _environment = environment;
        }

        public async Task<IActionResult> Index()
        {
            return View(await CrearViewModel());
        }

        [HttpGet]
        public async Task<IActionResult> Edit(int id)
        {
            if (!await UsuarioEsSecretaria())
            {
                return Forbid();
            }

            var datos = await ObtenerDatosEdicion(id);
            if (datos == null)
            {
                return NotFound();
            }

            if (!await SolicitudReglas.PuedeEditarseAsync(_context, datos.IdEstadoSolicitud, datos.IdCarrera))
            {
                TempData["Error"] = SolicitudReglas.MensajeNoEditable;
                return RedirectToAction("Detalle", "RevisionSolicitud", new { id });
            }

            var model = await CrearViewModelEdicion(id);
            return model == null ? NotFound() : View("Index", model);
        }

        private sealed record DatosEdicion(int IdAlumno, int IdEstadoSolicitud, int IdCarrera);

        private Task<DatosEdicion?> ObtenerDatosEdicion(int idSolicitudTesis)
        {
            return _context.SolicitudTeses
                .AsNoTracking()
                .Where(s => s.IdSolicitudTesis == idSolicitudTesis && (s.Activo == null || s.Activo == "S"))
                .Select(s => new DatosEdicion(s.IdAlumno, s.IdEstadoSolicitud, s.IdAlumnoNavigation.IdCarrera))
                .FirstOrDefaultAsync();
        }

        [HttpGet]
        public async Task<IActionResult> DocumentosPorCarrera(int idCarrera)
        {
            var documentos = await ObtenerDocumentosRequeridos(idCarrera);
            return Json(documentos);
        }

        [HttpGet]
        public async Task<IActionResult> BuscarAlumnoPorDocumento(string nroDocumento)
        {
            if (string.IsNullOrWhiteSpace(nroDocumento))
            {
                return Json(new { encontrado = false });
            }

            var documento = nroDocumento.Trim();
            var alumno = await _context.Alumnos
                .AsNoTracking()
                .Where(a => a.NroDocumento == documento && (a.Activo == null || a.Activo == "S"))
                .Select(a => new
                {
                    encontrado = true,
                    nombreAlumno = (a.Nombres + " " + a.Apellidos).Trim(),
                    nroDocumento = a.NroDocumento,
                    idCarrera = a.IdCarrera,
                    registroAcademico = a.RegistroAcademico,
                    correo = a.Correo,
                    telefono = a.Telefono
                })
                .FirstOrDefaultAsync();

            if (alumno == null)
            {
                return Json(new { encontrado = false });
            }

            return Json(alumno);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        [RequestSizeLimit(MaxRequestSize)]
        [RequestFormLimits(MultipartBodyLengthLimit = MaxRequestSize)]
        public async Task<IActionResult> Registrar(EntradaDoc model)
        {
            model.DocumentosRequeridos = await ObtenerDocumentosRequeridos(model.IdCarrera);

            ValidarDatos(model);
            await ValidarDocumentosRequeridos(model.DocumentosRequeridos);

            if (!string.IsNullOrWhiteSpace(model.NroDocumento) && model.IdCarrera > 0)
            {
                var nroDocumento = model.NroDocumento.Trim();
                var idAlumnoExistente = await _context.Alumnos
                    .AsNoTracking()
                    .Where(a => a.NroDocumento == nroDocumento)
                    .Select(a => (int?)a.IdAlumno)
                    .FirstOrDefaultAsync();

                if (idAlumnoExistente.HasValue)
                {
                    var errorCarrera = await SolicitudReglas.ValidarCambioCarreraAlumnoAsync(_context, idAlumnoExistente.Value, model.IdCarrera);
                    if (errorCarrera != null)
                    {
                        ModelState.AddModelError(nameof(model.IdCarrera), errorCarrera);
                    }
                }
            }

            if (!ModelState.IsValid)
            {
                await CargarCombos(model);
                return View("Index", model);
            }

            await using var transaction = await _context.Database.BeginTransactionAsync();
            SolicitudTesi solicitud;

            try
            {
                var alumno = await ObtenerOCrearAlumno(model);
                var estadoInicial = await ObtenerEstadoInicial(model.IdCarrera);

                solicitud = new SolicitudTesi
                {
                    IdAlumno = alumno.IdAlumno,
                    IdTutor = model.IdTutor,
                    IdEstadoSolicitud = estadoInicial.IdEstadoSolicitud,
                    Tema = model.Tema,
                    ObservacionRecepcion = model.ObservacionRecepcion,
                    FechaSolicitud = DateTime.Now,
                    Activo = "S"
                };

                _context.SolicitudTeses.Add(solicitud);
                await _context.SaveChangesAsync();

                await GuardarDocumentos(solicitud.IdSolicitudTesis, model.DocumentosRequeridos);
                await RegistrarHistorial(solicitud.IdSolicitudTesis, estadoInicial.Nombre);
                await _context.SaveChangesAsync();
                await transaction.CommitAsync();
            }
            catch (DbUpdateException ex)
            {
                return await VolverConErrorDeGuardado(model, transaction, ex);
            }

            TempData["Success"] = $"Solicitud de tesis registrada correctamente. Nro. {solicitud.IdSolicitudTesis}.";
            return RedirectToAction(nameof(Index));
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        [RequestSizeLimit(MaxRequestSize)]
        [RequestFormLimits(MultipartBodyLengthLimit = MaxRequestSize)]
        public async Task<IActionResult> Edit(int id, EntradaDoc model)
        {
            if (!await UsuarioEsSecretaria())
            {
                return Forbid();
            }

            if (model.IdSolicitudTesis != id)
            {
                return BadRequest();
            }

            var datos = await ObtenerDatosEdicion(id);
            if (datos == null)
            {
                return NotFound();
            }

            if (!await SolicitudReglas.PuedeEditarseAsync(_context, datos.IdEstadoSolicitud, datos.IdCarrera))
            {
                TempData["Error"] = SolicitudReglas.MensajeNoEditable;
                return RedirectToAction("Detalle", "RevisionSolicitud", new { id });
            }

            model.EsEdicion = true;
            model.DocumentosRequeridos = await ObtenerDocumentosRequeridos(model.IdCarrera, id);

            ValidarDatos(model);
            await ValidarDocumentosRequeridos(model.DocumentosRequeridos, true);

            if (model.IdCarrera > 0)
            {
                var errorCarrera = await SolicitudReglas.ValidarCambioCarreraAlumnoAsync(_context, datos.IdAlumno, model.IdCarrera, id);
                if (errorCarrera != null)
                {
                    ModelState.AddModelError(nameof(model.IdCarrera), errorCarrera);
                }
            }

            if (!ModelState.IsValid)
            {
                await CargarCombos(model);
                return View("Index", model);
            }

            var solicitud = await _context.SolicitudTeses
                .Include(s => s.IdAlumnoNavigation)
                .Include(s => s.IdEstadoSolicitudNavigation)
                .Include(s => s.SolicitudDocumentos)
                .FirstOrDefaultAsync(s => s.IdSolicitudTesis == id && (s.Activo == null || s.Activo == "S"));

            if (solicitud == null)
            {
                return NotFound();
            }

            await using var transaction = await _context.Database.BeginTransactionAsync();

            var alumno = solicitud.IdAlumnoNavigation;
            var registroAcademico = string.IsNullOrWhiteSpace(model.RegistroAcademico)
                ? $"SIN-{model.NroDocumento.Trim()}"
                : model.RegistroAcademico.Trim();

            alumno.IdCarrera = model.IdCarrera;
            alumno.NroDocumento = model.NroDocumento.Trim();
            alumno.Nombres = model.NombreAlumno.Trim();
            alumno.RegistroAcademico = registroAcademico;
            alumno.Correo = model.Correo;
            alumno.Telefono = model.Telefono;
            alumno.Activo = "S";

            solicitud.IdTutor = model.IdTutor;
            solicitud.Tema = model.Tema;
            solicitud.ObservacionRecepcion = model.ObservacionRecepcion;

            try
            {
                await GuardarDocumentos(id, model.DocumentosRequeridos, true);

                _context.HistorialSolicituds.Add(new HistorialSolicitud
                {
                    IdSolicitudTesis = id,
                    IdUsuario = ObtenerIdUsuario(),
                    FechaMovimiento = DateTime.Now,
                    Accion = "EDICION_SECRETARIA",
                    Observacion = "Solicitud editada por secretaria.",
                    EstadoAnterior = solicitud.IdEstadoSolicitudNavigation?.Nombre,
                    EstadoNuevo = solicitud.IdEstadoSolicitudNavigation?.Nombre
                });

                await _context.SaveChangesAsync();
                await transaction.CommitAsync();
            }
            catch (DbUpdateException ex)
            {
                return await VolverConErrorDeGuardado(model, transaction, ex);
            }

            TempData["Success"] = $"Solicitud Nro. {id} actualizada correctamente.";
            return RedirectToAction("Detalle", "RevisionSolicitud", new { id });
        }

        // Si la base rechaza el guardado (por ejemplo, registro académico repetido), se informa al usuario
        // y se vuelve a mostrar el formulario con los datos cargados, sin guardar nada parcialmente.
        private async Task<IActionResult> VolverConErrorDeGuardado(EntradaDoc model, Microsoft.EntityFrameworkCore.Storage.IDbContextTransaction transaction, DbUpdateException ex)
        {
            await transaction.RollbackAsync();
            _context.ChangeTracker.Clear();
            ModelState.AddModelError(string.Empty, Helpers.DbErrorHelper.MensajeAmigable(ex));
            await CargarCombos(model);
            if (model.EsEdicion)
            {
                model.DocumentosRequeridos = await ObtenerDocumentosRequeridos(model.IdCarrera, model.IdSolicitudTesis);
            }

            return View("Index", model);
        }

        private async Task<EntradaDoc> CrearViewModel()
        {
            var model = new EntradaDoc();
            await CargarCombos(model);
            return model;
        }

        private async Task CargarCombos(EntradaDoc model)
        {
            model.Carreras = await _context.Carreras
                .AsNoTracking()
                .OrderBy(c => c.Descripcion)
                .Select(c => new SelectListItem
                {
                    Value = c.IdCarrera.ToString(),
                    Text = c.Descripcion
                })
                .ToListAsync();

            model.Tutores = await _context.Tutors
                .AsNoTracking()
                .Where(t => t.Activo == null || t.Activo == "S")
                .OrderBy(t => t.NombreCompleto)
                .Select(t => new SelectListItem
                {
                    Value = t.IdTutor.ToString(),
                    Text = t.NombreCompleto
                })
                .ToListAsync();

            model.ExtensionesPermitidas = await ObtenerAcceptExtensiones();

            if (model.IdCarrera > 0)
            {
                model.DocumentosRequeridos = await ObtenerDocumentosRequeridos(model.IdCarrera);
            }
        }

        private async Task<EntradaDoc?> CrearViewModelEdicion(int idSolicitudTesis)
        {
            var solicitud = await _context.SolicitudTeses
                .AsNoTracking()
                .Include(s => s.IdAlumnoNavigation)
                .Include(s => s.IdTutorNavigation)
                .FirstOrDefaultAsync(s => s.IdSolicitudTesis == idSolicitudTesis && (s.Activo == null || s.Activo == "S"));

            if (solicitud == null)
            {
                return null;
            }

            var model = new EntradaDoc
            {
                IdSolicitudTesis = solicitud.IdSolicitudTesis,
                EsEdicion = true,
                NombreAlumno = solicitud.IdAlumnoNavigation.Nombres,
                NroDocumento = solicitud.IdAlumnoNavigation.NroDocumento,
                IdCarrera = solicitud.IdAlumnoNavigation.IdCarrera,
                RegistroAcademico = solicitud.IdAlumnoNavigation.RegistroAcademico,
                Correo = solicitud.IdAlumnoNavigation.Correo,
                Telefono = solicitud.IdAlumnoNavigation.Telefono,
                Tema = solicitud.Tema,
                ObservacionRecepcion = solicitud.ObservacionRecepcion,
                IdTutor = solicitud.IdTutor
            };

            await CargarCombos(model);
            return model;
        }

        private async Task<List<EntradaDocDocumentoRequerido>> ObtenerDocumentosRequeridos(int idCarrera, int? idSolicitudTesis = null)
        {
            if (idCarrera <= 0)
            {
                return new List<EntradaDocDocumentoRequerido>();
            }

            var documentos = await _context.CarreraDocumentoRequeridos
                .AsNoTracking()
                .Include(c => c.IdTipoDocumentoNavigation)
                .Where(c => c.IdCarrera == idCarrera && (c.Activo == null || c.Activo == "S"))
                .OrderBy(c => c.IdTipoDocumentoNavigation.Nombre)
                .Select(c => new EntradaDocDocumentoRequerido
                {
                    IdTipoDocumento = c.IdTipoDocumento,
                    Nombre = c.IdTipoDocumentoNavigation.Nombre,
                    Observacion = c.Observacion,
                    Obligatorio = c.Obligatorio ?? true
                })
                .ToListAsync();

            if (idSolicitudTesis.HasValue)
            {
                var documentosActuales = await _context.SolicitudDocumentos
                    .AsNoTracking()
                    .Where(d => d.IdSolicitudTesis == idSolicitudTesis.Value && (d.Activo == null || d.Activo == "S"))
                    .GroupBy(d => d.IdTipoDocumento)
                    .Select(g => g.OrderByDescending(d => d.FechaCarga).First())
                    .ToDictionaryAsync(d => d.IdTipoDocumento);

                foreach (var documento in documentos)
                {
                    if (documentosActuales.TryGetValue(documento.IdTipoDocumento, out var actual))
                    {
                        documento.IdSolicitudDocumento = actual.IdSolicitudDocumento;
                        documento.NombreArchivoActual = actual.NombreArchivo;
                        documento.FechaCargaActual = actual.FechaCarga;
                    }
                }
            }

            return documentos;
        }

        private void ValidarDatos(EntradaDoc model)
        {
            if (string.IsNullOrWhiteSpace(model.NombreAlumno))
            {
                ModelState.AddModelError(nameof(model.NombreAlumno), "Ingrese el nombre del alumno.");
            }

            if (string.IsNullOrWhiteSpace(model.NroDocumento))
            {
                ModelState.AddModelError(nameof(model.NroDocumento), "Ingrese el documento o CI.");
            }

            if (model.IdCarrera <= 0)
            {
                ModelState.AddModelError(nameof(model.IdCarrera), "Seleccione una carrera.");
            }
        }

        private async Task ValidarDocumentosRequeridos(List<EntradaDocDocumentoRequerido> documentos, bool esEdicion = false)
        {
            var extensionesPermitidas = await ObtenerExtensionesPermitidas();

            if (!extensionesPermitidas.Any())
            {
                ModelState.AddModelError(string.Empty, "No existen extensiones activas configuradas para cargar documentos.");
                return;
            }

            foreach (var documento in documentos.Where(d => d.Obligatorio))
            {
                var archivo = Request.Form.Files.FirstOrDefault(f => f.Name == NombreInputDocumento(documento.IdTipoDocumento));
                if ((archivo == null || archivo.Length == 0) && (!esEdicion || string.IsNullOrWhiteSpace(documento.NombreArchivoActual)))
                {
                    ModelState.AddModelError(string.Empty, $"Debe cargar el documento: {documento.Nombre}.");
                }
            }

            foreach (var archivo in Request.Form.Files)
            {
                if (archivo.Length > MaxFileSize)
                {
                    ModelState.AddModelError(string.Empty, $"El archivo {archivo.FileName} supera los 20 MB.");
                }

                var extension = Path.GetExtension(archivo.FileName).ToLowerInvariant();
                if (!extensionesPermitidas.Contains(extension))
                {
                    ModelState.AddModelError(string.Empty, $"El archivo {archivo.FileName} no tiene un formato permitido. Extensiones permitidas: {string.Join(", ", extensionesPermitidas)}.");
                }
            }
        }

        private async Task<Alumno> ObtenerOCrearAlumno(EntradaDoc model)
        {
            var nroDocumento = model.NroDocumento.Trim();
            var registroAcademico = string.IsNullOrWhiteSpace(model.RegistroAcademico)
                ? $"SIN-{nroDocumento}"
                : model.RegistroAcademico.Trim();

            var alumno = await _context.Alumnos.FirstOrDefaultAsync(a => a.NroDocumento == nroDocumento);
            if (alumno == null)
            {
                alumno = new Alumno
                {
                    IdCarrera = model.IdCarrera,
                    NroDocumento = nroDocumento,
                    Nombres = model.NombreAlumno.Trim(),
                    Apellidos = string.Empty,
                    RegistroAcademico = registroAcademico,
                    Correo = model.Correo,
                    Telefono = model.Telefono,
                    Activo = "S",
                    FechaRegistro = DateTime.Now
                };

                _context.Alumnos.Add(alumno);
                await _context.SaveChangesAsync();
                return alumno;
            }

            alumno.IdCarrera = model.IdCarrera;
            alumno.Nombres = model.NombreAlumno.Trim();
            alumno.RegistroAcademico = registroAcademico;
            alumno.Correo = model.Correo;
            alumno.Telefono = model.Telefono;
            alumno.Activo = "S";
            await _context.SaveChangesAsync();

            return alumno;
        }

        private async Task<EstadoSolicitud> ObtenerEstadoInicial(int idCarrera)
        {
            var carrera = await _context.Carreras
                .AsNoTracking()
                .Include(c => c.IdEstadoInicialTesisNavigation)
                .FirstOrDefaultAsync(c => c.IdCarrera == idCarrera);

            if (carrera?.IdEstadoInicialTesisNavigation != null)
            {
                return carrera.IdEstadoInicialTesisNavigation;
            }

            var estado = await _context.EstadoSolicituds
                .FirstOrDefaultAsync(e => (e.Activo == null || e.Activo == "S") && e.Nombre.Contains("PENDIENTE"));

            if (estado != null)
            {
                return estado;
            }

            estado = await _context.EstadoSolicituds
                .FirstOrDefaultAsync(e => e.Activo == null || e.Activo == "S");

            if (estado == null)
            {
                throw new InvalidOperationException("No existe un estado de solicitud activo configurado.");
            }

            return estado;
        }

        private async Task GuardarDocumentos(int idSolicitudTesis, List<EntradaDocDocumentoRequerido> documentos, bool reemplazarExistentes = false)
        {
            foreach (var documento in documentos)
            {
                var archivo = Request.Form.Files.FirstOrDefault(f => f.Name == NombreInputDocumento(documento.IdTipoDocumento));
                if (archivo == null || archivo.Length == 0)
                {
                    continue;
                }

                var extension = Path.GetExtension(archivo.FileName).ToLowerInvariant();
                byte[] contenido;

                await using (var memoryStream = new MemoryStream())
                {
                    await archivo.CopyToAsync(memoryStream);
                    contenido = memoryStream.ToArray();
                }

                if (reemplazarExistentes)
                {
                    var anteriores = await _context.SolicitudDocumentos
                        .Where(d => d.IdSolicitudTesis == idSolicitudTesis
                            && d.IdTipoDocumento == documento.IdTipoDocumento
                            && (d.Activo == null || d.Activo == "S"))
                        .ToListAsync();

                    foreach (var anterior in anteriores)
                    {
                        anterior.Activo = "N";
                    }
                }

                _context.SolicitudDocumentos.Add(new SolicitudDocumento
                {
                    IdSolicitudTesis = idSolicitudTesis,
                    IdTipoDocumento = documento.IdTipoDocumento,
                    NombreArchivo = archivo.FileName,
                    RutaArchivo = "BD",
                    Extension = extension.TrimStart('.').ToUpperInvariant(),
                    ArchivoContenido = contenido,
                    ContentType = string.IsNullOrWhiteSpace(archivo.ContentType) ? ObtenerContentType(extension) : archivo.ContentType,
                    TamanoKb = (int)Math.Ceiling(archivo.Length / 1024.0),
                    FechaCarga = DateTime.Now,
                    IdUsuarioCarga = ObtenerIdUsuario(),
                    Activo = "S"
                });
            }
        }

        private async Task RegistrarHistorial(int idSolicitudTesis, string estadoNuevo)
        {
            _context.HistorialSolicituds.Add(new HistorialSolicitud
            {
                IdSolicitudTesis = idSolicitudTesis,
                IdUsuario = ObtenerIdUsuario(),
                FechaMovimiento = DateTime.Now,
                Accion = "REGISTRO_RECEPCION",
                Observacion = "Solicitud registrada por recepción.",
                EstadoNuevo = estadoNuevo
            });

            await Task.CompletedTask;
        }

        // El filtro AccesoPantalla garantiza que la sesión tiene un IdUsuario válido; no se usa un usuario por defecto.
        private int ObtenerIdUsuario()
        {
            return int.Parse(User.FindFirstValue("IdUsuario")!);
        }

        private async Task<bool> UsuarioEsSecretaria()
        {
            var idGrupo = int.TryParse(User.FindFirstValue("IdGrupo"), out var parsed) ? parsed : (int?)null;
            if (!idGrupo.HasValue)
            {
                return false;
            }

            var grupo = await _context.GruposUsuarios
                .AsNoTracking()
                .Where(g => g.IdGrupo == idGrupo.Value)
                .Select(g => new { g.CodigoGrupo, g.Descripcion })
                .FirstOrDefaultAsync();

            if (grupo == null)
            {
                return false;
            }

            var codigo = NormalizarTexto(grupo.CodigoGrupo);
            var descripcion = NormalizarTexto(grupo.Descripcion);

            return codigo.Contains("SECRETAR") || descripcion.Contains("SECRETAR");
        }

        private static string NormalizarTexto(string? texto)
        {
            if (string.IsNullOrWhiteSpace(texto))
            {
                return string.Empty;
            }

            var normalizado = texto.Normalize(NormalizationForm.FormD);
            var sinAcentos = new string(normalizado
                .Where(c => CharUnicodeInfo.GetUnicodeCategory(c) != UnicodeCategory.NonSpacingMark)
                .ToArray());

            return sinAcentos.ToUpperInvariant();
        }

        private static string NombreInputDocumento(int idTipoDocumento)
        {
            return $"documento_{idTipoDocumento}";
        }

        private async Task<List<string>> ObtenerExtensionesPermitidas()
        {
            return await _context.TipoExtensions
                .AsNoTracking()
                .Where(e => e.Activo == null || e.Activo == "S")
                .OrderBy(e => e.Extension)
                .Select(e => e.Extension.ToLower())
                .ToListAsync();
        }

        private async Task<string> ObtenerAcceptExtensiones()
        {
            var extensiones = await ObtenerExtensionesPermitidas();
            return string.Join(",", extensiones);
        }

        private static string ObtenerContentType(string extension)
        {
            return extension.ToLowerInvariant() switch
            {
                ".pdf" => "application/pdf",
                ".doc" => "application/msword",
                ".docx" => "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                ".xls" => "application/vnd.ms-excel",
                ".xlsx" => "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                _ => "application/octet-stream"
            };
        }

        private static string LimpiarNombreArchivo(string nombre)
        {
            var caracteresInvalidos = Path.GetInvalidFileNameChars();
            var limpio = new string(nombre.Select(c => caracteresInvalidos.Contains(c) ? '_' : c).ToArray());
            limpio = limpio.Trim();

            return string.IsNullOrWhiteSpace(limpio) ? "archivo" : limpio;
        }
    }
}
