using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;
using SistemaBase.Filters;
using SistemaBase.Models;
using SistemaBase.ModelsCustom;

namespace SistemaBase.Controllers
{
    [Authorize]
    [AccesoPantalla("DOCCARR")]
    public class CarreraDocumentoRequeridoController : Controller
    {
        private readonly UAADbContext _context;

        public CarreraDocumentoRequeridoController(UAADbContext context)
        {
            _context = context;
        }

        public async Task<IActionResult> Index()
        {
            var carreras = await _context.Carreras
                .AsNoTracking()
                .Include(c => c.CarreraDocumentoRequeridos)
                .OrderBy(c => c.Descripcion)
                .ToListAsync();

            return View(carreras);
        }

        public async Task<IActionResult> Asignar(int id)
        {
            var model = await CrearModeloAsignacion(id);
            return model == null ? NotFound() : View(model);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Asignar(CarreraDocumentoAsignacion model)
        {
            var carrera = await _context.Carreras
                .AsNoTracking()
                .FirstOrDefaultAsync(c => c.IdCarrera == model.IdCarrera);

            if (carrera == null)
            {
                return NotFound();
            }

            var relacionesActuales = await _context.CarreraDocumentoRequeridos
                .Where(c => c.IdCarrera == model.IdCarrera)
                .ToListAsync();

            foreach (var relacion in relacionesActuales)
            {
                relacion.Activo = "N";
            }

            foreach (var documento in model.Documentos.Where(d => d.Seleccionado))
            {
                var relacion = relacionesActuales.FirstOrDefault(r => r.IdTipoDocumento == documento.IdTipoDocumento);
                if (relacion == null)
                {
                    relacion = new CarreraDocumentoRequerido
                    {
                        IdCarrera = model.IdCarrera,
                        IdTipoDocumento = documento.IdTipoDocumento
                    };

                    _context.CarreraDocumentoRequeridos.Add(relacion);
                }

                relacion.Obligatorio = documento.Obligatorio;
                relacion.Observacion = documento.Observacion;
                relacion.Activo = "S";
            }

            await _context.SaveChangesAsync();
            TempData["Success"] = $"Documentos requeridos actualizados para {carrera.Descripcion}.";
            return RedirectToAction(nameof(Index));
        }

        public async Task<IActionResult> Create()
        {
            await CargarCombos();
            return View(new CarreraDocumentoRequerido { Activo = "S", Obligatorio = true });
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Create(CarreraDocumentoRequerido carreraDocumentoRequerido)
        {
            LimpiarValidacionesDeNavegacion();

            if (!ModelState.IsValid)
            {
                await CargarCombos(carreraDocumentoRequerido.IdCarrera, carreraDocumentoRequerido.IdTipoDocumento);
                return View(carreraDocumentoRequerido);
            }

            carreraDocumentoRequerido.Activo ??= "S";
            carreraDocumentoRequerido.Obligatorio ??= false;

            try
            {
                _context.CarreraDocumentoRequeridos.Add(carreraDocumentoRequerido);
                await _context.SaveChangesAsync();
            }
            catch (DbUpdateException)
            {
                ModelState.AddModelError(string.Empty, "Ya existe este tipo de documento para la carrera seleccionada.");
                await CargarCombos(carreraDocumentoRequerido.IdCarrera, carreraDocumentoRequerido.IdTipoDocumento);
                return View(carreraDocumentoRequerido);
            }

            return RedirectToAction(nameof(Index));
        }

        public async Task<IActionResult> Edit(int id)
        {
            var item = await _context.CarreraDocumentoRequeridos.FindAsync(id);
            if (item == null)
            {
                return NotFound();
            }

            await CargarCombos(item.IdCarrera, item.IdTipoDocumento);
            return View(item);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Edit(int id, CarreraDocumentoRequerido carreraDocumentoRequerido)
        {
            LimpiarValidacionesDeNavegacion();

            if (id != carreraDocumentoRequerido.IdCarreraDocumentoRequerido)
            {
                return NotFound();
            }

            if (!ModelState.IsValid)
            {
                await CargarCombos(carreraDocumentoRequerido.IdCarrera, carreraDocumentoRequerido.IdTipoDocumento);
                return View(carreraDocumentoRequerido);
            }

            carreraDocumentoRequerido.Obligatorio ??= false;
            _context.Update(carreraDocumentoRequerido);
            await _context.SaveChangesAsync();
            return RedirectToAction(nameof(Index));
        }

        public async Task<IActionResult> Delete(int id)
        {
            var item = await _context.CarreraDocumentoRequeridos
                .AsNoTracking()
                .Include(c => c.IdCarreraNavigation)
                .Include(c => c.IdTipoDocumentoNavigation)
                .FirstOrDefaultAsync(c => c.IdCarreraDocumentoRequerido == id);

            return item == null ? NotFound() : View(item);
        }

        [HttpPost, ActionName("Delete")]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> DeleteConfirmed(int id)
        {
            var item = await _context.CarreraDocumentoRequeridos.FindAsync(id);
            if (item != null)
            {
                item.Activo = "N";
                await _context.SaveChangesAsync();
            }

            return RedirectToAction(nameof(Index));
        }

        private async Task CargarCombos(int? idCarrera = null, int? idTipoDocumento = null)
        {
            ViewData["IdCarrera"] = new SelectList(await _context.Carreras.AsNoTracking().OrderBy(c => c.Descripcion).ToListAsync(), "IdCarrera", "Descripcion", idCarrera);
            ViewData["IdTipoDocumento"] = new SelectList(await _context.TipoDocumentos.AsNoTracking().Where(t => t.Activo == null || t.Activo == "S").OrderBy(t => t.Nombre).ToListAsync(), "IdTipoDocumento", "Nombre", idTipoDocumento);
        }

        private void LimpiarValidacionesDeNavegacion()
        {
            ModelState.Remove(nameof(CarreraDocumentoRequerido.IdCarreraNavigation));
            ModelState.Remove(nameof(CarreraDocumentoRequerido.IdTipoDocumentoNavigation));
        }

        private async Task<CarreraDocumentoAsignacion?> CrearModeloAsignacion(int idCarrera)
        {
            var carrera = await _context.Carreras
                .AsNoTracking()
                .FirstOrDefaultAsync(c => c.IdCarrera == idCarrera);

            if (carrera == null)
            {
                return null;
            }

            var documentosActuales = await _context.CarreraDocumentoRequeridos
                .AsNoTracking()
                .Where(c => c.IdCarrera == idCarrera && (c.Activo == null || c.Activo == "S"))
                .ToDictionaryAsync(c => c.IdTipoDocumento);

            var documentos = await _context.TipoDocumentos
                .AsNoTracking()
                .Where(t => t.Activo == null || t.Activo == "S")
                .OrderBy(t => t.Nombre)
                .Select(t => new CarreraDocumentoAsignacionItem
                {
                    IdTipoDocumento = t.IdTipoDocumento,
                    Nombre = t.Nombre,
                    Descripcion = t.Descripcion
                })
                .ToListAsync();

            foreach (var documento in documentos)
            {
                if (documentosActuales.TryGetValue(documento.IdTipoDocumento, out var relacion))
                {
                    documento.Seleccionado = true;
                    documento.Obligatorio = relacion.Obligatorio ?? true;
                    documento.Observacion = relacion.Observacion;
                }
                else
                {
                    documento.Obligatorio = true;
                }
            }

            return new CarreraDocumentoAsignacion
            {
                IdCarrera = carrera.IdCarrera,
                Carrera = carrera.Descripcion,
                Documentos = documentos
            };
        }
    }
}
