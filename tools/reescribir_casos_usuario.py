"""Actualiza las 53 fichas conservando la estructura y el formato del capítulo."""
from pathlib import Path
from copy import deepcopy
import re, json
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'documentacion/Capitulo_6_Gestion_Tesis'
SOURCE = FOLDER / 'Capitulo_6_Gestion_Tesis_SGT002_Actualizado.docx'
OUTPUT = FOLDER / 'Capitulo_6_Gestion_Tesis_Enfoque_Usuario.docx'
CASES = {}

def case(n, brief, pre, post, inputs, steps, rule, effects, consideration, related, actor=None):
    CASES[n] = dict(brief=brief, pre=pre, post=post, inputs=inputs,
                    steps=steps, rule=rule, effects=effects,
                    consideration=consideration, related=related, actor=actor)

def crud(n, entity, screen, fields, rule, related, edit=False, effects=None):
    verb = 'modificar' if edit else 'registrar'
    pre = f'El usuario ha iniciado sesión y tiene acceso a {screen}.'
    if edit:
        pre += f' El registro de {entity} debe existir.'
    steps = [
        (f'El usuario ingresa a {screen}.', 'Si no tiene acceso, solicita la habilitación al responsable.'),
        (f'Selecciona el registro de {entity} y la opción de edición.' if edit else 'Selecciona la opción para crear un registro.',
         'Si no encuentra el registro, revisa el listado.' if edit else 'Si abandona la operación, no se crea el registro.'),
        (f'El sistema muestra los datos actuales de {entity}.' if edit else 'El sistema muestra los campos que debe completar.',
         'Si no puede abrir la pantalla, el usuario vuelve al listado.'),
        (f'El usuario modifica {fields}.' if edit else f'El usuario completa {fields}.',
         'Si falta un dato obligatorio, lo completa antes de guardar.'),
        ('El usuario revisa los datos y selecciona Guardar.',
         'Si un dato no es válido, el sistema solicita corregirlo.'),
        (f'El sistema guarda los cambios de {entity}.' if edit else f'El sistema incorpora el registro de {entity} al listado.',
         'Si no se puede guardar, el usuario revisa los datos y vuelve a intentarlo.')
    ]
    case(n, f'El usuario desea {verb} los datos de {entity} para mantener disponible información actualizada en el sistema.',
         pre, f'Los datos de {entity} quedan actualizados.' if edit else f'El registro de {entity} queda disponible para su consulta y uso.',
         fields[0].upper()+fields[1:]+'.', steps, rule,
         effects or f'El usuario puede consultar el resultado en el listado de {screen}.',
         'Si sale sin guardar, se conservan los datos anteriores.' if edit else 'El registro se incorpora cuando el usuario guarda correctamente los datos.', related)

case(1, 'El usuario ingresa al sistema con su cuenta para acceder a las opciones que tiene habilitadas.',
     'El usuario dispone de una cuenta habilitada y conoce su contraseña.',
     'El usuario accede a la pantalla principal y puede utilizar las opciones autorizadas.',
     'Nombre de usuario y contraseña.', [
     ('El usuario abre la pantalla de ingreso.', 'Si ya tiene una sesión abierta, puede continuar con sus tareas.'),
     ('Escribe su usuario y contraseña.', 'Si deja un campo vacío, debe completarlo para ingresar.'),
     ('Selecciona Ingresar.', 'Si los datos son incorrectos o la cuenta está inactiva, el sistema rechaza el ingreso.'),
     ('El sistema muestra la pantalla principal.', 'Ante un problema de acceso, el usuario puede volver a intentarlo.')],
     'El ingreso correcto permite continuar directamente a la pantalla principal, sin exigir un cambio de contraseña.',
     'Las opciones disponibles corresponden al grupo asignado a la cuenta.',
     'El usuario puede cambiar voluntariamente su contraseña desde su perfil.', 'SGT - 002 y SGT - 003.')

case(2, 'El usuario desea cambiar voluntariamente la contraseña que utiliza para ingresar al sistema desde la opción Cambiar Contraseña de su perfil.',
     'El usuario debe estar registrado y haber iniciado sesión en el sistema.',
     'La contraseña del usuario queda actualizada. En sus próximos ingresos deberá utilizar la nueva contraseña.',
     'Usuario identificado, nueva contraseña y confirmación de la nueva contraseña.', [
     ('El usuario selecciona Cambiar Contraseña desde su perfil.', 'Si no ha iniciado sesión, el sistema le solicita ingresar.'),
     ('El sistema muestra el usuario y los campos de contraseña.', 'Si abandona la pantalla sin guardar, conserva su contraseña actual.'),
     ('El usuario escribe la nueva contraseña y la repite.', 'Si están incompletas o no coinciden, corrige los datos.'),
     ('El usuario selecciona Guardar.', 'Si no cumple los requisitos, el sistema informa el motivo e impide el cambio.'),
     ('El sistema actualiza la contraseña y muestra la pantalla principal.', 'Si no puede guardar, informa el problema y permite volver a intentarlo.')],
     'La nueva contraseña debe tener al menos ocho caracteres, una letra mayúscula y un carácter especial. Una vez guardada, la contraseña anterior deja de permitir el ingreso.',
     'El cambio corresponde a la cuenta del usuario que inició sesión.',
     'El cambio se realiza cuando el usuario lo solicita desde su perfil.', 'SGT - 001 Iniciar sesión.')

case(3, 'El usuario finaliza su sesión al terminar de utilizar el sistema.',
     'El usuario ha iniciado sesión.', 'La sesión queda cerrada y se muestra la pantalla de ingreso.',
     'Opción de cierre de sesión.', [
     ('El usuario abre las opciones de su cuenta.', 'Si la sesión ya terminó, debe ingresar nuevamente para continuar.'),
     ('Selecciona Cerrar sesión.', 'Si no selecciona la opción, puede continuar con sus tareas.'),
     ('El sistema finaliza la sesión.', 'Si vuelve a una opción protegida, se solicita un nuevo ingreso.'),
     ('El sistema muestra la pantalla de ingreso.', 'Para retomar sus tareas, el usuario ingresa sus credenciales.')],
     'Después del cierre, el usuario debe volver a identificarse para acceder a las funciones del sistema.',
     'La información guardada permanece disponible para una próxima sesión.',
     'El cierre de sesión se realiza desde las opciones de la cuenta.', 'SGT - 001 Iniciar sesión.')

crud(4, 'la cuenta de usuario', 'Usuarios', 'el código de usuario, la persona, el grupo, la contraseña y la condición de activo',
     'Para crear la cuenta se requiere un código de usuario y una contraseña. La persona y el grupo se eligen entre los disponibles.', 'SGT - 006 y SGT - 007.')
crud(5, 'la cuenta de usuario', 'Usuarios', 'la persona, el grupo, los datos de la cuenta y su condición de activo',
     'Si deja vacía la contraseña, se conserva la actual. Si escribe una nueva, esta reemplaza la anterior.', 'SGT - 006 y SGT - 008.', True)
case(6, 'El usuario responsable asigna un grupo a una cuenta para definir las funciones que podrá utilizar.',
     'El usuario tiene acceso a Usuarios y existe un grupo disponible.',
     'La cuenta queda vinculada con el grupo elegido.', 'Cuenta de usuario y grupo seleccionado.', [
     ('El usuario abre la creación o edición de una cuenta.', 'Si la cuenta no existe, debe crearla primero.'),
     ('Selecciona el grupo que corresponde a la cuenta.', 'Si el grupo no está disponible, debe registrarlo previamente.'),
     ('Guarda los datos de la cuenta.', 'Si los datos están incompletos, los corrige antes de guardar.'),
     ('El sistema conserva el grupo asignado.', 'Si no guarda los cambios, mantiene la asignación anterior.')],
     'Cada cuenta tiene un grupo. El usuario debe iniciar una nueva sesión para utilizar una asignación de grupo modificada.',
     'El grupo reúne permisos de pantallas, consulta de solicitudes y movimientos autorizados.',
     'La asignación se realiza dentro del registro o la modificación de una cuenta.', 'SGT - 004, SGT - 005 y SGT - 009.')
crud(7, 'la persona', 'Personas', 'el documento, nombre y los datos personales y de contacto',
     'El documento identifica a la persona y no debe repetirse. Registrar una persona permite vincularla posteriormente con una cuenta.', 'SGT - 004 y SGT - 008.')
crud(8, 'la persona', 'Personas', 'los datos personales y de contacto',
     'La persona mantiene su vínculo con las cuentas asociadas. Sus datos se administran desde Personas.', 'SGT - 005 y SGT - 007.', True)
crud(9, 'el grupo de usuarios', 'Grupos de usuarios', 'el código, la descripción y, si corresponde, la facultad',
     'La facultad es opcional. Después de crear el grupo, el responsable debe asignar las pantallas, los estados visibles y los movimientos permitidos.', 'SGT - 011, SGT - 012, SGT - 013 y SGT - 014.')
crud(10, 'el grupo de usuarios', 'Grupos de usuarios', 'el código, la descripción y la facultad asignada',
     'Los permisos del grupo se revisan en Accesos por grupo. La facultad elegida delimita las solicitudes que sus usuarios pueden consultar.', 'SGT - 011, SGT - 012, SGT - 013 y SGT - 014.', True)
case(11, 'El usuario responsable vincula un grupo con una facultad para delimitar las solicitudes que pueden consultar sus integrantes.',
     'El usuario tiene acceso a Grupos de usuarios y la facultad está registrada.',
     'El grupo queda asociado con la facultad seleccionada.', 'Grupo y facultad.', [
     ('El usuario abre la creación o edición del grupo.', 'Si no encuentra el grupo, revisa el listado.'),
     ('Selecciona la facultad correspondiente.', 'Puede dejar la facultad sin asignar si requiere un alcance general.'),
     ('Guarda los datos del grupo.', 'Si no puede guardar, revisa los datos e intenta nuevamente.'),
     ('El sistema aplica el alcance del grupo al consultar solicitudes.', 'Las solicitudes de otras facultades quedan fuera de ese alcance.')],
     'Un grupo sin facultad asignada puede consultar solicitudes de todas las facultades, según sus demás permisos.',
     'La facultad de cada solicitud se reconoce por la carrera del alumno.',
     'La vinculación se realiza al registrar o modificar el grupo.', 'SGT - 009, SGT - 010 y SGT - 042.')

def permission(n, what, brief, rule, related):
    case(n, brief, 'El usuario tiene acceso a Accesos por grupo y el grupo está registrado.',
         f'El grupo conserva la selección de {what}.', f'Grupo y {what}.', [
         ('El usuario ingresa a Accesos por grupo.', 'Si no tiene acceso, solicita la habilitación al responsable.'),
         ('Selecciona el grupo que desea configurar.', 'Si no encuentra el grupo, debe registrarlo previamente.'),
         (f'El sistema muestra los {what} disponibles.', 'Si no aparece una opción, revisa su configuración previa.'),
         ('El usuario marca las opciones que desea habilitar.', 'Puede desmarcar las opciones que desea retirar.'),
         ('Guarda la selección realizada.', 'Si no guarda, se conserva la selección anterior.'),
         ('El sistema conserva los permisos del grupo.', 'Si no puede guardar, el usuario vuelve a intentarlo.')],
         rule, 'La selección guardada reemplaza las opciones asignadas anteriormente al grupo.',
         'El responsable debe revisar la selección completa antes de guardar.', related)
permission(12, 'accesos a pantallas', 'El usuario responsable habilita las pantallas que podrán utilizar los integrantes de un grupo.',
           'El acceso a una pantalla depende del grupo de la cuenta. Los permisos de movimientos de solicitudes se asignan por separado.', 'SGT - 006, SGT - 013 y SGT - 014.')
permission(13, 'estados visibles', 'El usuario responsable elige los estados en los que un grupo puede consultar solicitudes.',
           'Si se seleccionan estados, el grupo consulta solicitudes que se encuentran en ellos. Si no se selecciona ninguno, la consulta no se limita por estado.', 'SGT - 014 y SGT - 041.')
permission(14, 'movimientos de solicitudes', 'El usuario responsable selecciona los movimientos que pueden ejecutar los integrantes de un grupo.',
           'Un grupo sin movimientos asignados no puede cambiar el estado de las solicitudes. Cada movimiento debe corresponder a la carrera y al estado actual.', 'SGT - 035 y SGT - 049.')

def catalog(n, entity, screen, fields, rule, related):
    crud(n, entity, screen, fields, rule, related)
    c=CASES[n]
    c['brief']=f'El usuario responsable mantiene los datos de {entity} para organizar las opciones disponibles en el sistema.'
    c['post']=f'El listado de {screen} refleja la operación realizada.'
    c['steps'][1]=('Selecciona crear, editar o eliminar un registro.', 'Si elige editar o eliminar, primero identifica el registro correspondiente.')
    c['steps'][3]=(f'Completa o modifica {fields}.', 'Si elige eliminar, revisa el registro antes de confirmar la operación.')
    c['steps'][4]=('Guarda los datos o confirma la eliminación.', 'Si falta un dato o existe un impedimento, revisa la información.')
    c['steps'][5]=('El sistema actualiza el listado.', 'Si la operación no se completa, el usuario puede volver a intentarlo.')
catalog(15, 'los módulos', 'Módulos', 'el código y la descripción',
        'Un módulo agrupa pantallas. Para eliminarlo, primero se deben retirar las pantallas vinculadas.', 'SGT - 016 y SGT - 051.')
catalog(16, 'las pantallas', 'Formularios', 'el módulo, el nombre y la descripción de la pantalla',
        'Las pantallas se vinculan con un módulo. Al eliminar una pantalla, también se retira de los accesos de los grupos.', 'SGT - 012, SGT - 015 y SGT - 051.')
crud(17, 'la facultad', 'Facultades', 'el código, el nombre y la condición de activo',
     'El código de facultad no debe repetirse. La facultad permite agrupar carreras y delimitar el alcance de los grupos.', 'SGT - 011 y SGT - 019.')
crud(18, 'la facultad', 'Facultades', 'el código, el nombre y la condición de activo',
     'La modificación actualiza los datos de la facultad utilizada por las carreras y los grupos vinculados.', 'SGT - 011 y SGT - 020.', True)
crud(19, 'la carrera', 'Carreras', 'la descripción, la facultad y el estado inicial de las solicitudes',
     'La facultad y el estado inicial pueden seleccionarse al registrar la carrera. Los documentos exigidos y los movimientos se configuran por separado.', 'SGT - 021, SGT - 031 y SGT - 035.')
crud(20, 'la carrera', 'Carreras', 'la descripción, la facultad y el estado inicial de las solicitudes',
     'El cambio del estado inicial se aplica a las nuevas solicitudes. Las solicitudes existentes conservan su estado.', 'SGT - 021, SGT - 032 y SGT - 036.', True)
case(21, 'El usuario responsable elige el estado con el que comenzarán las nuevas solicitudes de una carrera.',
     'El usuario tiene acceso a Carreras y el estado que desea utilizar está registrado.',
     'La carrera conserva el estado inicial elegido para sus nuevas solicitudes.', 'Carrera y estado inicial.', [
     ('El usuario abre la creación o edición de la carrera.', 'Si no encuentra la carrera, revisa el listado.'),
     ('Selecciona el estado inicial de las solicitudes.', 'Si el estado no existe, debe registrarlo previamente.'),
     ('Guarda los datos de la carrera.', 'Si sale sin guardar, conserva la configuración anterior.'),
     ('El sistema utiliza ese estado al recibir nuevas solicitudes.', 'Si no se configuró uno, utiliza un estado activo disponible.')],
     'Las solicitudes ya registradas conservan su estado. Para recibir nuevas solicitudes debe existir un estado utilizable.',
     'La elección determina cómo comienza el seguimiento de cada nueva solicitud.',
     'El estado inicial se elige dentro del registro o la modificación de la carrera.', 'SGT - 019, SGT - 020 y SGT - 038.')
crud(22, 'el tutor', 'Tutores', 'el nombre completo, correo, teléfono, especialidad y condición de activo',
     'Los tutores activos pueden seleccionarse al registrar o modificar una solicitud.', 'SGT - 023 y SGT - 040.')
crud(23, 'el tutor', 'Tutores', 'el nombre completo, correo, teléfono, especialidad y condición de activo',
     'La modificación actualiza la información del tutor. Su condición de activo determina su disponibilidad para nuevas selecciones.', 'SGT - 022 y SGT - 040.', True)
crud(24, 'el alumno', 'Alumnos', 'la carrera, documento, nombres, apellidos, registro académico y datos de contacto',
     'El documento y el registro académico no deben repetirse. La carrera vincula al alumno con los requisitos de sus solicitudes.', 'SGT - 025, SGT - 026 y SGT - 038.')
crud(25, 'el alumno', 'Alumnos', 'la carrera, documento, nombres, apellidos, registro académico y datos de contacto',
     'Los cambios del alumno se reflejan en las solicitudes vinculadas con él. El documento y el registro académico deben conservar su identificación única.', 'SGT - 024 y SGT - 039.', True)
case(26, 'El usuario busca a un alumno por su documento para recuperar sus datos al recibir una solicitud.',
     'El usuario ha iniciado sesión y tiene acceso a la recepción de documentos.',
     'La pantalla muestra los datos del alumno encontrado o permite completar los de un alumno nuevo.',
     'Número de documento del alumno.', [
     ('El usuario ingresa a la recepción de documentos.', 'Si no tiene acceso, solicita la habilitación correspondiente.'),
     ('Escribe el documento e inicia la búsqueda.', 'Si el campo está vacío, debe ingresar el documento.'),
     ('El sistema busca al alumno y muestra sus datos.', 'Si no lo encuentra, el usuario puede completar los datos del nuevo alumno.'),
     ('El usuario revisa los datos y continúa con la solicitud.', 'Si detecta un dato incorrecto, lo corrige antes de guardar la solicitud.')],
     'La búsqueda permite recuperar datos, pero la solicitud se registra cuando el usuario completa y guarda la recepción.',
     'El usuario puede revisar la carrera y los datos de contacto recuperados.',
     'La consulta se realiza desde la pantalla de recepción de documentos.', 'SGT - 024 y SGT - 038.')
crud(27, 'el tipo de documento', 'Tipos de documento', 'el nombre, la descripción y la condición de activo',
     'Los tipos de documento permiten identificar los archivos que puede exigir cada carrera.', 'SGT - 028 y SGT - 031.')
crud(28, 'el tipo de documento', 'Tipos de documento', 'el nombre, la descripción y la condición de activo',
     'La modificación actualiza la identificación del documento utilizado en los requisitos de las carreras.', 'SGT - 027 y SGT - 032.', True)
crud(29, 'la extensión permitida', 'Extensiones permitidas', 'la extensión, su descripción, el tipo de archivo y la condición de activo',
     'Las extensiones activas determinan los formatos de archivo admitidos al cargar documentos de una solicitud.', 'SGT - 030 y SGT - 045.')
crud(30, 'la extensión permitida', 'Extensiones permitidas', 'la extensión, su descripción, el tipo de archivo y la condición de activo',
     'La configuración actualizada se utiliza para comprobar los archivos que se carguen posteriormente.', 'SGT - 029 y SGT - 045.', True)

def requirements(n, edit=False):
    case(n, 'El usuario responsable '+('actualiza los documentos y las condiciones de presentación exigidos por una carrera.' if edit else 'elige los documentos que debe presentar el alumno al registrar una solicitud de su carrera.'),
         'El usuario tiene acceso a Requisitos documentales y existen la carrera y los tipos de documento.',
         'La carrera conserva sus requisitos documentales actualizados.',
         'Carrera, tipos de documento, condición de obligatorio y observaciones.', [
         ('El usuario ingresa a Requisitos documentales.', 'Si no tiene acceso, solicita la habilitación al responsable.'),
         ('Selecciona la carrera que desea configurar.', 'Si la carrera no está disponible, revisa su registro.'),
         ('El sistema muestra los documentos configurados.', 'Si falta un tipo de documento, debe registrarlo previamente.'),
         ('El usuario selecciona los documentos y su obligatoriedad.', 'Puede ajustar las observaciones de cada requisito.'),
         ('Revisa la selección y guarda los cambios.', 'Si sale sin guardar, mantiene la configuración anterior.'),
         ('El sistema conserva los requisitos de la carrera.', 'Si no puede guardar, el usuario revisa los datos y vuelve a intentarlo.')],
         'Los documentos obligatorios deben estar presentes al guardar la recepción o edición de una solicitud. Los requisitos opcionales permiten continuar sin adjuntar ese archivo.',
         'La recepción de documentos muestra los requisitos correspondientes a la carrera elegida.',
         'Al modificar una solicitud se revisan los requisitos vigentes de su carrera.', 'SGT - 027, SGT - 038 y SGT - 045.')
requirements(31)
requirements(32, True)
crud(33, 'el estado de solicitud', 'Estados de solicitud', 'el nombre, la descripción y la condición de activo',
     'Los estados representan las etapas de seguimiento de una solicitud y se utilizan para configurar los movimientos de cada carrera.', 'SGT - 021 y SGT - 035.')
crud(34, 'el estado de solicitud', 'Estados de solicitud', 'el nombre, la descripción y la condición de activo',
     'Cambiar el nombre o la descripción actualiza la identificación de la etapa. Para mover una solicitud se debe ejecutar un movimiento autorizado.', 'SGT - 033 y SGT - 049.', True)

def movement(n, edit=False):
    case(n, 'El usuario responsable '+('modifica un movimiento permitido entre dos etapas del trámite de una carrera.' if edit else 'define un movimiento permitido entre dos etapas del trámite de una carrera.'),
         'El usuario tiene acceso al flujo de solicitudes y existen la carrera y los estados que desea utilizar.',
         'La carrera conserva el movimiento configurado para el seguimiento de sus solicitudes.',
         'Carrera, estado de origen, estado de destino, acción y condiciones del movimiento.', [
         ('El usuario ingresa al flujo de solicitudes por carrera.', 'Si no tiene acceso, solicita la habilitación al responsable.'),
         ('Selecciona el movimiento para editar.' if edit else 'Selecciona la opción para crear un movimiento.', 'Si no encuentra la carrera o los estados, revisa sus registros.'),
         ('El sistema muestra los datos del movimiento.', 'Si abandona la pantalla, no se guardan cambios.'),
         ('El usuario elige la carrera, el origen, el destino y la acción.', 'Revisa que las etapas correspondan al trámite que desea habilitar.'),
         ('Define si requiere comentario o fecha y guarda.', 'Si falta información necesaria, la completa antes de guardar.'),
         ('El sistema conserva el movimiento configurado.', 'Si no puede guardar, el usuario revisa los datos e intenta nuevamente.')],
         'El movimiento solo puede utilizarse para la carrera y el estado de origen configurados, y por un grupo que tenga autorización para ejecutarlo.',
         'La configuración permite ofrecer acciones de seguimiento en el detalle de la solicitud.',
         'Modificar el flujo no cambia por sí mismo el estado de las solicitudes existentes.', 'SGT - 014, SGT - 037 y SGT - 049.')
movement(35)
movement(36, True)
case(37, 'El usuario responsable establece si un movimiento exige un comentario o una fecha de presentación al ejecutarlo.',
     'El usuario tiene acceso al flujo de solicitudes y puede registrar o editar el movimiento.',
     'El movimiento conserva las condiciones que se solicitarán al usuario durante su ejecución.',
     'Movimiento y selección de comentario o fecha obligatorios.', [
     ('El usuario abre la creación o edición del movimiento.', 'Si no encuentra el movimiento, revisa la carrera y el listado.'),
     ('Revisa la acción y las etapas de origen y destino.', 'Si no corresponden, corrige la configuración.'),
     ('Marca si la acción requiere un comentario.', 'Si no lo requiere, deja esa condición desmarcada.'),
     ('Marca si requiere una fecha de presentación.', 'Si no la requiere, deja esa condición desmarcada.'),
     ('Guarda la configuración del movimiento.', 'Si sale sin guardar, mantiene las condiciones anteriores.'),
     ('El sistema solicita esos datos al ejecutar la acción.', 'Si falta un dato exigido, el movimiento no se completa.')],
     'La exigencia se define por movimiento. El usuario debe completar los datos obligatorios antes de cambiar la etapa de la solicitud.',
     'El comentario y la fecha acompañan el registro del movimiento realizado.',
     'Esta configuración se realiza al crear o modificar el flujo de la carrera.', 'SGT - 035, SGT - 036, SGT - 048 y SGT - 049.')

case(38, 'El usuario recibe una solicitud de tesis, completa los datos del alumno y adjunta los documentos requeridos por su carrera.',
     'El usuario tiene acceso a la recepción de documentos. Deben estar disponibles la carrera, sus requisitos y un estado inicial utilizable.',
     'La solicitud queda registrada con su número, sus documentos y el antecedente de recepción.',
     'Documento, datos del alumno, carrera, archivos y, si corresponde, tutor, tema y observación.', [
     ('El usuario abre la recepción y busca al alumno por documento.', 'Si no existe, completa sus datos para registrarlo con la solicitud.'),
     ('Revisa el nombre, la carrera y los datos del alumno.', 'Si faltan nombre, documento o carrera, debe completarlos.'),
     ('Completa el tema, tutor u observación cuando corresponde.', 'Puede continuar sin esos datos opcionales.'),
     ('Adjunta los documentos requeridos por la carrera.', 'Si falta un obligatorio o un archivo no es admitido, corrige la carga.'),
     ('Revisa la información y guarda la solicitud.', 'Si no puede guardar, el sistema informa el problema.'),
     ('El sistema confirma la recepción y muestra el número de solicitud.', 'Si la recepción no se completó, el usuario debe revisar e intentar nuevamente.')],
     'Cada archivo debe tener una extensión permitida y no superar 20 MB. La solicitud comienza en el estado inicial definido para la carrera o en un estado activo disponible.',
     'La recepción conserva los datos del alumno y deja un antecedente en el historial de la solicitud.',
     'La selección de la carrera determina los documentos que debe presentar el alumno.', 'SGT - 026, SGT - 040 y SGT - 045.')
case(39, 'El usuario de secretaría corrige los datos de una solicitud registrada y, cuando corresponde, actualiza sus documentos.',
     'El usuario pertenece a un grupo de secretaría y puede acceder a una solicitud activa dentro de su ámbito de consulta.',
     'La solicitud conserva los datos actualizados y el antecedente de la modificación, sin cambiar su etapa.',
     'Solicitud, datos del alumno, carrera, tutor, tema, observación y archivos de reemplazo si corresponde.', [
     ('El usuario de secretaría localiza la solicitud y abre su edición.', 'Si no está autorizado, el sistema impide la modificación.'),
     ('El sistema muestra los datos y los documentos actuales.', 'Si la solicitud no está disponible, vuelve al listado.'),
     ('El usuario corrige los datos que correspondan.', 'Si cambia la carrera, revisa los requisitos de la nueva selección.'),
     ('Selecciona archivos nuevos solo cuando necesita reemplazarlos.', 'Si conserva un archivo, no necesita cargarlo nuevamente.'),
     ('Revisa los requisitos y guarda los cambios.', 'Si falta un documento obligatorio o un dato necesario, lo completa.'),
     ('El sistema guarda la modificación y su antecedente.', 'Si no puede guardar, el usuario revisa el aviso e intenta nuevamente.')],
     'La edición corresponde a secretaría. Los archivos nuevos reemplazan a los del mismo tipo; los demás se conservan. La solicitud mantiene su estado actual.',
     'La modificación queda visible en el historial de la solicitud.',
     'Las correcciones de datos del alumno también se reflejan en sus solicitudes vinculadas.', 'SGT - 025, SGT - 044 y SGT - 052.')
case(40, 'El usuario vincula un tutor con la solicitud para identificar al docente que acompañará el trabajo de tesis.',
     'El usuario puede registrar o modificar la solicitud y existe un tutor activo disponible.',
     'La solicitud conserva el tutor elegido.', 'Solicitud y tutor seleccionado.', [
     ('El usuario abre la recepción o edición de la solicitud.', 'Si no puede editarla, consulta con secretaría.'),
     ('Revisa los tutores disponibles.', 'Si no aparece el tutor, revisa su registro y su condición de activo.'),
     ('Selecciona el tutor correspondiente.', 'Puede dejar el tutor sin asignar porque es un dato opcional.'),
     ('Guarda la solicitud con la selección realizada.', 'Si no guarda, no se modifica la asignación.')],
     'La asignación del tutor forma parte del registro o la edición de la solicitud.',
     'El tutor seleccionado puede consultarse en los datos de la solicitud.',
     'El usuario puede actualizar la asignación al editar la solicitud, cuando tiene autorización.', 'SGT - 022, SGT - 038 y SGT - 039.')

case(41, 'El usuario consulta las solicitudes que tiene autorizadas para localizar los trámites que necesita atender.',
     'El usuario ha iniciado sesión y tiene acceso a la revisión de solicitudes.',
     'El sistema muestra las solicitudes activas comprendidas en los permisos del usuario.',
     'Opción de revisión de solicitudes y, si corresponde, carrera seleccionada.', [
     ('El usuario ingresa a la revisión de solicitudes.', 'Si no tiene acceso, solicita la habilitación correspondiente.'),
     ('El sistema presenta las solicitudes permitidas.', 'Si no hay coincidencias, el listado aparece sin resultados.'),
     ('El usuario revisa el listado o elige una carrera.', 'Si no encuentra una solicitud, revisa la carrera y su alcance de consulta.'),
     ('Selecciona una solicitud para consultar su detalle.', 'Si ya no está disponible, vuelve al listado.')],
     'La consulta considera la facultad del grupo y los estados visibles que tenga asignados. Las solicitudes se presentan desde las más recientes.',
     'El listado permite pasar al detalle de una solicitud autorizada.',
     'La ausencia de resultados puede depender de los permisos y de la carrera elegida.', 'SGT - 042, SGT - 043 y SGT - 044.')
case(42, 'El usuario consulta las solicitudes de la facultad vinculada con su grupo, según el alcance asignado a su cuenta.',
     'El usuario tiene acceso a la revisión de solicitudes y pertenece a un grupo.',
     'La consulta y el detalle respetan el ámbito de facultad del grupo.', 'Cuenta del usuario y facultad asignada a su grupo.', [
     ('El usuario ingresa a la revisión de solicitudes.', 'Si no tiene acceso, debe solicitar la habilitación.'),
     ('El sistema reconoce la facultad del grupo del usuario.', 'Si el grupo no tiene facultad, se consideran todas las facultades.'),
     ('El sistema presenta las solicitudes dentro de ese alcance.', 'Las solicitudes ajenas a la facultad asignada no se muestran.'),
     ('El usuario abre una solicitud del listado.', 'Si no está comprendida en su alcance, no puede consultar su detalle.')],
     'El alcance se aplica automáticamente según la carrera del alumno. El usuario no elige otra facultad desde la pantalla de revisión.',
     'Los demás permisos de consulta siguen aplicándose dentro de ese alcance.',
     'El responsable configura la facultad al registrar o modificar el grupo.', 'SGT - 011 y SGT - 041.')
case(43, 'El usuario reduce el listado de solicitudes a una carrera para encontrar los trámites que desea consultar.',
     'El usuario tiene acceso al listado de revisión de solicitudes.',
     'El listado muestra las solicitudes autorizadas que corresponden a la carrera elegida.',
     'Carrera seleccionada en el listado.', [
     ('El usuario abre la revisión de solicitudes.', 'Si el listado está vacío, revisa sus permisos de consulta.'),
     ('Selecciona la carrera que desea consultar.', 'Puede quitar la selección para volver al conjunto autorizado.'),
     ('El sistema actualiza las solicitudes mostradas.', 'Si no existen coincidencias, muestra el listado sin resultados.'),
     ('El usuario revisa los resultados y abre una solicitud.', 'Si no encuentra la solicitud, revisa la carrera seleccionada.')],
     'La selección por carrera conserva las restricciones de facultad y de estados visibles del grupo.',
     'El filtro modifica el listado presentado; los datos de las solicitudes se conservan.',
     'El usuario puede cambiar la carrera seleccionada durante la consulta.', 'SGT - 041 y SGT - 044.')
case(44, 'El usuario consulta los datos, documentos e historial de una solicitud para conocer su situación y las acciones disponibles.',
     'El usuario tiene acceso a la revisión y la solicitud está comprendida en su ámbito de consulta.',
     'El usuario dispone de la información de la solicitud y puede elegir una acción autorizada.',
     'Solicitud seleccionada.', [
     ('El usuario localiza la solicitud en el listado.', 'Si no la encuentra, revisa la carrera y sus permisos.'),
     ('Selecciona la opción para ver el detalle.', 'Si no tiene autorización, el sistema impide el acceso.'),
     ('El sistema muestra los datos del alumno y del trámite.', 'Si la solicitud no está disponible, el usuario vuelve al listado.'),
     ('El usuario revisa los documentos presentados.', 'Si necesita ver un archivo, selecciona su opción de apertura.'),
     ('Consulta los antecedentes y las acciones disponibles.', 'Si no tiene movimientos autorizados, continúa con la consulta.'),
     ('El usuario vuelve al listado o continúa con una acción.', 'Si decide cambiar la etapa, debe completar los datos exigidos.')],
     'Las acciones disponibles dependen de la carrera, de la etapa actual y de las autorizaciones del grupo.',
     'La consulta permite conocer el estado y los antecedentes sin modificar la solicitud.',
     'Los documentos que se presentan corresponden a las versiones vigentes.', 'SGT - 046, SGT - 049 y SGT - 050.')
case(45, 'El usuario adjunta un archivo para cumplir un requisito documental de la solicitud.',
     'El usuario puede registrar o editar la solicitud y conoce los documentos requeridos por su carrera.',
     'El archivo queda disponible en la solicitud cuando se guarda correctamente la recepción o edición.',
     'Tipo de documento y archivo seleccionado.', [
     ('El usuario abre la recepción o edición de la solicitud.', 'Si no puede editarla, consulta con secretaría.'),
     ('Revisa los documentos requeridos por la carrera.', 'Si cambia la carrera, revisa los nuevos requisitos.'),
     ('Selecciona el archivo para el tipo documental correspondiente.', 'Si eligió un archivo incorrecto, lo sustituye antes de guardar.'),
     ('El sistema comprueba el formato y el tamaño.', 'Si la extensión no está permitida o supera 20 MB, debe elegir otro archivo.'),
     ('El usuario completa la recepción y guarda.', 'Si falta un archivo obligatorio, el sistema impide completar la recepción.'),
     ('El sistema conserva el documento con la solicitud.', 'Si no se guarda la solicitud, la carga no se completa.')],
     'Cada archivo debe corresponder al requisito seleccionado, tener una extensión permitida y no superar 20 MB.',
     'El documento puede abrirse posteriormente desde el detalle de la solicitud.',
     'La carga se completa dentro del registro o la edición de la solicitud.', 'SGT - 031, SGT - 038 y SGT - 052.')
case(46, 'El usuario abre un documento de la solicitud para revisar su contenido.',
     'El usuario puede consultar la solicitud y el documento está disponible.',
     'El usuario accede al archivo para visualizarlo o descargarlo según el formato y el navegador.',
     'Documento seleccionado desde la solicitud.', [
     ('El usuario abre el detalle de la solicitud.', 'Si no tiene acceso, no puede consultar sus documentos.'),
     ('Selecciona el documento que desea revisar.', 'Si no aparece, revisa los archivos disponibles en la solicitud.'),
     ('El sistema entrega el archivo seleccionado.', 'Si el archivo no está disponible, informa que no puede abrirse.'),
     ('El usuario visualiza o descarga el archivo.', 'Si el navegador no muestra el formato, lo abre con una aplicación compatible.')],
     'La apertura entrega el archivo presentado por el usuario y permite consultar su contenido.',
     'La consulta del archivo conserva el documento guardado en la solicitud.',
     'La forma de apertura depende de las posibilidades del navegador y del formato del archivo.', 'SGT - 044 y SGT - 047.')
case(47, 'El usuario revisa los datos y documentos de una solicitud para decidir si corresponde realizar un movimiento autorizado.',
     'El usuario tiene acceso a la revisión y la solicitud se encuentra dentro de su ámbito de consulta.',
     'El usuario conoce la situación de la solicitud y, si realiza un movimiento, queda registrado su resultado.',
     'Solicitud, documentos, historial y acción elegida cuando corresponde.', [
     ('El usuario localiza la solicitud en el listado.', 'Si no aparece, revisa la carrera y sus permisos de consulta.'),
     ('Abre el detalle y verifica los datos del trámite.', 'Si no tiene autorización, el sistema impide el acceso.'),
     ('Abre los documentos que necesita revisar.', 'Si falta un documento, verifica los archivos presentados.'),
     ('Consulta los antecedentes de la solicitud.', 'Si no hay movimientos anteriores, revisa el antecedente de recepción.'),
     ('Decide si corresponde utilizar una acción disponible.', 'Puede terminar la revisión sin modificar el estado.'),
     ('Si corresponde, completa los datos y ejecuta el movimiento.', 'Si faltan datos exigidos, los completa antes de continuar.')],
     'El usuario solo puede ejecutar las acciones autorizadas para su grupo y para la etapa actual de la carrera.',
     'Si se ejecuta un movimiento, la solicitud cambia de etapa y conserva un antecedente en su historial.',
     'La revisión se realiza desde el detalle, los archivos y el historial de la solicitud.', 'SGT - 044, SGT - 046, SGT - 049 y SGT - 050.')
case(48, 'El usuario acompaña un movimiento de la solicitud con un comentario que explica la acción realizada.',
     'El usuario puede ejecutar un movimiento que ofrece o exige un comentario.',
     'El comentario queda registrado en el historial junto con el movimiento completado.',
     'Solicitud, acción y comentario.', [
     ('El usuario abre una solicitud y elige un movimiento disponible.', 'Si no tiene acciones habilitadas, no puede realizar el movimiento.'),
     ('Escribe el comentario correspondiente a la acción.', 'Si el comentario es obligatorio y está vacío, debe completarlo.'),
     ('Completa los demás datos exigidos y ejecuta la acción.', 'Si falta una fecha requerida, debe ingresarla.'),
     ('El sistema guarda el comentario con el movimiento.', 'Si la acción no se completa, el comentario no se registra por separado.')],
     'El comentario se guarda al ejecutar el movimiento. Su obligatoriedad depende de la configuración de la acción.',
     'El usuario puede consultar el comentario entre los antecedentes de la solicitud.',
     'El registro del comentario forma parte del cambio de etapa.', 'SGT - 037, SGT - 049 y SGT - 050.')
case(49, 'El usuario ejecuta una acción autorizada para hacer avanzar o cambiar de etapa una solicitud de tesis.',
     'El usuario puede consultar la solicitud y su grupo tiene autorizado un movimiento válido para su carrera y etapa actual.',
     'La solicitud queda en la etapa de destino y el movimiento se incorpora a su historial.',
     'Solicitud, acción seleccionada y comentario o fecha cuando sean requeridos.', [
     ('El usuario abre el detalle de la solicitud.', 'Si no tiene acceso, el sistema impide continuar.'),
     ('Revisa las acciones disponibles y elige la que corresponde.', 'Si no hay acciones habilitadas, puede continuar con la consulta.'),
     ('El sistema indica los datos que requiere la acción.', 'Si el movimiento dejó de estar disponible, debe actualizar la consulta.'),
     ('El usuario completa el comentario o la fecha solicitados.', 'Si omite un dato obligatorio, el sistema solicita completarlo.'),
     ('Ejecuta la acción seleccionada.', 'Si no corresponde a la etapa actual, el sistema impide el movimiento.'),
     ('El sistema actualiza la etapa y registra el antecedente.', 'Si no puede completar la acción, el usuario revisa el aviso antes de reintentar.')],
     'La acción debe corresponder a la carrera y al estado actual de la solicitud, y estar autorizada para el grupo del usuario.',
     'El historial conserva la acción, las etapas anterior y nueva, la fecha, el usuario y el comentario cuando corresponde.',
     'Cuando la acción exige una fecha de presentación, esta se incorpora a los datos de la solicitud.', 'SGT - 014, SGT - 037, SGT - 048 y SGT - 050.')
case(50, 'El usuario consulta los antecedentes de una solicitud para conocer cómo se recibió y qué cambios o movimientos se realizaron.',
     'El usuario tiene autorización para consultar el detalle de la solicitud.',
     'El usuario conoce la secuencia de antecedentes registrados para la solicitud.',
     'Solicitud seleccionada.', [
     ('El usuario abre el detalle de la solicitud.', 'Si no tiene autorización, el sistema impide el acceso.'),
     ('Ubica el historial de la solicitud.', 'Si no existen movimientos posteriores, consulta el antecedente de recepción.'),
     ('Revisa las acciones, fechas, etapas y comentarios.', 'Si necesita comprobar un archivo, puede volver a los documentos de la solicitud.'),
     ('Finaliza la consulta o continúa revisando el trámite.', 'La consulta no permite editar ni eliminar los antecedentes.')],
     'Los antecedentes se presentan desde el más reciente e identifican al usuario que realizó cada acción.',
     'El historial permite seguir la recepción, las modificaciones y los movimientos registrados.',
     'La consulta conserva los antecedentes tal como fueron registrados.', 'SGT - 038, SGT - 039 y SGT - 049.')
case(51, 'El usuario responsable actualiza el listado de pantallas disponibles para poder asignar sus accesos a los grupos.',
     'El usuario tiene acceso a Accesos por grupo y a la opción de sincronización de pantallas.',
     'Las pantallas reconocidas por el sistema quedan disponibles en el listado de accesos.',
     'Opción Sincronizar pantallas.', [
     ('El usuario ingresa a Accesos por grupo.', 'Si no tiene acceso, solicita la habilitación correspondiente.'),
     ('Selecciona Sincronizar pantallas.', 'Si no necesita actualizar el listado, puede continuar con la asignación.'),
     ('El sistema revisa las pantallas conocidas.', 'Las pantallas que ya están registradas se conservan sin duplicarlas.'),
     ('Incorpora las pantallas que faltan.', 'Si la operación falla, el usuario revisa el aviso e intenta nuevamente.'),
     ('El usuario revisa el listado actualizado.', 'Si una opción aún no aparece, verifica que corresponda a una pantalla disponible.'),
     ('Selecciona el grupo para asignar los accesos necesarios.', 'La sincronización no otorga accesos automáticamente a los grupos.')],
     'La sincronización incorpora pantallas faltantes. El responsable debe guardar por separado los accesos que desea habilitar para cada grupo.',
     'Las pantallas quedan disponibles para su selección en Accesos por grupo.',
     'El usuario puede repetir la operación sin crear duplicados de las pantallas ya registradas.', 'SGT - 012, SGT - 015 y SGT - 016.')
case(52, 'El usuario de secretaría sustituye un documento de una solicitud para conservar la versión vigente del archivo presentado.',
     'El usuario de secretaría puede editar una solicitud activa y dispone del archivo que reemplazará al anterior.',
     'La solicitud muestra el nuevo archivo como documento vigente del tipo seleccionado.',
     'Solicitud, tipo de documento y nuevo archivo.', [
     ('El usuario de secretaría abre la edición de la solicitud.', 'Si no tiene autorización, el sistema impide modificarla.'),
     ('Revisa los documentos actuales e identifica el que debe sustituir.', 'Si no desea sustituir un documento, lo deja sin una nueva selección.'),
     ('Elige el nuevo archivo para el mismo tipo documental.', 'Si elige un archivo incorrecto, lo cambia antes de guardar.'),
     ('El sistema comprueba la extensión y el tamaño.', 'Si no está permitido o supera 20 MB, debe seleccionar otro archivo.'),
     ('El usuario revisa los requisitos y guarda la edición.', 'Si falta un requisito obligatorio, lo completa antes de guardar.'),
     ('El sistema conserva el nuevo documento como vigente.', 'Si no se guarda la edición, el reemplazo no se completa.')],
     'El archivo nuevo reemplaza al documento vigente del mismo tipo. Los documentos para los que no se elige un archivo nuevo se conservan.',
     'La modificación de la solicitud deja un antecedente en su historial.',
     'El reemplazo se realiza dentro de la edición de la solicitud por secretaría.', 'SGT - 039, SGT - 045 y SGT - 046.')
case(53, 'El usuario responsable retira de uso o elimina un registro de mantenimiento que ya no corresponde utilizar.',
     'El usuario tiene acceso al mantenimiento correspondiente y el registro está disponible.',
     'El registro queda inactivo o se elimina según el mantenimiento y las relaciones que conserva.',
     'Registro seleccionado y confirmación de la operación.', [
     ('El usuario abre el mantenimiento e identifica el registro.', 'Si no lo encuentra, revisa el listado correspondiente.'),
     ('Selecciona la opción de baja o eliminación.', 'Si decide conservarlo, abandona la operación.'),
     ('Revisa los datos y confirma la operación.', 'Si existen relaciones que impiden eliminarlo, debe revisarlas previamente.'),
     ('El sistema actualiza la disponibilidad del registro.', 'Si la operación no se completa, el registro conserva su situación anterior.')],
     'La baja de tutores, tipos de documento, extensiones, requisitos y movimientos los deja inactivos. Otros mantenimientos eliminan el registro cuando sus relaciones lo permiten.',
     'El resultado depende del mantenimiento desde el que se realiza la operación.',
     'El usuario debe verificar el registro seleccionado antes de confirmar su retiro.', 'SGT - 015, SGT - 016 y los mantenimientos de catálogos.')

assert set(CASES)==set(range(1,54))

def replace(p, value, label=None):
    value=value.replace('de el ', 'del ').replace('a el ', 'al ')
    props=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
    p.clear()
    if label:
        r=p.add_run(label+' ')
        if props is not None:r._r.insert(0,deepcopy(props))
        r.bold=True
    r=p.add_run(value)
    if props is not None:r._r.insert(0,deepcopy(props))
    r.bold=False

doc=Document(SOURCE)
blocks={}; current=None
for el in doc.element.body:
    if el.tag.endswith('}p'):
        p=Paragraph(el,doc)
        m=re.match(r'6\.3\.(\d+) ',p.text)
        if m: current=int(m[1]); blocks.setdefault(current,[])
        elif re.match(r'6\.[4-8] ',p.text):current=None
        if current:blocks[current].append(p)
    elif current and el.tag.endswith('}tbl'):
        blocks[current].append(Table(el,doc))

for n,items in blocks.items():
    c=CASES[n]
    tables=[item for item in items if isinstance(item,Table)]
    fields={'Breve Descripción:':('Breve Descripción:',c['brief']),
            'Precondición:':('Precondición:',c['pre']),
            'Postcondición:':('Postcondición:',c['post']),
            'Entrada principal:':('Entrada principal:',c['inputs']),
            'Regla del proceso:':('Regla del proceso:',c['rule']),
            'Datos y efectos:':('Resultado para el usuario:',c['effects']),
            'Consideración funcional:':('Consideración de uso:',c['consideration']),
            'Referencia de implementación:':('Casos de uso relacionados:',c['related']),
            'Caso de uso relacionado:':('Casos de uso relacionados:',c['related']),
            'Asociaciones de inclusión:':('Continuación de la tarea:',{
                4:'La cuenta registrada puede utilizarse para ingresar con los accesos de su grupo.',
                5:'La persona utiliza los datos actualizados de la cuenta en su próximo ingreso.',
                7:'El responsable puede seleccionar a la persona al crear una cuenta de usuario.',
                8:'Las cuentas vinculadas mantienen la información personal actualizada.',
                9:'El responsable puede asignar el grupo a las cuentas que correspondan.',
                10:'El responsable puede revisar las cuentas y los permisos vinculados al grupo.',
                12:'Los integrantes del grupo pueden acceder a las pantallas habilitadas.',
                13:'Los integrantes del grupo consultan las solicitudes según la selección guardada.',
                14:'Los integrantes del grupo pueden elegir las acciones habilitadas al revisar solicitudes.',
                16:'El responsable puede seleccionar las pantallas al configurar los accesos de un grupo.',
                19:'El responsable puede definir los documentos y los movimientos de la carrera.',
                20:'El responsable puede revisar los requisitos y el flujo de solicitudes de la carrera.',
                24:'El usuario puede recuperar los datos del alumno al recibir una solicitud.',
                25:'El usuario puede consultar los datos actualizados al revisar la solicitud del alumno.',
                29:'El usuario puede adjuntar archivos con los formatos habilitados.',
                30:'El usuario utiliza los formatos vigentes al presentar nuevos archivos.',
                31:'El usuario consulta los requisitos cuando selecciona la carrera en la recepción.',
                32:'El usuario revisa los requisitos actualizados antes de guardar una solicitud.',
                35:'El responsable puede autorizar este movimiento a los grupos que lo necesiten.',
                36:'El responsable puede revisar qué grupos tienen autorizado el movimiento.',
                37:'El usuario completa los datos exigidos al seleccionar la acción en una solicitud.',
                38:'El usuario puede localizar la solicitud para consultar sus documentos y su seguimiento.',
                39:'El usuario puede revisar la información actualizada desde el detalle de la solicitud.',
                44:'El usuario puede abrir los archivos, revisar el historial o ejecutar una acción disponible.',
                45:'El usuario puede abrir el documento desde el detalle de la solicitud.',
                47:'El usuario puede consultar el resultado de un movimiento en el historial.',
                49:'El usuario puede comprobar la nueva etapa y consultar el antecedente registrado.',
                51:'El responsable selecciona un grupo y guarda las pantallas que desea habilitar.',
                52:'El usuario puede abrir la versión vigente desde el detalle de la solicitud.'
            }.get(n,c['consideration']))}
    if n==51:fields['Actor o actores:']=('Actor o actores:','Administrador con acceso a la gestión de permisos.')
    for p in items:
        if not isinstance(p,Paragraph):continue
        for prefix,(label,value) in fields.items():
            if p.text.startswith(prefix):replace(p,value,label);break
    steps=c['steps']
    # Fichas de dos páginas: cuatro eventos completos. Las extensas conservan
    # dos tablas de tres eventos, como en la distribución del modelo.
    if len(tables)==1 and len(steps)==6:
        steps=[steps[0],(steps[1][0]+' '+steps[3][0],steps[3][1]),steps[4],steps[5]]
    slices=[steps] if len(tables)==1 else [steps[:3],steps[3:]]
    count=0
    for table,part in zip(tables,slices):
        prototype=deepcopy(table.rows[1]._tr)
        while len(table.rows)>1: table._tbl.remove(table.rows[-1]._tr)
        for normal,alt in part:
            count+=1
            table._tbl.append(deepcopy(prototype))
            for cell,text in zip(table.rows[-1].cells,[f'{count}. {normal}',f'{count}.1 {alt}']):
                replace(cell.paragraphs[0],text)
    assert count==len(steps),(n,count,len(steps))

doc.save(OUTPUT)
(ROOT/'tmp/tesis_modelo/casos_usuario_contenido.json').write_text(json.dumps(CASES,ensure_ascii=False,indent=2),encoding='utf-8')
print(OUTPUT)
print(f'Fichas actualizadas: {len(blocks)}; tablas: {sum(isinstance(i,Table) for b in blocks.values() for i in b)}')
