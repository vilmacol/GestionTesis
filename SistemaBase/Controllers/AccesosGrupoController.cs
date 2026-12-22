using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using SistemaBase.Filters;
using SistemaBase.Models;
using SistemaBase.ModelsCustom;

namespace SistemaBase.Controllers
{
    [Authorize]
    [AccesoPantalla("ACCESO")]
    public class AccesosGrupoController : Controller
    {
        private readonly UAADbContext _context;

        public AccesosGrupoController(UAADbContext context)
        {
            _context = context;
        }

        public async Task<IActionResult> Index()
        {
            var grupos = await _context.GruposUsuarios
                .AsNoTracking()
                .OrderBy(g => g.CodigoGrupo)
                .ToListAsync();

            return View(grupos);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> SincronizarPantallas()
        {
            var modulo = await _context.Modulos.FirstOrDefaultAsync(m => m.CodigoModulo == "01");
            if (modulo == null)
            {
                modulo = new Modulo
                {
                    CodigoModulo = "01",
                    Descripcion = "Sistema"
                };
                _context.Modulos.Add(modulo);
                await _context.SaveChangesAsync();
            }

            var pantallas = new List<Forma>
            {
                new() { IdModulo = modulo.IdModulo, NomForma = "ACCESO", Descripcion = "Accesos por Grupo" },
                new() { IdModulo = modulo.IdModulo, NomForma = "FORMA", Descripcion = "Formularios" },
                new() { IdModulo = modulo.IdModulo, NomForma = "MODULO", Descripcion = "Modulos" },
                new() { IdModulo = modulo.IdModulo, NomForma = "GRUPO", Descripcion = "Grupos de Usuario" },
                new() { IdModulo = modulo.IdModulo, NomForma = "USUARIO", Descripcion = "Usuarios" },
                new() { IdModulo = modulo.IdModulo, NomForma = "PERSONA", Descripcion = "Personas" },
                new() { IdModulo = modulo.IdModulo, NomForma = "ALUMNO", Descripcion = "Alumnos" },
                new() { IdModulo = modulo.IdModulo, NomForma = "FACULTAD", Descripcion = "Facultades" },
                new() { IdModulo = modulo.IdModulo, NomForma = "CARRERA", Descripcion = "Carreras" },
                new() { IdModulo = modulo.IdModulo, NomForma = "TUTOR", Descripcion = "Tutores" },
                new() { IdModulo = modulo.IdModulo, NomForma = "TIPODOC", Descripcion = "Tipos de Documento" },
                new() { IdModulo = modulo.IdModulo, NomForma = "TIPEXT", Descripcion = "Tipos de Extension" },
                new() { IdModulo = modulo.IdModulo, NomForma = "DOCCARR", Descripcion = "Documentos por Carrera" },
                new() { IdModulo = modulo.IdModulo, NomForma = "FLUJOTES", Descripcion = "Flujo de Tesis" },
                new() { IdModulo = modulo.IdModulo, NomForma = "ESTSOL", Descripcion = "Estados de Solicitud" },
                new() { IdModulo = modulo.IdModulo, NomForma = "ENTDOC", Descripcion = "Entrada de Documentos" },
                new() { IdModulo = modulo.IdModulo, NomForma = "REVSOL", Descripcion = "Revision de Solicitudes" }
            };

            foreach (var pantalla in pantallas)
            {
                var existe = await _context.Formas.AnyAsync(f => f.IdModulo == pantalla.IdModulo && f.NomForma == pantalla.NomForma);
                if (!existe)
                {
                    _context.Formas.Add(pantalla);
                }
            }

            await _context.SaveChangesAsync();
            TempData["Success"] = "Pantallas sincronizadas correctamente.";
            return RedirectToAction(nameof(Index));
        }

        public async Task<IActionResult> Asignar(int id)
        {
            var model = await CrearModelo(id);
            return model == null ? NotFound() : View(model);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Asignar(AccesoGrupoAsignacion model)
        {
            var grupo = await _context.GruposUsuarios
                .Include(g => g.Formas)
                .Include(g => g.EstadoSolicituds)
                .Include(g => g.CarreraFlujoTransicions)
                .FirstOrDefaultAsync(g => g.IdGrupo == model.IdGrupo);

            if (grupo == null)
            {
                return NotFound();
            }

            grupo.Formas.Clear();
            grupo.EstadoSolicituds.Clear();
            grupo.CarreraFlujoTransicions.Clear();

            if (model.FormasSeleccionadas.Any())
            {
                foreach (var key in model.FormasSeleccionadas)
                {
                    var forma = await _context.Formas.FindAsync(key);
                    if (forma != null)
                    {
                        grupo.Formas.Add(forma);
                    }
                }
            }

            if (model.EstadosSolicitudSeleccionados.Any())
            {
                foreach (var idEstadoSolicitud in model.EstadosSolicitudSeleccionados.Distinct())
                {
                    var estado = await _context.EstadoSolicituds.FindAsync(idEstadoSolicitud);
                    if (estado != null)
                    {
                        grupo.EstadoSolicituds.Add(estado);
                    }
                }
            }

            if (model.TransicionesSeleccionadas.Any())
            {
                foreach (var idTransicion in model.TransicionesSeleccionadas.Distinct())
                {
                    var transicion = await _context.CarreraFlujoTransicions.FindAsync(idTransicion);
                    if (transicion != null)
                    {
                        grupo.CarreraFlujoTransicions.Add(transicion);
                    }
                }
            }

            await _context.SaveChangesAsync();
            TempData["Success"] = $"Permisos actualizados para el grupo {grupo.CodigoGrupo}.";
            return RedirectToAction(nameof(Index));
        }

        private async Task<AccesoGrupoAsignacion?> CrearModelo(int idGrupo)
        {
            var grupo = await _context.GruposUsuarios
                .AsNoTracking()
                .Include(g => g.Formas)
                .Include(g => g.EstadoSolicituds)
                .Include(g => g.CarreraFlujoTransicions)
                .FirstOrDefaultAsync(g => g.IdGrupo == idGrupo);

            if (grupo == null)
            {
                return null;
            }

            var seleccionadas = grupo.Formas
                .Select(f => f.IdForma)
                .ToHashSet();

            var estadosSeleccionados = grupo.EstadoSolicituds
                .Select(e => e.IdEstadoSolicitud)
                .ToHashSet();

            var transicionesSeleccionadas = grupo.CarreraFlujoTransicions
                .Select(t => t.IdCarreraFlujoTransicion)
                .ToHashSet();

            var formas = await _context.Formas
                .AsNoTracking()
                .Include(f => f.IdModuloNavigation)
                .OrderBy(f => f.IdModuloNavigation.CodigoModulo)
                .ThenBy(f => f.Descripcion)
                .Select(f => new AccesoGrupoForma
                {
                    IdForma = f.IdForma,
                    CodigoModulo = f.IdModuloNavigation.CodigoModulo,
                    NomForma = f.NomForma,
                    Modulo = f.IdModuloNavigation.Descripcion,
                    Descripcion = f.Descripcion
                })
                .ToListAsync();

            foreach (var forma in formas)
            {
                forma.Seleccionada = seleccionadas.Contains(forma.IdForma);
            }

            var estados = await _context.EstadoSolicituds
                .AsNoTracking()
                .Where(e => e.Activo == null || e.Activo == "S")
                .OrderBy(e => e.Nombre)
                .Select(e => new AccesoGrupoEstadoSolicitud
                {
                    IdEstadoSolicitud = e.IdEstadoSolicitud,
                    Nombre = e.Nombre,
                    Descripcion = e.Descripcion
                })
                .ToListAsync();

            foreach (var estado in estados)
            {
                estado.Seleccionado = estadosSeleccionados.Contains(estado.IdEstadoSolicitud);
            }

            var transiciones = await _context.CarreraFlujoTransicions
                .AsNoTracking()
                .Include(t => t.IdCarreraNavigation)
                .Include(t => t.IdEstadoOrigenNavigation)
                .Include(t => t.IdEstadoDestinoNavigation)
                .Where(t => t.Activo == null || t.Activo == "S")
                .OrderBy(t => t.IdCarreraNavigation.Descripcion)
                .ThenBy(t => t.IdEstadoOrigenNavigation.Nombre)
                .ThenBy(t => t.Accion)
                .Select(t => new AccesoGrupoTransicion
                {
                    IdCarreraFlujoTransicion = t.IdCarreraFlujoTransicion,
                    Carrera = t.IdCarreraNavigation.Descripcion,
                    EstadoOrigen = t.IdEstadoOrigenNavigation.Nombre,
                    Accion = t.Accion,
                    EstadoDestino = t.IdEstadoDestinoNavigation.Nombre
                })
                .ToListAsync();

            foreach (var transicion in transiciones)
            {
                transicion.Seleccionada = transicionesSeleccionadas.Contains(transicion.IdCarreraFlujoTransicion);
            }

            return new AccesoGrupoAsignacion
            {
                IdGrupo = grupo.IdGrupo,
                CodigoGrupo = grupo.CodigoGrupo,
                DescripcionGrupo = grupo.Descripcion,
                Formas = formas,
                EstadosSolicitud = estados,
                Transiciones = transiciones,
                FormasSeleccionadas = seleccionadas.ToList(),
                EstadosSolicitudSeleccionados = estadosSeleccionados.ToList(),
                TransicionesSeleccionadas = transicionesSeleccionadas.ToList()
            };
        }
    }
}
