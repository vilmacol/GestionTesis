using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Newtonsoft.Json;
using SistemaBase.Models;
using SistemaBase.Helpers;
using Microsoft.AspNetCore.Authorization;
using System.Security.Claims;
//using PJAuthenticationService;
///using SistemaBase.ModelsCustom;
using System.Text.RegularExpressions;

namespace SistemaBase.Controllers
{
    public class LoginController : Controller
    {
        private readonly Models.UAADbContext _context;
        private readonly IHttpContextAccessor _httpContextAccessor;
        public LoginController(Models.UAADbContext context, IHttpContextAccessor httpContextAccessor)
        {
            _context = context;
            _httpContextAccessor = httpContextAccessor;
        }
        public IActionResult Index()
        {
            return View();
        }

        [HttpPost]
        public Task<JsonResult> PrimerLogin(string usuario, string pass)
        {
            // Compatibilidad con páginas anteriores, sin cambio obligatorio de clave.
            return Login(usuario, pass);
        }


        [Authorize]
        public IActionResult ActualizarPass(string user)
        {
            // Obtener el usuario autenticado
            if (User.Identity.Name != null)
            {
                user = User.Identity.Name;
            }
            var usuario = user;
            if (string.IsNullOrEmpty(usuario))
            {
                return RedirectToAction(nameof(Index)); // Si no está autenticado, volver al inicio de sesión
            }

            // Pasar el usuario a la vista
            ViewBag.Usuario = usuario;
            return View();
        }


        [HttpPost]
        public async Task<JsonResult> Login(string usuario, string pass)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(usuario) || string.IsNullOrEmpty(pass))
                {
                    return Json(new { success = false, message = "No tienes credenciales correctas" });
                }

                string hashedPassword = PasswordHashHelper.CreateHash(pass);

                var login = await _context.Usuarios
                    .Include(x => x.IdGrupoNavigation)
                    .Include(x => x.IdPersonaNavigation)
                    .FirstOrDefaultAsync(x => x.CodigoUsuario == usuario);
                if (login == null || login.Activo == "N")
                {
                    return Json(new { success = false, message = "No tienes credenciales correctas" });
                }

                if (login.PasswordHash != hashedPassword)
                {
                    // Convertir únicamente las claves iniciales antiguas iguales al usuario.
                    if (login.PasswordHash != login.CodigoUsuario || pass != login.CodigoUsuario)
                    {
                        return Json(new { success = false, message = "No tienes credenciales correctas" });
                    }

                    login.PasswordHash = hashedPassword;
                    await _context.SaveChangesAsync();
                }

                // Buscar imagen del usuario
                string fileName = $"{login.IdPersonaNavigation.Documento}.png";
                string filePath = Path.Combine(Directory.GetCurrentDirectory(), "wwwroot", "assets", "img", fileName);

                string fotoPerfil;
                if (System.IO.File.Exists(filePath))
                {
                    // Si existe la imagen, usarla
                    fotoPerfil = $"~/assets/img/{fileName}";
                }
                else
                {
                    // Si no existe, usar una imagen vacía o por defecto
                    fotoPerfil = "~/assets/img/user.png";
                }

                var persona = login.IdPersonaNavigation;

                // Crear identidad y autenticación
                ClaimsIdentity identity = new ClaimsIdentity(CookieAuthenticationDefaults.AuthenticationScheme, ClaimTypes.Name, ClaimTypes.Role);
                identity.AddClaims(new List<Claim>
                {
                    new Claim(ClaimTypes.Name, login.CodigoUsuario),
                    new Claim(ClaimTypes.Role, login.IdGrupoNavigation.CodigoGrupo),
                    new Claim("IdUsuario", login.IdUsuario.ToString()),
                    new Claim("IdPersona", login.IdPersona.ToString()),
                    new Claim("IdGrupo", login.IdGrupo.ToString()),
                    new Claim("NombreUsuario", persona?.Nombre ?? ""),
                    new Claim("FotoPerfil", fotoPerfil)
                });

                ClaimsPrincipal userPrincipal = new ClaimsPrincipal(identity);
                await HttpContext.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme, userPrincipal, new AuthenticationProperties
                {
                    ExpiresUtc = DateTime.Now.AddMinutes(45)
                });

                return Json(new { success = true, redirect = "/Bienvenido" });
            }
            catch
            {
                return Json(new { success = false, message = "Error en el servidor" });
            }
        }



        [Authorize]
        [HttpPost]
        [ValidateAntiForgeryToken]
        public async Task<IActionResult> ActualizarPassword(string usuario, string passActual, string pass, string confirmarPass)
        {
            if (User.Identity?.IsAuthenticated != true || usuario != User.Identity.Name)
            {
                return Forbid();
            }

            if (string.IsNullOrEmpty(passActual))
            {
                return Json(new { success = false, message = "Ingrese su contraseña actual." });
            }

            if (pass == passActual)
            {
                return Json(new { success = false, message = "La nueva contraseña no debe ser igual a la actual." });
            }

            if (string.IsNullOrEmpty(pass) || pass != confirmarPass)
            {
                return Json(new { success = false, message = "Las contraseñas no coinciden." });
            }

            if (!EsPasswordValido(pass))
            {
                return Json(new { success = false, message = "La contraseña debe tener al menos 8 caracteres, una mayúscula y un carácter especial." });
            }

            try
            {
                var cuenta = await _context.Usuarios
                    .FirstOrDefaultAsync(u => u.CodigoUsuario == User.Identity.Name);
                if (cuenta == null)
                {
                    return Json(new { success = false, message = "No se encontró la cuenta del usuario." });
                }

                if (cuenta.PasswordHash != PasswordHashHelper.CreateHash(passActual))
                {
                    return Json(new { success = false, message = "La contraseña actual es incorrecta." });
                }

                cuenta.PasswordHash = PasswordHashHelper.CreateHash(pass);
                await _context.SaveChangesAsync();
                return Json(new { success = true, redirect = "/Bienvenido" });
            }
            catch
            {
                return Json(new { success = false, message = "No se pudo actualizar la contraseña. Intente nuevamente." });
            }
        }

        // Método para validar la contraseña
        private bool EsPasswordValido(string password)
        {
            // Expresión regular para validar:
            // - Mínimo 8 caracteres
            // - Al menos una letra mayúscula
            // - Al menos un carácter especial
            string pattern = @"^(?=.*[A-Z])(?=.*[\W_]).{8,}$";
            return Regex.IsMatch(password, pattern);
        }


        private string HashPassword(string password)
        {
            return PasswordHashHelper.CreateHash(password);
        }

        private async Task<int> ObtenerIdGrupoPorCodigo(string codigoGrupo)
        {
            var grupo = await _context.GruposUsuarios.FirstOrDefaultAsync(g => g.CodigoGrupo == codigoGrupo);
            if (grupo == null)
            {
                grupo = new GruposUsuario
                {
                    CodigoGrupo = codigoGrupo,
                    Descripcion = codigoGrupo
                };
                _context.GruposUsuarios.Add(grupo);
                await _context.SaveChangesAsync();
            }

            return grupo.IdGrupo;
        }



        [HttpPost]
        public async Task<bool> loginsinws(string usuario, string pass)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(usuario) || string.IsNullOrEmpty(pass))
                {
                    return false;
                }

                var hashedPassword = PasswordHashHelper.CreateHash(pass);
                var login = _context.Usuarios
                    .Include(x => x.IdGrupoNavigation)
                    .Include(x => x.IdPersonaNavigation)
                    .FirstOrDefault(x => x.CodigoUsuario == usuario && x.PasswordHash == hashedPassword);
                if (login == null || login.Activo == "N")
                {
                    ViewData["MENSAJE"] = "No tienes credenciales correctas";
                    return false;
                }
                else
                {
                    var persona = login.IdPersonaNavigation;
                    //DEBEMOS CREAR UNA IDENTIDAD (name y role)
                    //Y UN PRINCIPAL
                    //DICHA IDENTIDAD DEBEMOS COMBINARLA CON LA COOKIE DE 
                    //AUTENTIFICACION
                    ClaimsIdentity identity = new ClaimsIdentity(CookieAuthenticationDefaults.AuthenticationScheme, ClaimTypes.Name, ClaimTypes.Role);
                    //TODO USUARIO PUEDE CONTENER UNA SERIE DE CARACTERISTICAS
                    //LLAMADA CLAIMS.  DICHAS CARACTERISTICAS PODEMOS ALMACENARLAS
                    //DENTRO DE USER PARA UTILIZARLAS A LO LARGO DE LA APP
                    Claim claimUserName = new Claim(ClaimTypes.Name, login.CodigoUsuario);
                    Claim claimRole = new Claim(ClaimTypes.Role, login.IdGrupoNavigation.CodigoGrupo);
                    Claim claimIdUsuario = new Claim("IdUsuario", login.IdUsuario.ToString());
                    Claim claimIdPersona = new Claim("IdPersona", login.IdPersona.ToString());
                    Claim claimIdGrupo = new Claim("IdGrupo", login.IdGrupo.ToString());
                    Claim claimNombreUser = new Claim("NombreUsuario", persona.Nombre);

                    //Claim claimUserName = new Claim(ClaimTypes.Name, login.CodUsuario);

                    identity.AddClaim(claimUserName);
                    identity.AddClaim(claimRole);
                    identity.AddClaim(claimIdUsuario);
                    identity.AddClaim(claimIdPersona);
                    identity.AddClaim(claimIdGrupo);
                    identity.AddClaim(claimNombreUser);

                    ClaimsPrincipal userPrincipal = new ClaimsPrincipal(identity);
                    await HttpContext.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme, userPrincipal, new AuthenticationProperties
                    {
                        ExpiresUtc = DateTime.Now.AddMinutes(45)
                    });

                    //var persona = _context.Personas.FirstOrDefault(p=>p.CodPersona == login.CodPersona);
                    //var nombrePersona = persona?.Nombre??"";
                    return login != null;
                }


            }
            catch
            {
                return false;
            }
        }


        public IActionResult ErrorAcceso()
        {
            ViewData["MENSAJE"] = "Error de acceso";
            return View();
        }

        public async Task<IActionResult> LogOut()
        {
            await HttpContext.SignOutAsync(CookieAuthenticationDefaults.AuthenticationScheme);
            return RedirectToAction("Index", "Login");
        }
    }
}
