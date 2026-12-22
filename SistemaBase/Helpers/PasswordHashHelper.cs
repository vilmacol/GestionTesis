using System.Security.Cryptography;
using System.Text;

namespace SistemaBase.Helpers
{
    public static class PasswordHashHelper
    {
        // Mantiene el formato SHA-256 en Base64 de las cuentas existentes.
        public static string CreateHash(string password)
        {
            return Convert.ToBase64String(SHA256.HashData(Encoding.UTF8.GetBytes(password)));
        }
    }
}
