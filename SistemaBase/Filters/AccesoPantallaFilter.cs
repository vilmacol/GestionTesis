using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;
using Microsoft.EntityFrameworkCore;
using SistemaBase.Models;
using System.Globalization;
using System.Security.Claims;
using System.Text;

namespace SistemaBase.Filters
{
    public class AccesoPantallaFilter : IAsyncAuthorizationFilter
    {
        private readonly UAADbContext _context;
        private readonly string _nomForma;

        public AccesoPantallaFilter(UAADbContext context, string nomForma)
        {
            _context = context;
            _nomForma = nomForma;
        }

        public async Task OnAuthorizationAsync(AuthorizationFilterContext context)
        {
            var user = context.HttpContext.User;
            if (user.Identity?.IsAuthenticated != true)
            {
                context.Result = new RedirectToActionResult("Index", "Login", null);
                return;
            }

            // Una sesión sin usuario válido no puede operar: se vuelve a pedir el inicio de sesión
            // (así ningún movimiento se registra con un usuario por defecto).
            if (!int.TryParse(user.FindFirstValue("IdUsuario"), out var idUsuario) || idUsuario <= 0)
            {
                context.Result = new RedirectToActionResult("LogOut", "Login", null);
                return;
            }

            var idGrupoClaim = user.FindFirstValue("IdGrupo");
            var codigoGrupo = user.FindFirstValue(ClaimTypes.Role);
            if (!int.TryParse(idGrupoClaim, out var idGrupo))
            {
                context.Result = new RedirectToActionResult("ErrorAcceso", "Login", null);
                return;
            }

            if (codigoGrupo != null && codigoGrupo.Equals("ADMIN", StringComparison.OrdinalIgnoreCase))
            {
                return;
            }

            var action = context.RouteData.Values["action"]?.ToString();
            if (_nomForma.Equals("ENTDOC", StringComparison.OrdinalIgnoreCase)
                && action != null
                && action.Equals("Edit", StringComparison.OrdinalIgnoreCase)
                && await GrupoEsSecretaria(idGrupo))
            {
                return;
            }

            var tieneAcceso = await _context.GruposUsuarios
                .AsNoTracking()
                .Where(g => g.IdGrupo == idGrupo)
                .SelectMany(g => g.Formas)
                .AnyAsync(f => f.NomForma == _nomForma);

            if (!tieneAcceso)
            {
                context.Result = new RedirectToActionResult("ErrorAcceso", "Login", null);
            }
        }

        private async Task<bool> GrupoEsSecretaria(int idGrupo)
        {
            var grupo = await _context.GruposUsuarios
                .AsNoTracking()
                .Where(g => g.IdGrupo == idGrupo)
                .Select(g => new { g.CodigoGrupo, g.Descripcion })
                .FirstOrDefaultAsync();

            if (grupo == null)
            {
                return false;
            }

            return NormalizarTexto(grupo.CodigoGrupo).Contains("SECRETAR")
                || NormalizarTexto(grupo.Descripcion).Contains("SECRETAR");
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
    }
}
