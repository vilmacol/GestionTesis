using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;
using SistemaBase.Filters;
using SistemaBase.Models;

namespace SistemaBase.Controllers
{
    [Authorize]
    [AccesoPantalla("FORMA")]
    public class FormaController : Controller
    {
        private readonly UAADbContext _context;

        public FormaController(UAADbContext context)
        {
            _context = context;
        }

        public async Task<IActionResult> Index()
        {
            var formas = _context.Formas.AsNoTracking().Include(f => f.IdModuloNavigation).OrderBy(f => f.IdModuloNavigation.CodigoModulo).ThenBy(f => f.NomForma);
            return View(await formas.ToListAsync());
        }

        public async Task<IActionResult> Create()
        {
            await CargarCombos();
            return View();
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Create(Forma forma)
        {
            LimpiarValidaciones();
            if (!ModelState.IsValid)
            {
                await CargarCombos(forma.IdModulo);
                return View(forma);
            }

            _context.Formas.Add(forma);
            await _context.SaveChangesAsync();
            return RedirectToAction(nameof(Index));
        }

        public async Task<IActionResult> Edit(int id)
        {
            var forma = await _context.Formas.FindAsync(id);
            if (forma == null) return NotFound();
            await CargarCombos(forma.IdModulo);
            return View(forma);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> Edit(int id, Forma forma)
        {
            LimpiarValidaciones();
            if (id != forma.IdForma) return NotFound();
            if (!ModelState.IsValid)
            {
                await CargarCombos(forma.IdModulo);
                return View(forma);
            }

            _context.Update(forma);
            try
            {
                await _context.SaveChangesAsync();
            }
            catch (DbUpdateException)
            {
                ModelState.AddModelError(string.Empty, "No se pudo guardar el formulario. Verifique que no exista otro formulario con el mismo modulo y nombre.");
                await CargarCombos(forma.IdModulo);
                return View(forma);
            }

            return RedirectToAction(nameof(Index));
        }

        public async Task<IActionResult> Delete(int id)
        {
            var forma = await _context.Formas.AsNoTracking().FirstOrDefaultAsync(f => f.IdForma == id);
            return forma == null ? NotFound() : View(forma);
        }

        [HttpPost, ActionName("Delete")]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> DeleteConfirmed(int id)
        {
            var forma = await _context.Formas
                .Include(f => f.GruposUsuarios)
                .FirstOrDefaultAsync(f => f.IdForma == id);

            if (forma != null)
            {
                try
                {
                    forma.GruposUsuarios.Clear();
                    _context.Formas.Remove(forma);
                    await _context.SaveChangesAsync();
                }
                catch (DbUpdateException)
                {
                    TempData["Error"] = "No se pudo eliminar el formulario porque tiene otros registros relacionados.";
                }
            }

            return RedirectToAction(nameof(Index));
        }

        private async Task CargarCombos(int? idModulo = null)
        {
            ViewData["IdModulo"] = new SelectList(await _context.Modulos.AsNoTracking().OrderBy(m => m.CodigoModulo).ToListAsync(), "IdModulo", "CodigoModulo", idModulo);
        }

        private void LimpiarValidaciones()
        {
            ModelState.Remove(nameof(Forma.IdModuloNavigation));
            ModelState.Remove(nameof(Forma.GruposUsuarios));
        }
    }
}
