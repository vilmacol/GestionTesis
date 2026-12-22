using Microsoft.Data.SqlClient;
using Microsoft.EntityFrameworkCore;
using Npgsql;

namespace SistemaBase.Helpers
{
    /// <summary>
    /// Traduce los errores de la base de datos (PostgreSQL o SQL Server) a mensajes comprensibles para el usuario.
    /// </summary>
    public static class DbErrorHelper
    {
        private static readonly Dictionary<string, string> MensajesUnicidad = new(StringComparer.OrdinalIgnoreCase)
        {
            ["UQ_FACULTAD_CODIGO"] = "Ya existe una facultad con el código ingresado.",
            ["UQ_ESTADO_SOLICITUD_NOMBRE"] = "Ya existe un estado de solicitud con el nombre ingresado.",
            ["IX_ALUMNO_NRODOCUMENTO"] = "Ya existe un alumno con el número de documento ingresado.",
            ["IX_ALUMNO_REGISTRO"] = "Ya existe un alumno con el registro académico ingresado.",
            ["UQ_TIPO_EXTENSION_EXTENSION"] = "Ya existe la extensión ingresada.",
            ["IX_CDR"] = "Ya existe este tipo de documento para la carrera seleccionada.",
            ["UQ_MODULOS_CODIGO"] = "Ya existe un módulo con el código ingresado.",
            ["UQ_FORMAS_MODULO_NOMBRE"] = "Ya existe un formulario con el mismo módulo y nombre.",
            ["UQ_PERSONAS_DOCUMENTO"] = "Ya existe una persona con el documento ingresado.",
            ["UQ_GRUPOS_USUARIOS_CODIGO"] = "Ya existe un grupo con el código ingresado.",
            ["UQ_USUARIOS_CODIGO"] = "Ya existe un usuario con el código ingresado.",
        };

        public static string MensajeAmigable(DbUpdateException ex)
        {
            switch (ex.InnerException)
            {
                case PostgresException pg:
                    return pg.SqlState switch
                    {
                        PostgresErrorCodes.UniqueViolation => MensajeUnicidad(pg.ConstraintName ?? pg.MessageText),
                        PostgresErrorCodes.StringDataRightTruncation => MensajeLongitud,
                        PostgresErrorCodes.ForeignKeyViolation => MensajeRelacion,
                        PostgresErrorCodes.NotNullViolation => MensajeObligatorio,
                        _ => MensajeGeneral
                    };
                case SqlException sql:
                    return sql.Number switch
                    {
                        2627 or 2601 => MensajeUnicidad(sql.Message),
                        8152 or 2628 => MensajeLongitud,
                        547 => MensajeRelacion,
                        515 => MensajeObligatorio,
                        _ => MensajeGeneral
                    };
                default:
                    return MensajeGeneral;
            }
        }

        private static string MensajeUnicidad(string textoError)
        {
            foreach (var par in MensajesUnicidad)
            {
                if (textoError.Contains(par.Key, StringComparison.OrdinalIgnoreCase))
                {
                    return par.Value;
                }
            }

            return "Ya existe un registro con los datos ingresados.";
        }

        private const string MensajeLongitud = "Uno de los datos ingresados supera la cantidad máxima de caracteres permitida. Verifique los campos e intente nuevamente.";
        private const string MensajeRelacion = "No se puede completar la operación porque el registro está relacionado con otros datos.";
        private const string MensajeObligatorio = "Falta completar un dato obligatorio.";
        private const string MensajeGeneral = "No se pudo guardar la información. Verifique los datos e intente nuevamente.";
    }
}
