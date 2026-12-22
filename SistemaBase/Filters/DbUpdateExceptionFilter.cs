using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;
using Microsoft.EntityFrameworkCore;
using SistemaBase.Helpers;

namespace SistemaBase.Filters
{
    /// <summary>
    /// Evita el error 500 cuando la base de datos rechaza un guardado (dato duplicado, demasiado largo, etc.)
    /// y muestra al usuario un mensaje claro sin perder los datos cargados en el formulario.
    /// </summary>
    public class DbUpdateExceptionFilter : IExceptionFilter
    {
        private readonly ILogger<DbUpdateExceptionFilter> _logger;

        public DbUpdateExceptionFilter(ILogger<DbUpdateExceptionFilter> logger)
        {
            _logger = logger;
        }

        public void OnException(ExceptionContext context)
        {
            if (context.Exception is not DbUpdateException ex)
            {
                return;
            }

            _logger.LogWarning(ex, "Error al guardar en la base de datos.");
            var mensaje = HtmlEncoder.Default.Encode(DbErrorHelper.MensajeAmigable(ex));
            var resumen = $"<div class=\"validation-summary-errors\"><ul><li>{mensaje}</li></ul></div>";
            var esAjax = context.HttpContext.Request.Headers["X-Requested-With"] == "XMLHttpRequest";

            // Las ventanas de ABM (site.js) envían por AJAX: muestran el mensaje en la ventana de errores
            // y conservan el formulario abierto. Sin AJAX se devuelve una página simple con el mensaje.
            // No se usa TempData porque el resultado de un filtro de excepción no pasa por SaveTempDataFilter.
            context.Result = new ContentResult
            {
                StatusCode = StatusCodes.Status400BadRequest,
                ContentType = "text/html; charset=utf-8",
                Content = esAjax
                    ? resumen
                    : $"<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\"><title>No se pudo guardar</title></head><body style=\"font-family:sans-serif;padding:2rem\">{resumen}<p><a href=\"javascript:history.back()\">Volver</a></p></body></html>"
            };
            context.ExceptionHandled = true;
        }
    }
}
