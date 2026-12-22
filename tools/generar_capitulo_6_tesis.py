"""Capítulo 6, páginas 25 a 203, según el PDF de referencia y el código local."""
from pathlib import Path
import re, json, math, html, collections
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, String, Circle, Ellipse, Polygon
from reportlab.graphics import renderPDF
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'documentacion'/'Capitulo_6_Gestion_Tesis'
QA=ROOT/'tmp'/'tesis_modelo'
OUT.mkdir(parents=True,exist_ok=True)
(QA/'diagramas').mkdir(exist_ok=True)
for name,file in [('TNR','times.ttf'),('TNRB','timesbd.ttf'),('TNRI','timesi.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
pdfmetrics.registerFontFamily('TNR',normal='TNR',bold='TNRB',italic='TNRI',boldItalic='TNRB')
W,H=595.56,842.04
CW=W-144
PAGES=[]
source=Document(ROOT/'documentacion'/'Relevamiento_Gestion_Tesis_Ajustado.docx')
cases={}
for p in source.paragraphs:
    m=re.match(r'SGT-(\d{3}) (.+)',p.text)
    if m:
        n=int(m[1]); cases[n]={'id':n,'title':m[2]}
    elif cases and ':' in p.text:
        k,v=p.text.split(':',1)
        if k in ['Actor principal','Descripción','Precondición','Curso normal','Curso alternativo','Postcondición','Referencia']: cases[n][k]=v.strip()
assert len(cases)==53

# Esquema real de tablas, atributos y relaciones del DDL incluido en el proyecto.
sql=(ROOT/'database'/'20260903_crear_bd_postgresql.sql').read_text(encoding='utf-8-sig')
schema={}; fks=[]
for m in re.finditer(r'CREATE TABLE "([^"]+)"\s*\((.*?)\n\);',sql,re.S):
    name,body=m.groups(); fields=[]
    for line in body.splitlines():
        z=re.match(r'\s*"([^"]+)"\s+(.+)',line)
        if z:
            field,rest=z.groups(); typ=re.split(r'\s+(?:NOT NULL|NULL|DEFAULT|GENERATED|PRIMARY KEY)',rest)[0].rstrip(',')
            fields.append((field,typ,'PK' if 'PRIMARY KEY' in rest else ''))
    for z in re.finditer(r'FOREIGN KEY \("([^"]+)"\) REFERENCES "([^"]+)"\("([^"]+)"\)',body):
        f,target,pk=z.groups(); fks.append((name,f,target,pk))
        fields=[(a,b,'FK' if a==f and not c else c) for a,b,c in fields]
    z=re.search(r'PRIMARY KEY \(([^)]+)\)',body)
    if z:
        pks=re.findall(r'"([^"]+)"',z[1]); fields=[(a,b,'PK/FK' if c=='FK' else 'PK') if a in pks else (a,b,c) for a,b,c in fields]
    schema[name]=fields
assert len(schema)==21

GROUPS=[
    (range(1,4),'Login','Acceso','USUARIOS', 'usuario, contraseña y confirmación cuando corresponde'),
    (range(4,7),'Usuario','USUARIO','USUARIOS','código de usuario, persona, grupo, contraseña y activo'),
    (range(7,9),'Personas','PERSONA','PERSONAS','documento, nombre, sexo, nacimiento, estado civil, email, dirección y sitio web'),
    (range(9,12),'GruposUsuario','GRUPO','GRUPOS_USUARIOS','código de grupo, descripción y facultad'),
    (range(12,15),'AccesosGrupo','ACCESO','GRUPOS_USUARIOS','grupo, formularios, estados visibles y transiciones seleccionadas'),
    ([15],'Modulo','MODULO','MODULOS','código de módulo y descripción'),
    ([16],'Forma','FORMA','FORMAS','módulo, nombre de forma y descripción'),
    (range(17,19),'Facultad','FACULTAD','FACULTAD','código de facultad, nombre y activo'),
    (range(19,22),'Carrera','CARRERA','CARRERA','descripción, facultad y estado inicial de tesis'),
    (range(22,24),'Tutor','TUTOR','TUTOR','nombre completo, correo, teléfono, especialidad, activo y fecha de registro'),
    (range(24,26),'Alumno','ALUMNO','ALUMNO','carrera, documento, nombres, apellidos, registro académico, correo, teléfono y activo'),
    ([26],'EntradaDoc','ENTDOC','ALUMNO','número de documento del alumno'),
    (range(27,29),'TipoDocumento','TIPODOC','TIPO_DOCUMENTO','nombre, descripción y activo'),
    (range(29,31),'TipoExtension','TIPEXT','TIPO_EXTENSION','extensión, descripción, tipo MIME y activo'),
    (range(31,33),'CarreraDocumentoRequerido','DOCCARR','CARRERA_DOCUMENTO_REQUERIDO','carrera, tipos documentales seleccionados, obligatorio y observación'),
    (range(33,35),'EstadoSolicitud','ESTSOL','ESTADO_SOLICITUD','nombre de estado, descripción y activo'),
    (range(35,38),'CarreraFlujoTransicion','FLUJOTES','CARRERA_FLUJO_TRANSICION','carrera, origen, destino, acción, requiere comentario, requiere fecha y activo'),
    (range(38,41),'EntradaDoc','ENTDOC','SOLICITUD_TESIS','alumno, documento, carrera, registro académico, correo, teléfono, tutor, tema y observación'),
    (range(41,45),'RevisionSolicitud','REVSOL','SOLICITUD_TESIS','carrera seleccionada, grupo del usuario y solicitud cuando se abre el detalle'),
    ([45],'EntradaDoc','ENTDOC','SOLICITUD_DOCUMENTO','solicitud, tipo documental y archivo adjunto'),
    (range(46,51),'RevisionSolicitud','REVSOL','SOLICITUD_TESIS','solicitud, documento o transición según la acción seleccionada'),
    ([51],'AccesosGrupo','ACCESO','FORMAS','catálogo fijo de pantallas conocidas por la aplicación'),
    ([52],'EntradaDoc','ENTDOC','SOLICITUD_DOCUMENTO','solicitud activa, tipo documental y archivo de reemplazo'),
    ([53],'Tutor','Mantenimiento','TUTOR','identificador del registro y confirmación de baja o eliminación'),
]
for ids,ctrl,screen,table,fields in GROUPS:
    for n in ids: cases[n].update(ctrl=ctrl,screen=screen,table=table,fields=fields)

# Reglas y efectos específicos; no se infieren validaciones por semejanza de pantallas.
NOTES={
1:('La búsqueda de acceso compara código de usuario y hash SHA 256 en Base64. La consulta no comprueba explícitamente el campo Activo.','La cookie incorpora IdUsuario, IdPersona, IdGrupo, nombre, rol e imagen de perfil. La expiración se solicita a 45 minutos.','El resultado correcto redirige a Bienvenido. Credenciales incorrectas producen una respuesta JSON de rechazo.'),
2:('ActualizarPassword comprueba contraseña no vacía y coincidencia con confirmarPass. Localiza a la persona por Documento.','Si no existe cuenta para la persona, el código contempla crear una con el grupo USER. La política visual de ConfigPass.js no sustituye la validación del servidor.','No se verifica recuperación mediante correo o token. No se atribuye a este flujo una comprobación de contraseña anterior que el método no ejecuta.'),
3:('LogOut invoca SignOutAsync para el esquema de cookies y redirige a Login/Index.','No se implementa una confirmación de cierre en el método. No es necesario acceder a la base para eliminar la autenticación.','Cerrar la sesión no elimina solicitudes, documentos ni antecedentes del usuario.'),
4:('Create exige código de usuario y contraseña no vacíos y transforma la contraseña antes de guardarla.','La persona y el grupo se seleccionan de catálogos existentes. FecCreacion se establece cuando no fue proporcionada y Activo vacío se normaliza a S.','La unicidad del código está definida en la base. El controlador no captura de forma específica todos los conflictos de persistencia.'),
5:('Edit recupera el usuario y limpia la contraseña para no mostrar el valor almacenado.','Si la contraseña se deja vacía conserva el hash existente; si se completa, guarda su transformación. Conserva FecCreacion.','El cambio de grupo se guarda con la cuenta; los claims de una sesión existente no se regeneran dentro de esta edición.'),
6:('El grupo del usuario se modifica desde Crear o Editar usuario; no existe una colección de varios grupos por cuenta.','IdGrupo relaciona USUARIOS con GRUPOS_USUARIOS. Al iniciar sesión se copia el grupo a los claims.','Tener una pantalla asignada no equivale a tener una transición de tesis autorizada.'),
7:('Create establece FecAlta si está vacía y actualiza FecActualizacion con la fecha del servidor.','PERSONAS identifica a quienes se vinculan con cuentas; ALUMNO es otra entidad y no se crea por guardar una persona.','Documento posee una restricción única en el esquema. No se presume un alta automática en la cuenta de usuario.'),
8:('Edit exige coincidencia del identificador y busca la persona existente antes de guardar.','Conserva FecAlta y cambia FecActualizacion. La modificación de la persona no constituye una modificación del alumno.','Los campos de navegación se excluyen de la validación del formulario; la relación con usuarios se mantiene mediante sus claves.'),
9:('El grupo contiene código, descripción y una facultad opcional. El código está limitado a seis caracteres en el mapeo.','El grupo puede vincularse con usuarios, formas, estados visibles y transiciones, mediante relaciones diferentes.','Crear el grupo no le asigna automáticamente todos los permisos de las pantallas.'),
10:('La edición modifica el registro identificado por IdGrupo. La facultad es una referencia opcional.','Los permisos se administran mediante Accesos por grupo, no se deducen de la descripción del grupo.','El código ADMIN tiene una excepción explícita en el filtro de pantallas; la regla de secretaría se comprueba además en la edición de solicitudes.'),
11:('IdFacultad en GRUPOS_USUARIOS determina el ámbito de revisión, no un filtro manual elegido para cada consulta.','Un grupo sin facultad permite consultar todas las facultades dentro de los demás controles de acceso.','La restricción se aplica a través de la carrera actual del alumno relacionado con la solicitud.'),
12:('Asignar reemplaza la selección de formas del grupo. La relación se persiste en ACCESOS_GRUPOS.','El filtro exige autenticación, IdGrupo válido y forma asignada; ADMIN omite el control por forma.','La excepción de secretaría permite entrar a ENTDOC/Edit, donde se vuelve a validar el grupo.'),
13:('Los estados seleccionados se vinculan al grupo en GRUPOS_ESTADOS_SOLICITUD.','La revisión aplica el filtro solo cuando la lista de estados del grupo tiene elementos. Sin asignaciones, no agrega restricción por estado.','Esta selección regula consulta; no concede el derecho de ejecutar transiciones hacia esos estados.'),
14:('Las transiciones seleccionadas se vinculan al grupo en GRUPOS_FLUJO_TRANSICION.','Una lista vacía produce cero transiciones disponibles. El envío de un identificador manual no sustituye esta autorización.','El movimiento también debe corresponder a la carrera y al estado de origen actuales de la solicitud.'),
15:('El módulo agrupa formularios de navegación mediante IdModulo. Su código tiene restricción única.','La sincronización utiliza el módulo con CodigoModulo 01 y lo crea si no existe.','Un módulo no es un permiso de transición ni representa un estado del trámite.'),
16:('NOM_FORMA identifica la pantalla utilizada por AccesoPantalla. La combinación módulo y nombre es única.','FORMAS se vincula con grupos a través de ACCESOS_GRUPOS.','Registrar un formulario en el catálogo no crea un controlador ni implementa una nueva función de negocio.'),
17:('FACULTAD mantiene código, nombre y activo. Codigo posee unicidad en el esquema.','El catálogo de carreras y el de grupos utilizan esta entidad como referencia.','El alta no incorpora carreras ni usuarios de forma automática.'),
18:('El identificador determina la facultad editada. Las relaciones existentes la siguen referenciando por la misma clave.','Modificar el nombre no cambia por sí mismo las asignaciones de facultad en grupos o carreras.','Los selectores académicos utilizan facultades activas o con Activo nulo según la consulta del controlador.'),
19:('La carrera se relaciona opcionalmente con facultad y estado inicial de tesis.','Los combos de creación y edición se cargan con facultades y estados activos o de actividad nula.','Los documentos requeridos y las transiciones se configuran en otras pantallas; no se generan al crear la carrera.'),
20:('Edit comprueba el identificador y valida el modelo antes de actualizar.','Cambiar IdFacultad afecta al ámbito de las solicitudes consultadas a través de alumnos de esa carrera.','El cambio de estado inicial no recorre ni reescribe las solicitudes ya registradas.'),
21:('El valor se guarda en CARRERA.IdEstadoInicialTesis mediante el mantenimiento de carrera.','Al registrar una solicitud, se utiliza el estado de la carrera si existe; como alternativa se busca un estado activo con PENDIENTE y después otro activo.','Si no existe ningún estado aplicable, ObtenerEstadoInicial lanza una excepción y no completa el registro.'),
22:('El tutor posee nombre completo, correo, teléfono, especialidad, activo y fecha de registro.','El selector de EntradaDoc muestra tutores activos o con Activo nulo.','Guardar un tutor no le crea credenciales ni le concede acceso directo al sistema.'),
23:('La edición modifica los datos del tutor por IdTutor. La solicitud conserva la referencia al tutor.','La baja de Tutor se realiza marcando Activo N; no es una eliminación física en ese controlador.','Un cambio de datos del tutor se refleja al consultar las solicitudes que lo referencian.'),
24:('El alumno pertenece a una carrera y posee documento y registro académico con índices únicos.','El mantenimiento establece valores iniciales de actividad y fecha de registro. EntradaDoc también puede crear o actualizar al alumno por documento.','El alta de alumno no es un alta de cuenta de acceso y no genera una solicitud de tesis por sí sola.'),
25:('El registro del alumno es compartido por las solicitudes que lo referencian.','Modificar la carrera o datos personales del alumno puede reflejarse en consultas de solicitudes anteriores.','La eliminación física se rechaza cuando la base informa que existen solicitudes relacionadas.'),
26:('BuscarAlumnoPorDocumento elimina espacios exteriores del documento y busca un alumno activo o de actividad nula.','La respuesta JSON incluye nombre, documento, carrera, registro académico, correo y teléfono.','Si no hay coincidencia devuelve encontrado false; la búsqueda no guarda ni crea un alumno.'),
27:('El catálogo identifica la clase de documento por nombre, descripción y activo.','No define por sí mismo qué carrera lo exige: esa relación se guarda en CARRERA_DOCUMENTO_REQUERIDO.','Un tipo documental no contiene el archivo; los bytes pertenecen a SOLICITUD_DOCUMENTO.'),
28:('Los adjuntos conservan una referencia al tipo documental mediante IdTipoDocumento.','Los requisitos activos por carrera se consultan al preparar la recepción y al validar el envío.','Modificar el catálogo no convierte ni reemplaza los archivos ya almacenados.'),
29:('Normalizar elimina espacios, pasa la extensión a minúsculas y agrega el punto inicial si falta.','El esquema define unicidad de Extension. El campo MimeType es un dato de configuración.','La extensión permitida regula la carga; no acredita el contenido real del archivo.'),
30:('La edición vuelve a normalizar la extensión y comprueba el identificador recibido.','EntradaDoc utiliza las extensiones activas o de actividad nula y rechaza nuevas cargas fuera de ese conjunto.','La baja de la extensión marca Activo N y no elimina adjuntos históricos.'),
31:('Asignar presenta los tipos documentales activos para la carrera y la selección vigente.','Al guardar, desactiva relaciones actuales y reactiva o crea las seleccionadas con su obligatoriedad y observación.','La combinación carrera y tipo de documento es única; la asignación reutiliza la relación existente cuando corresponde.'),
32:('El mantenimiento permite editar una relación y la asignación permite actualizar el conjunto de requisitos de una carrera.','La recepción y la edición de solicitudes vuelven a consultar los requisitos vigentes.','No se ejecuta una migración automática de los archivos de todas las solicitudes al cambiar la configuración.'),
33:('El estado se registra con nombre, descripción y actividad. El nombre es único en el esquema.','Un estado puede ser inicial de carrera, origen o destino de transición y estado actual de una solicitud.','Crear un estado no crea un arco de flujo ni autoriza a un grupo a ejecutar movimientos.'),
34:('Edit valida el identificador y actualiza los datos del catálogo.','El historial conserva textos de EstadoAnterior y EstadoNuevo, no claves foráneas a esos nombres.','Renombrar un estado no reescribe las descripciones históricas ya guardadas.'),
35:('La transición pertenece a una carrera y relaciona un estado de origen con uno de destino.','Accion es el texto del movimiento y se normaliza eliminando espacios exteriores.','RequiereComentario y RequiereFechaPresentacion se verifican durante CambiarEstado, no al consultar el detalle.'),
36:('La edición identifica la transición y recarga combos si falla la validación del modelo.','Activo se normaliza a S cuando está vacío; la baja específica marca N.','Solo las transiciones activas o de actividad nula y autorizadas al grupo se muestran en la revisión.'),
37:('Los indicadores se guardan en CARRERA_FLUJO_TRANSICION, junto con origen, destino, carrera y acción.','La fecha exigida es FechaPresentacion; no se trata de una cita ni de una agenda de defensa.','Si el indicador de comentario está desactivado, el movimiento puede realizarse sin comentario.'),
38:('ValidarDatos exige nombre de alumno, documento y carrera. El tutor y el tema no tienen una exigencia explícita en ese método.','Si falta registro académico, ObtenerOCrearAlumno utiliza SIN seguido de un guion y el documento.','La transacción engloba la creación o actualización del alumno, solicitud, adjuntos e historial de recepción.'),
39:('El grupo debe contener SECRETAR en código o descripción al normalizar acentos y mayúsculas. ADMIN solo no satisface esa condición.','La edición mantiene el estado actual y registra EDICION_SECRETARIA.','Se valida contra los documentos actualmente requeridos por la carrera; un cambio de requisitos puede exigir un nuevo adjunto al editar.'),
40:('IdTutor es opcional tanto en el modelo como en el registro de solicitud.','El caso se ejecuta dentro de EntradaDoc o de su edición, no como una asignación autónoma.','La operación observada no completa FechaAsignacionTutor ni genera un circuito de aceptación del tutor.'),
41:('Index lista solicitudes activas o de actividad nula ordenadas por fecha de solicitud descendente.','Filtra por facultad cuando el grupo la tiene y por estados cuando el conjunto de estados asignados no está vacío.','El listado muestra número, fecha, alumno, documento, facultad, carrera, tutor, estado y enlace al detalle.'),
42:('El ámbito de facultad se calcula a partir del usuario y de su grupo persistido.','No se ofrece un selector manual de facultad en la vista de revisión inspeccionada.','La misma lógica de facultad y estados participa en la comprobación de acceso al detalle y al archivo.'),
43:('La acción Index recibe idCarrera como parámetro opcional.','La vista contiene el combo Carrera y botones Filtrar y Limpiar. Estado se muestra en la tabla sin selector de estado.','El filtro de carrera se combina con las restricciones existentes y no concede acceso a otra facultad.'),
44:('Detalle llama a PuedeAccederSolicitud antes de recuperar el modelo completo.','El modelo incluye datos del alumno, carrera, facultad, tutor, documentos activos, historial y transiciones disponibles.','Las fechas existentes se exponen para consulta, aunque no todas tienen un proceso de actualización verificado.'),
45:('El máximo verificado es 20 por 1024 por 1024 bytes por archivo y la extensión debe estar entre las activas.','Se guardan contenido binario, nombre, extensión, ContentType, tamaño, fecha y referencia al tipo documental.','El navegador solo puede presentar el contenido según soporte de formato; no se afirma conversión automática a PDF.'),
46:('Archivo busca un documento activo y comprueba acceso a su solicitud.','Si hay bytes los devuelve en línea; si no, contempla redirección a una ruta antigua distinta de BD.','Un documento inexistente o sin contenido utilizable devuelve NotFound; la falta de autorización devuelve Forbid.'),
47:('Revisar significa consultar el detalle y sus documentos y decidir si se ejecuta una transición.','No hay una acción independiente de guardado de dictamen en RevisionSolicitudController.','REVISION_DECANO existe en el modelo y se representa en el ER como estructura, sin atribuirle un proceso operativo no verificado.'),
48:('Comentario se persiste como Observacion de HISTORIAL_SOLICITUD al mover el estado.','Si la transición requiere comentario y el texto está vacío o en blanco, el movimiento se rechaza.','El controlador no ofrece una acción para guardar un comentario aislado sin cambio de estado.'),
49:('La transición debe ser activa, de la carrera de la solicitud y con origen igual a su estado actual.','Se verifica permiso del grupo y coincidencia del destino. El estado y el historial se guardan en una llamada SaveChangesAsync.','No se observó token de concurrencia o bloqueo explícito para resolver movimientos simultáneos; no se atribuye esa garantía al diagrama.'),
50:('El historial se ordena por FechaMovimiento descendente al construir el detalle.','Cada entrada contiene acción, observación, estado anterior, estado nuevo, fecha e IdUsuario.','No se verificó edición ni eliminación de movimientos desde la pantalla de revisión.'),
51:('Se busca CodigoModulo 01 y se crea el módulo Sistema si falta.','Se agregan 17 nombres de forma conocidos solo cuando no existen para ese módulo.','La sincronización no concede los formularios a todos los grupos; la asignación se guarda mediante otra operación.'),
52:('En GuardarDocumentos con reemplazarExistentes, los anteriores activos del mismo tipo se marcan N.','Se agrega un nuevo registro con los bytes del archivo seleccionado y se mantiene la edición dentro de la transacción.','Si no se selecciona un archivo nuevo, se conserva el actual. No se observó una pantalla de restauración de versiones.'),
53:('La política varía según controlador: Tutor, TipoDocumento, TipoExtension, CarreraDocumentoRequerido y CarreraFlujoTransicion aplican baja lógica.','Alumno, EstadoSolicitud, Usuario, Personas y Carrera contemplan eliminación física con manejo de relaciones en sus métodos de baja.','La ficha agrupa las bajas existentes para no atribuir a todos los catálogos un mismo comportamiento.')
}
assert set(NOTES)==set(cases)

# Contenido estructurado: una sola fuente para las versiones editable e impresa.
def text(t,bold=False,indent=0,leading=26,after=5,size=12):
    return {'type':'text','text':t,'bold':bold,'indent':indent,'leading':leading,'after':after,'size':size}
def label(k,v,**kw): return text('<b>'+html.escape(k)+':</b> '+html.escape(v),**kw)
def heading(t,level=2): return text(html.escape(t),True,18 if level==1 else 36,26,10)
def table(rows,widths=None,leading=23,size=12): return {'type':'table','rows':rows,'widths':widths or [170,CW-170],'leading':leading,'size':size}
def para(t,**kw): return text(html.escape(t),**kw)
def fig(d,name,height=535):
    dp=QA/'diagramas'/f'{name}.pdf'; renderPDF.drawToFile(d,str(dp))
    pd=pdfium.PdfDocument(str(dp)); bitmap=pd[0].render(scale=3); bitmap.to_pil().save(QA/'diagramas'/f'{name}.png'); pd.close()
    return {'type':'figure','drawing':d,'image':str(QA/'diagramas'/f'{name}.png'),'height':height,'name':name}
def page(*items): PAGES.append(list(items))

# Utilidades de diagramas UML vectoriales monocromos, con fuentes legibles.
def line(d,x1,y1,x2,y2,dash=False,stroke=0.7):
    d.add(Line(x1,y1,x2,y2,strokeWidth=stroke,strokeColor=colors.black,strokeDashArray=[3,3] if dash else None))
def s(d,x,y,t,size=9,bold=False,anchor='middle'):
    d.add(String(x,y,t,fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,textAnchor=anchor))
def wrap(t,maxwidth,font='Helvetica',size=9):
    lines=[]
    for raw in t.split('\n'):
        cur=''
        for word in raw.split():
            if pdfmetrics.stringWidth(word,font,size)>maxwidth:
                if cur: lines.append(cur);cur=''
                chunk=''
                for char in word:
                    if chunk and pdfmetrics.stringWidth(chunk+char,font,size)>maxwidth:
                        lines.append(chunk);chunk=''
                    chunk+=char
                cur=chunk
                continue
            test=(cur+' '+word).strip()
            if cur and pdfmetrics.stringWidth(test,font,size)>maxwidth: lines.append(cur); cur=word
            else: cur=test
        lines.append(cur)
    return lines
def words(d,x,y,t,w,size=9,bold=False,anchor='middle',leading=None):
    ls=wrap(t,w,'Helvetica-Bold' if bold else 'Helvetica',size)
    for i,v in enumerate(ls): s(d,x,y-i*(leading or size*1.35),v,size,bold,anchor)
    return len(ls)*(leading or size*1.35)
def arrow(d,x1,y1,x2,y2,dash=False,label=None,size=8):
    line(d,x1,y1,x2,y2,dash)
    a=math.atan2(y2-y1,x2-x1); L=6
    for delta in [-.45,.45]: line(d,x2,y2,x2-L*math.cos(a+delta),y2-L*math.sin(a+delta))
    if label: words(d,(x1+x2)/2,(y1+y2)/2+7,label,max(75,abs(x2-x1)-10),size)
def box(d,x,y,w,h,title,lines=None,size=9,stereo=None):
    d.add(Rect(x,y,w,h,fillColor=colors.white,strokeColor=colors.black,strokeWidth=.7))
    yy=y+h-16
    if stereo: s(d,x+w/2,yy,stereo,8); yy-=14
    used=words(d,x+w/2,yy,title,w-12,size,True); yy-=used+6
    if lines:
        line(d,x,yy+3,x+w,yy+3)
        for t in lines:
            used=words(d,x+6,yy-9,t,w-12,size-1,False,'start'); yy-=used+5
def actor(d,x,y,name):
    d.add(Circle(x,y+20,6,fillColor=colors.white,strokeColor=colors.black,strokeWidth=.7))
    line(d,x,y+14,x,y-5); line(d,x-10,y+6,x+10,y+6); line(d,x,y-5,x-9,y-18); line(d,x,y-5,x+9,y-18)
    words(d,x,y-34,name,65,8)
def usecases(title,ids,role='Usuario autorizado',general=False):
    d=Drawing(451,595); box(d,85,28,300,548,title,size=10)
    actor(d,37,300,role)
    if general:
        labels=ids
    else: labels=[f'SGT-{n:03}\n{cases[n]["title"]}' for n in ids]
    cols=2 if len(labels)>9 else 1; rows=math.ceil(len(labels)/cols)
    gap=480/max(rows,1)
    ellipses=[]
    for i,lab in enumerate(labels):
        col=i//rows; rr=i%rows; x=235 if cols==1 else 165+140*col; y=530-rr*gap
        rx=125 if cols==1 else 66; ry=min(24,gap*.39)
        line(d,49,303,x-rx,y)
        ellipses.append((lab,x,y,rx,ry))
    # Todas las asociaciones van detrás de todas las elipses, sin cruzar sus textos.
    for lab,x,y,rx,ry in ellipses:
        d.add(Ellipse(x,y,rx,ry,fillColor=colors.white,strokeColor=colors.black,strokeWidth=.65))
        ls=wrap(lab,rx*1.8,size=8 if cols==2 else 9)
        for j,t in enumerate(ls): s(d,x,y+(len(ls)-1)*5-j*10,t,8 if cols==2 else 9)
    return d

# 6.1: même occupation et trois pages de liste que le document de référence.
for a,b in [(1,24),(24,49),(49,54)]:
    it=[heading('6.1 Listado de casos de uso',1)] if a==1 else []
    for n in range(a,b): it.append(para(f'SGT - {n:03} {cases[n]["title"]}',indent=36,leading=26,after=0))
    if a==49:
        it += [para('Sistema de Gestión de Tesis',bold=True,indent=36,after=8),
            para('El catálogo conserva los identificadores del relevamiento ajustado. Algunos objetivos son funciones integradas en una misma pantalla, como seleccionar tutor, aplicar el ámbito de facultad o registrar el comentario de una transición.',indent=36),
            para('Los actores representan responsabilidades de administración, recepción, secretaría y revisión. El acceso real depende del grupo. Alumnos y tutores son datos del trámite y no se representan como usuarios de un portal propio.',indent=36),
            para('Las prioridades de las fichas son una clasificación documental propuesta. La fuente funcional es el código local revisado al 21 de octubre de 2026; el relevamiento no acredita pruebas de ejecución ni configuración de una instalación concreta.',indent=36)]
    page(*it)

# 6.2: seis diagramas como en el ejemplo; todos los identificadores aparecen.
uc_groups=[
('Casos de uso generales',['Autenticarse y cerrar sesión','Administrar cuentas y permisos','Mantener organización académica','Configurar documentos y flujo','Recibir y corregir solicitudes','Revisar y mover solicitudes','Consultar archivos e historial'],'Usuario autorizado',True),
('Acceso y administración de usuarios',list(range(1,17))+[51],'Usuario con permisos',False),
('Organización académica alumnos y tutores',list(range(17,27)),'Usuario con permisos',False),
('Documentos estados y transiciones',list(range(27,38)),'Administrador autorizado',False),
('Recepción edición y mantenimiento',[38,39,40,45,52,53],'Recepción o secretaría',False),
('Revisión de solicitudes y trazabilidad',[41,42,43,44,46,47,48,49,50],'Revisor autorizado',False)]
for i,(title,ids,role,general) in enumerate(uc_groups,1):
    it=[heading('6.2 Diagrama de casos de uso',1)] if i==1 else []
    it += [heading(f'6.2.{i} {title}'),fig(usecases('Sistema de Gestión de Tesis',ids,role,general),f'uc_{i}',555),
        para('Las asociaciones expresan participación. Cada operación conserva los controles de grupo y pantalla. La edición y el reemplazo documental requieren secretaría.' if i==5 else 'Las asociaciones no expresan orden temporal. Las funciones integradas se ejecutan dentro de las pantallas descritas en las fichas.',size=10,leading=16,after=0)]
    page(*it)

# Métodos concretos para trazabilidad y secuencias.
METHOD={1:'Login',2:'ActualizarPassword',3:'LogOut',4:'Create',5:'Edit',6:'Create / Edit',7:'Create',8:'Edit',9:'Create',10:'Edit',11:'Create / Edit',12:'Asignar',13:'Asignar',14:'Asignar',15:'Create / Edit / Delete',16:'Create / Edit / Delete',17:'Create',18:'Edit',19:'Create',20:'Edit',21:'Create / Edit',22:'Create',23:'Edit',24:'Create',25:'Edit',26:'BuscarAlumnoPorDocumento',27:'Create',28:'Edit',29:'Create',30:'Edit',31:'Asignar',32:'Asignar / Edit',33:'Create',34:'Edit',35:'Create',36:'Edit',37:'Create / Edit',38:'Registrar',39:'Edit',40:'Registrar / Edit',41:'Index',42:'Index / PuedeAccederSolicitud',43:'Index',44:'Detalle',45:'Registrar / Edit / GuardarDocumentos',46:'Archivo',47:'Detalle / CambiarEstado',48:'CambiarEstado',49:'CambiarEstado',50:'Detalle / ObtenerDetalle',51:'SincronizarPantallas',52:'Edit / GuardarDocumentos',53:'Delete / DeleteConfirmed'}
def normal_steps(c):
    v=c.get('Curso normal','')
    parts=re.split(r'(?<!\d)\b\d+\.\s+',v)
    return [p.strip().rstrip('.')+'.' for p in parts if p.strip()]

# Ajustes completos de cursos operativos donde la documentación base era resumida.
FLOWS={
1:[('El usuario abre Login y completa usuario y contraseña.','Si las credenciales son incorrectas, el sistema responde No tienes credenciales correctas y no genera la cookie.'),('La aplicación obtiene el hash y busca la cuenta junto con persona y grupo.','Si la consulta o el armado de la respuesta produce una excepción, devuelve Error en el servidor.'),('Se crea la identidad y se solicita la autenticación con cookies.','La existencia del campo Activo no implica su validación: esa condición no aparece en la consulta de acceso.'),('Se devuelve el destino Bienvenido y se accede a la navegación permitida.','El acceso a pantallas posteriores se verifica por separado mediante AccesoPantalla.')],
2:[('Se abre ActualizarPass con el usuario identificado y se completan contraseña y confirmación.','Si la contraseña está vacía o no coincide, se informa que las contraseñas no coinciden.'),('La aplicación busca PERSONAS por el documento recibido como usuario.','Si no encuentra la persona, informa datos incorrectos y no actualiza credenciales.'),('Busca la cuenta de la persona; actualiza su hash o contempla crear la cuenta con grupo USER.','Si USER no existe, ObtenerIdGrupoPorCodigo lo crea. No se modela envío de correo ni token de recuperación.'),('Guarda la actualización y devuelve success true.','Ante una excepción se informa que ocurrió un error al actualizar la contraseña.')],
3:[('El usuario selecciona Cerrar sesión en la navegación.','No se atribuye al método un diálogo de confirmación que no implementa.'),('LogOut solicita SignOutAsync del esquema de autenticación por cookies.','La operación no elimina datos de la cuenta ni registros de sus trámites.'),('La respuesta redirige a Index del controlador Login.','Para volver a pantallas protegidas se requiere una autenticación válida.')],
12:[('El usuario abre Accesos por grupo y elige Asignar para un grupo.','Grupo inexistente: la operación no puede cargarse.'),('La pantalla presenta formularios, estados y transiciones con las selecciones actuales.','Las tres selecciones son independientes; una forma no concede un movimiento de tesis.'),('Selecciona formularios y confirma el formulario de asignación.','La asignación reemplaza el conjunto de formas anterior del grupo.'),('Se vacían las relaciones actuales y se agregan las formas distintas que se encuentran por identificador.','Los identificadores que no corresponden a una forma existente no se agregan.'),('Se guardan las relaciones y se confirma la asignación.','ADMIN conserva la excepción del filtro de pantalla aun cuando no tenga formas asignadas.')],
13:[('Se abre Asignar del grupo y se consulta su selección de estados.','Si no hay estados seleccionados, el listado de revisión no agrega restricción por estado.'),('El administrador marca los estados que deben delimitar la consulta.','La selección no es un selector temporal del listado: se persiste como configuración del grupo.'),('El formulario reemplaza las relaciones de estados por las identificaciones válidas seleccionadas.','Los estados se agregan de forma distinta, evitando repetir una relación seleccionada.'),('Se guardan los cambios y las consultas de revisión usan el nuevo conjunto.','Los permisos de transición continúan comprobándose contra su propio conjunto de relaciones.')],
14:[('El administrador abre la asignación de permisos del grupo.','Debe tener acceso a ACCESO o la excepción de ADMIN.'),('Selecciona las transiciones permitidas entre las que ofrece la configuración.','No seleccionar transiciones significa que el grupo no puede ejecutar ninguna.'),('La aplicación limpia relaciones y agrega las transiciones distintas que existen.','Una transición no localizada por su identificador no se vincula.'),('Al guardar, el detalle muestra solo movimientos autorizados y del origen actual.','Aunque un identificador sea enviado manualmente, CambiarEstado revalida grupo, carrera, origen y destino.')],
26:[('En Entrada de documentos se ingresa el número de documento.','Documento vacío: devolver encontrado false.'),('La aplicación quita espacios exteriores y consulta alumnos activos o con actividad nula.','Sin coincidencia: devolver encontrado false sin crear datos.'),('Devuelve nombre, carrera, registro académico, correo y teléfono en JSON.','No se genera historial por la búsqueda ni se guarda una solicitud.'),('La interfaz utiliza esos datos para completar el formulario de recepción.','El registro definitivo sigue requiriendo el envío y validación de EntradaDoc.')],
31:[('Se selecciona una carrera en Documentos por carrera y se abre Asignar.','Carrera inexistente: devolver NotFound.'),('La aplicación muestra tipos documentales activos y marca relaciones activas existentes.','Si no existe relación seleccionada, se propone obligatoriedad para la selección nueva en la interfaz.'),('El usuario selecciona documentos y completa obligatoriedad y observaciones.','Desmarcar un requisito provoca su desactivación al guardar el conjunto.'),('Se cargan relaciones actuales de la carrera y se marcan inactivas.','No se borran adjuntos ya guardados en solicitudes.'),('Se reactivan o crean relaciones seleccionadas y se guardan sus atributos.','La combinación carrera y tipo documental mantiene la relación única del esquema.')],
38:[('El operador completa datos del alumno, carrera, tutor opcional, tema y observación.','Nombre, documento o carrera ausentes: agregar errores al formulario.'),('La aplicación recupera los requisitos activos de la carrera y los archivos enviados.','Sin extensiones activas: informar que no existen formatos configurados para carga.'),('Valida adjuntos obligatorios, extensión permitida y máximo de 20 MB por archivo.','Falta un adjunto obligatorio, extensión inválida o tamaño superior: devolver el formulario con errores.'),('Abre una transacción y crea o actualiza el alumno por número de documento.','Si no se proporcionó registro académico, utiliza SIN seguido de guion y el documento.'),('Obtiene el estado inicial y crea SOLICITUD_TESIS con fecha y actividad.','Si no hay estado inicial de carrera, busca PENDIENTE activo y después cualquier estado activo; si no hay ninguno, falla.'),('Guarda archivos, registra recepción en historial y confirma la transacción.','No se comunica éxito antes de guardar y confirmar. La interfaz muestra el número de solicitud registrada.')],
39:[('Secretaría abre Edit para una solicitud activa.','Grupo no reconocido como secretaría: devolver Forbid. Solicitud inexistente: devolver NotFound.'),('La aplicación compara el identificador de ruta con el del formulario.','Identificadores distintos: devolver BadRequest.'),('Recupera requisitos vigentes y datos de archivos actuales para validarlos.','El código devuelve el formulario si faltan datos o adjuntos obligatorios o falla una regla de archivo.'),('Actualiza datos del alumno, tutor, tema y observación dentro de una transacción.','Los datos del alumno son compartidos por sus solicitudes; no se crea una copia histórica de la ficha personal.'),('Conserva archivos no reemplazados y agrega reemplazos válidos desactivando anteriores.','Sin archivo nuevo conserva el actual; si un requisito obligatorio no tiene archivo vigente exige una carga.'),('Registra EDICION_SECRETARIA con el mismo estado y confirma.','No ejecuta una transición ni cambia el estado actual mediante este formulario.')],
40:[('El operador abre registro o edición y consulta el selector de tutores activos.','La asignación se integra al formulario de solicitud, sin pantalla separada.'),('Selecciona un tutor si corresponde y completa el resto de datos.','Puede dejar el tutor sin asignar: IdTutor es opcional.'),('Guarda el formulario completo de EntradaDoc.','La operación se sujeta a las validaciones del registro o de la edición, incluida la regla de secretaría al editar.'),('Se conserva la referencia IdTutor en la solicitud y se muestra en su consulta.','No se completa automáticamente FechaAsignacionTutor en el código observado.')],
41:[('El usuario abre Revisión de solicitudes.','Debe superar autorización y permiso REVSOL.'),('Se obtiene facultad del grupo y conjunto de estados configurados.','Grupo sin facultad: no filtrar por facultad. Estados vacíos: no filtrar por estado.'),('Se consultan solicitudes activas con datos de alumno, carrera, facultad, tutor y estado.','Si la consulta no devuelve filas, se informa que no existen solicitudes registradas.'),('Se ordena por fecha de solicitud descendente y se presenta el listado.','El listado no ofrece un selector de estado; el control de estados es configuración del grupo.')],
42:[('La aplicación identifica al usuario de la sesión y consulta su grupo.','El ámbito no se elige manualmente en el formulario de revisión.'),('Si el grupo tiene facultad, restringe solicitudes por facultad de la carrera del alumno.','Sin facultad del grupo, se mantiene el ámbito de todas las facultades.'),('Carga el selector de carreras del mismo ámbito y muestra la facultad del usuario.','Un filtro de carrera no debe ampliar el ámbito determinado por el grupo.'),('Al abrir detalle o archivo se aplica la comprobación de acceso a la solicitud.','Si la solicitud no satisface los criterios de acceso, se devuelve Forbid.')],
43:[('El usuario selecciona una carrera y pulsa Filtrar en revisión.','La opción Todas omite el criterio idCarrera y conserva los demás controles.'),('La aplicación combina idCarrera con facultad y estados cuando corresponde.','Seleccionar una carrera ajena al ámbito no genera un permiso para ver sus solicitudes.'),('La consulta devuelve solicitudes activas y la interfaz presenta sus datos.','Sin resultados se muestra No existen solicitudes registradas.'),('Limpiar regresa a la consulta sin selección de carrera.','La facultad y estados configurados del grupo continúan aplicándose.')],
44:[('El usuario elige el enlace de detalle desde una solicitud.','Se requiere acceso a REVSOL.'),('PuedeAccederSolicitud comprueba facultad y estados de la cuenta.','Si no se cumple el ámbito de consulta, devuelve Forbid.'),('Se recuperan alumno, carrera, tutor, estado, adjuntos e historial.','Si la recuperación no obtiene la solicitud, la acción devuelve NotFound.'),('Se construyen los movimientos permitidos para carrera y estado actual.','Grupo sin transiciones: presentar detalle sin acciones de movimiento disponibles.'),('La vista muestra información y permite consultar documentos, historial y acciones.','La opción de edición se habilita cuando UsuarioEsSecretaria devuelve verdadero.')],
45:[('El operador consulta los requisitos activos al seleccionar una carrera.','El conjunto de documentos procede de la configuración vigente de esa carrera.'),('Elige un archivo para cada tipo documental y envía el formulario.','Un archivo obligatorio ausente impide registrar la solicitud o editar si tampoco hay archivo vigente.'),('Valida extensiones activas y límite de 20 MB por archivo.','Extensión no admitida o archivo demasiado grande: agregar error y no confirmar.'),('Copia bytes a memoria y crea SOLICITUD_DOCUMENTO con sus metadatos.','Una comprobación de extensión no implica inspección del contenido ni análisis antivirus.'),('Guarda adjuntos junto con el trámite dentro de la operación de recepción o edición.','No se implementa una carga aislada fuera de los formularios de EntradaDoc.')],
46:[('El usuario solicita un archivo mediante su IdSolicitudDocumento.','Documento inexistente o inactivo: NotFound.'),('La aplicación verifica acceso a la solicitud vinculada.','Sin acceso: Forbid.'),('Si el registro tiene contenido binario, devuelve los bytes con el MIME y disposición inline.','MIME vacío: utilizar application/octet-stream.'),('Si no hay bytes, verifica si existe una ruta anterior distinta de BD.','Con ruta válida redirige; sin bytes ni ruta utilizable devuelve NotFound.')],
47:[('El revisor abre el detalle autorizado y lee la información presentada.','No se presupone un rol fijo de decano para todos los grupos revisores.'),('Consulta documentos activos e historial del expediente.','Abrir un documento usa el control de acceso del trámite.'),('Evalúa las acciones disponibles para la carrera y el estado actual.','Sin movimientos autorizados, la revisión se limita a consulta.'),('Si corresponde avanzar, elige una transición y completa sus requisitos.','La revisión no guarda por sí sola un dictamen separado en REVISION_DECANO.'),('Confirma el movimiento mediante CambiarEstado.','El comentario se registra con el movimiento, no con una operación autónoma de revisión.')],
48:[('El revisor elige una acción de movimiento en el detalle.','No existe una acción de comentario independiente en el controlador inspeccionado.'),('Escribe la observación en Comentario del formulario.','Si la transición exige comentario y está vacío, se rechaza el movimiento.'),('La aplicación valida transición y demás requisitos.','La existencia de un comentario no compensa falta de permiso o de fecha obligatoria.'),('Se crea un historial con Observacion igual al comentario enviado y se guarda con el estado.','El texto queda ligado al movimiento y a su usuario; no se verificó edición posterior de comentarios.')],
49:[('Se recibe el formulario con solicitud, transición, destino, comentario y fecha cuando corresponde.','Destino no positivo: informar que no existe un siguiente paso configurado.'),('Se recupera la solicitud y se comprueba PuedeAccederSolicitud.','Solicitud inexistente: NotFound; fuera del ámbito: Forbid.'),('Se busca transición activa para carrera y estado de origen y se verifica el grupo.','Transición ausente o sin permiso: informar el error y no ejecutar.'),('Se compara el destino solicitado con el destino configurado.','Destino distinto: rechazar porque solo se admiten movimientos configurados para la carrera.'),('Se comprueban comentario y fecha de presentación según los indicadores.','Requisito incompleto: informar y volver al detalle sin cambiar el estado.'),('Se cambia el estado y la fecha exigida, y se agrega historial con usuario, acción y estados.','No se observa resolución explícita de concurrencia mediante token; dos movimientos simultáneos requieren validación adicional.'),('SaveChangesAsync persiste el movimiento y redirige al listado.','La confirmación muestra el número de la solicitud actualizada.')],
50:[('El usuario abre el detalle de la solicitud autorizada.','El historial se consulta como parte de Detalle, no en un mantenimiento separado.'),('La aplicación recupera las entradas de HISTORIAL_SOLICITUD relacionadas.','La ausencia de entradas no implica generar movimientos ficticios.'),('Ordena por fecha descendente y muestra acción, estados, observación, fecha e IdUsuario.','Los estados históricos son textos; un cambio posterior de nombre del catálogo no los reescribe.'),('El usuario consulta el recorrido administrativo del trámite.','La consulta no modifica el estado ni ofrece eliminación del historial.')],
51:[('El administrador ejecuta SincronizarPantallas desde Accesos por grupo.','Requiere acceso a ACCESO y una petición con el token antifalsificación esperado.'),('La aplicación busca el módulo con CodigoModulo 01.','Si no existe, crea Sistema y guarda para obtener su identificador.'),('Recorre 17 formas conocidas y comprueba existencia por módulo y NomForma.','Una forma existente se omite; no se duplica.'),('Agrega las formas faltantes y guarda el catálogo.','La operación no selecciona las pantallas para ningún grupo.'),('Informa Pantallas sincronizadas correctamente y vuelve a Index.','Las autorizaciones se completan posteriormente mediante Asignar.')],
52:[('Secretaría abre la edición de una solicitud activa.','Se vuelve a comprobar el grupo y los identificadores de la solicitud.'),('Selecciona un archivo nuevo para un tipo documental y envía el formulario.','Si no elige reemplazo, se conserva el archivo actual.'),('Se verifican extensión, tamaño y requisitos obligatorios vigentes.','Una carga inválida devuelve errores sin confirmar la edición.'),('GuardarDocumentos busca los anteriores activos de la solicitud y del mismo tipo.','No desactiva documentos de otros tipos o de otra solicitud.'),('Marca anteriores con Activo N y agrega el nuevo contenido activo.','Los registros anteriores quedan almacenados, pero el detalle solo muestra activos.'),('Se guarda la edición y EDICION_SECRETARIA dentro de una transacción.','No se verificó restauración de un archivo anterior desde la interfaz.')],
53:[('El usuario abre la baja del mantenimiento permitido y revisa el registro.','La regla de autorización pertenece a la pantalla correspondiente.'),('Confirma la operación de Delete del catálogo.','Cancelar regresa sin ejecutar la eliminación o inactivación.'),('El controlador aplica baja lógica o intenta eliminación física según su implementación.','No se generaliza una política única: Tutor marca N, mientras Alumno intenta Remove.'),('Se guarda y regresa al listado del mantenimiento.','Cuando el controlador captura un conflicto de relaciones, informa que no se puede eliminar el registro relacionado.')]
}
FLOWS[15]=[
    ('El usuario abre Módulos y consulta los registros existentes.','Sin acceso a MODULO, el filtro impide entrar al mantenimiento.'),
    ('Para crear, completa código y descripción y confirma el formulario.','Si el modelo no es válido, el controlador devuelve el formulario sin guardar.'),
    ('Para modificar, abre Edit del módulo y confirma los datos permitidos.','La operación utiliza el identificador del registro; no modifica las formas de otros módulos.'),
    ('Para eliminar, abre Delete y confirma la operación correspondiente.','Las referencias de FORMAS siguen sujetas a las restricciones de la base.'),
    ('Se persisten los cambios del mantenimiento y se regresa al listado.','Administrar un módulo no crea automáticamente un controlador ni movimientos del flujo de tesis.')]
FLOWS[16]=[
    ('El usuario abre Formularios y consulta las pantallas registradas.','Sin acceso a FORMA, el filtro impide entrar al mantenimiento.'),
    ('Para crear, selecciona módulo y completa nombre de forma y descripción.','Una forma registrada es un elemento del catálogo, no la implementación automática de una pantalla.'),
    ('Para modificar, abre Edit y confirma los datos del registro seleccionado.','Cambiar NOM_FORMA afecta a la correspondencia con el nombre utilizado por AccesoPantalla.'),
    ('Para eliminar, abre Delete y confirma la operación del controlador.','Las relaciones de permisos por grupo están sujetas a sus claves foráneas.'),
    ('Se guardan los cambios y se vuelve al listado de formularios.','Los permisos del grupo se administran en Asignar; registrar una forma no la concede a todos los usuarios.')]

def crud_flow(n,c):
    edit=n in [5,8,10,18,20,23,25,28,30,32,34,36]
    maint=n in [15,16]
    verb='Editar' if edit else 'Registrar'
    return [
        (f'El usuario abre la pantalla {c["screen"]} y selecciona el registro existente.' if edit else f'El usuario abre la pantalla {c["screen"]} y selecciona la opción de alta o mantenimiento.',
         'Debe estar autenticado y tener acceso por pantalla; ADMIN cuenta con la excepción del filtro.'),
        (f'El sistema presenta los datos de {c["fields"]}.',
         'Cuando hay relaciones, los selectores se cargan con los catálogos consultados por el controlador.'),
        (f'El usuario completa o modifica los datos y confirma {verb.lower()}.',
         'Si se abandona el formulario sin enviarlo, no se ejecuta el guardado.'),
        ('La aplicación valida el modelo recibido y prepara el registro para persistencia.',
         'Si ModelState no es válido, vuelve a mostrar el formulario con sus datos y los errores que correspondan.'),
        ((f'Se guarda la actualización de {c["table"]}.' if edit else f'Se incorpora el registro a {c["table"]} y se guardan los cambios.')+' Se redirige al listado.',
         'Las claves y referencias mantienen las restricciones del esquema. El mantenimiento no ejecuta movimientos de solicitudes ni genera historial de tesis.')]

# Funciones integradas de configuración, con su curso propio.
for n,base in [(6,5),(11,10),(21,20),(37,36),(32,31)]:
    if n not in FLOWS:
        c=cases[n]
        FLOWS[n]=[(step,'La operación se realiza dentro del mantenimiento indicado; conserva sus controles de acceso y validación.') for step in normal_steps(c)]

THREE={4,5,7,8,9,10,12,13,14,16,19,20,24,25,29,30,31,32,35,36,37,38,39,44,45,47,49,51,52}
assert len(THREE)==29
for n,c in cases.items():
    flows=FLOWS.get(n) or crud_flow(n,c)
    c['flows']=flows
    steps=normal_steps(c)
    title=f'6.3.{n} {c["title"]}'
    it=[heading('6.3 Descripciones de casos de uso',1)] if n==1 else []
    it += [heading(title)]
    for k,v in [('Identificador del Use Case ID',f'SGT - {n:03} {c["title"]}'),('Super Use Case','No aplica'),('Tipo de Caso de uso','Concreto; función integrada' if n in [6,11,13,14,21,26,37,40,42,45,47,48,50,52] else 'Concreto'),('Nivel del Caso de uso','Sistema'),('Actor o actores',c.get('Actor principal','Usuario autorizado')),('Breve Descripción',c.get('Descripción',c['title'])),('Precondición',c.get('Precondición','Sesión y permiso para la pantalla correspondiente.')),('Postcondición',c.get('Postcondición','Datos guardados o consulta completada.')),('Prioridad','Alta' if n in [1,2,3,12,13,14,21,31,35,38,39,41,44,45,46,49,50,52] else 'Media')]:
        it.append(label(k,v,indent=36,leading=25,after=4))
    # Campo de ficha en la primera página, como en el modelo de referencia.
    it.append(label('Entrada principal',c['fields'].capitalize()+'.',indent=36,leading=25,after=0))
    page(*it)
    ev=[['Curso Normal','Curso Alternativo']]
    for j,(normal,alt) in enumerate(flows,1): ev.append([f'{j}. {normal}',f'{j}.1 {alt}'])
    if n in THREE:
        cut=max(2,math.ceil(len(flows)/2))
        page(heading(title+' continuación'),para('Flujo de Eventos',bold=True,indent=36),table(ev[:cut+1],leading=24),
            label('Regla del proceso',NOTES[n][0],indent=36,leading=25))
        page(heading(title+' continuación'),table([ev[0]]+ev[cut+1:],leading=24),
            label('Datos y efectos',NOTES[n][1],indent=36,leading=25),
            label('Consideración funcional',NOTES[n][2],indent=36,leading=25),
            label('Referencia de implementación',f'{c["ctrl"]}Controller. {METHOD[n]}.',indent=36,leading=23),
            label('Asociaciones de inclusión','No se agregan relaciones UML por compartir una pantalla. Las funciones integradas se indican en la descripción.',indent=36,leading=23))
    else:
        page(heading(title+' continuación'),para('Flujo de Eventos',bold=True,indent=36),table(ev,leading=23),
             label('Regla del proceso',NOTES[n][0],indent=36,leading=23),
             label('Referencia de implementación',f'{c["ctrl"]}Controller. {METHOD[n]}.',indent=36,leading=23))
assert len(PAGES)==144, len(PAGES)

# 6.4 Secuencias con participantes conceptuales equivalentes a los del ejemplo.
SEQS=[1,3,2,4,6,9,12,13,14,19,24,31,35,38,39,26,43,46,47,48,49,50]
SEQDATA={
1:('Enviar usuario y contraseña','Buscar cuenta persona y grupo','Cuenta y referencias','Crear identidad y cookie','JSON con destino Bienvenido','Credenciales incorrectas o error de consulta'),
3:('Solicitar cierre de sesión',None,None,'SignOutAsync del esquema cookie','Redirigir a Login Index','No se modifica la cuenta ni el trámite'),
2:('Enviar usuario contraseña y confirmación','Buscar persona y usuario','Persona y cuenta','Actualizar hash o crear cuenta USER','Confirmar actualización','Contraseña vacía distinta o persona ausente'),
4:('Enviar formulario de usuario','Consultar persona y grupo','Referencias de la cuenta','Agregar usuario con hash','Redirigir al listado','Modelo o credencial incompletos'),
6:('Confirmar grupo en la edición','Consultar cuenta existente','Usuario y hash actual','Guardar IdGrupo de la cuenta','Redirigir al listado','Usuario inexistente o modelo inválido'),
9:('Enviar nuevo grupo','Consultar facultades del catálogo','Facultades para selección','Agregar grupo de usuarios','Redirigir al listado','Modelo no válido'),
12:('Confirmar formas del grupo','Cargar grupo y relaciones','Formas actuales','Reemplazar relaciones de formas','Confirmar asignación','Grupo inexistente'),
13:('Confirmar estados visibles','Cargar grupo y estados','Estados actuales','Reemplazar estados del grupo','Confirmar asignación','Sin estados no se agrega filtro de estado'),
14:('Confirmar transiciones autorizadas','Cargar grupo y transiciones','Transiciones actuales','Reemplazar movimientos del grupo','Confirmar asignación','Lista vacía significa sin movimientos'),
19:('Enviar nueva carrera','Consultar facultades y estados','Catálogos activos','Agregar carrera con referencias','Redirigir al listado','ModelState inválido'),
24:('Enviar datos del alumno','Consultar carreras','Carreras del selector','Agregar alumno','Redirigir al listado','ModelState inválido o restricción de base'),
31:('Enviar selección de documentos','Cargar carrera y requisitos','Relaciones actuales','Desactivar actuales y reactivar seleccionadas','Confirmar requisitos','Carrera inexistente'),
35:('Enviar transición de carrera','Consultar carreras y estados','Referencias de origen y destino','Agregar transición normalizada','Redirigir al listado','ModelState inválido'),
38:('Enviar datos y archivos','Cargar requisitos extensiones alumno y estado','Configuración vigente','Transacción alumno solicitud archivos historial','Confirmar número de solicitud','Datos o adjuntos inválidos'),
39:('Enviar edición y reemplazos','Consultar grupo solicitud y requisitos','Solicitud activa y archivos actuales','Transacción edición reemplazos e historial','Confirmar y abrir detalle','Sin secretaría o validación rechazada'),
26:('Buscar por documento','Buscar alumno activo por documento','Datos del alumno o ausencia',None,'JSON encontrado y datos','Documento vacío o alumno ausente'),
43:('Elegir carrera y filtrar','Consultar ámbito estados y solicitudes','Solicitudes autorizadas',None,'Presentar listado','Sin filas mostrar mensaje de ausencia'),
46:('Solicitar documento','Buscar adjunto y comprobar solicitud','Documento y autorización',None,'Devolver contenido inline o ruta anterior','Adjunto ausente o acceso denegado'),
47:('Abrir detalle para revisión','Consultar solicitud archivos historial y flujo','Datos y movimientos disponibles',None,'Presentar revisión y acciones','Sin acceso o sin transiciones disponibles'),
48:('Confirmar movimiento con comentario','Consultar transición y grupo','Reglas y autorización','Guardar comentario con estado e historial','Confirmar movimiento','Comentario obligatorio vacío'),
49:('Enviar transición y requisitos','Consultar solicitud origen transición y permiso','Datos actuales del movimiento','Actualizar estado fecha e historial','Confirmar y volver al listado','Origen destino permiso o requisito inválidos'),
50:('Abrir historial desde detalle','Consultar solicitud y movimientos','Historial de la solicitud',None,'Presentar movimientos por fecha descendente','Sin acceso a la solicitud')
}
def sequence(n):
    d=Drawing(451,520); xs=[40,223,411]
    if n==3:
        for x,name in [(65,'Usuario'),(315,'LoginController')]:
            box(d,x-55,459,110,40,name,size=10);line(d,x,459,x,95,True)
        arrow(d,65,410,315,410,label='Solicitar LogOut',size=10)
        line(d,315,340,365,340);line(d,365,340,365,305);arrow(d,365,305,315,305)
        words(d,225,360,'SignOutAsync del esquema de cookies',360,10)
        arrow(d,315,220,65,220,True,label='Redirigir a Login Index',size=10)
        words(d,225,140,'El cierre no requiere modificar la base de datos.',380,10)
        return d
    names=['Usuario',cases[n]['ctrl']+'Controller','Base de datos']
    for x,name in zip(xs,names):
        box(d,x-39,464,78,41,name,size=8)
        line(d,x,464,x,25,True)
    req,query,ret,save,response,invalid=SEQDATA[n]
    arrow(d,xs[0],440,xs[1],440,label=req)
    s(d,223,409,'Autorización y validación aplicables',8)
    if query:
        arrow(d,xs[1],382,xs[2],382,label=query)
        arrow(d,xs[2],340,xs[1],340,True,label=ret)
    d.add(Rect(7,43,437,260,fillColor=None,strokeWidth=.7))
    s(d,21,289,'alt',9,True)
    s(d,47,269,'[operación válida]',8,False,'start')
    if n==1:
        line(d,223,232,269,232);line(d,269,232,269,197);arrow(d,269,197,223,197)
        words(d,122,219,'Crear identidad y cookie en la aplicación',160,8)
    elif save:
        arrow(d,xs[1],232,xs[2],232,label=save)
        arrow(d,xs[2],191,xs[1],191,True,label='Guardado completado')
    else:
        s(d,223,220,'Sin escritura de datos del trámite',8)
    arrow(d,xs[1],154,xs[0],154,True,label=response)
    line(d,7,127,444,127,True)
    s(d,47,109,'[alternativa o rechazo]',8,False,'start')
    arrow(d,xs[1],72,xs[0],72,True,label=invalid)
    return d
for i,n in enumerate(SEQS,1):
    it=[heading('6.4 Diagrama de secuencia',1)] if i==1 else []
    it += [heading(f'6.4.{i} {cases[n]["title"]}'),fig(sequence(n),f'sec_{i}',510),
        label('Caso relacionado',f'SGT - {n:03}.',indent=36,leading=20,size=11),
        para('El controlador representa las validaciones y el acceso mediante UAADbContext. El diagrama resume el recorrido observado; la alternativa no confirma una modificación rechazada.',indent=36,leading=21,size=11),
        label('Referencia',f'{cases[n]["ctrl"]}Controller. {METHOD[n]}.',indent=36,leading=20,size=11)]
    page(*it)
assert len(PAGES)==166

def state_diagram(kind):
    d=Drawing(451,260)
    if kind=='sesion':
        box(d,18,105,120,50,'Sin sesión',size=10);box(d,286,105,145,50,'Sesión autenticada',size=10)
        arrow(d,138,140,286,140,label='Credenciales válidas'); arrow(d,286,115,138,115,label='LogOut',size=9)
        s(d,224,57,'La actualización de contraseña es una operación',9);s(d,224,42,'y no un estado administrativo de la solicitud.',9)
    elif kind=='solicitud':
        d.add(Circle(25,167,5,fillColor=colors.black));box(d,74,144,126,48,'Estado inicial configurado',size=10)
        box(d,282,144,146,48,'Estado destino configurado',size=10)
        arrow(d,30,167,74,167);arrow(d,200,167,282,167,label='Transición autorizada',size=8)
        words(d,224,95,'[carrera y origen actuales, transición activa, grupo autorizado, comentario y fecha cuando se exigen]',385,10)
        words(d,224,43,'Los nombres proceden de la configuración. No se impone un estado final universal ni se dibuja una devolución inexistente.',400,9)
    elif kind=='archivo':
        box(d,10,145,120,48,'Archivo seleccionado',size=9);box(d,320,145,120,48,'Documento activo',size=9)
        box(d,165,145,120,48,'Validación de carga',size=9)
        arrow(d,130,169,165,169);arrow(d,285,169,320,169)
        box(d,165,36,120,48,'Carga rechazada',size=9);arrow(d,225,145,225,84,label='Regla incumplida',size=8)
        words(d,225,221,'Extensión activa, hasta 20 MB y obligatoriedad según carrera.',420,10)
    else:
        box(d,25,145,160,48,'Archivo anterior activo',size=10);box(d,270,145,160,48,'Archivo anterior inactivo',size=10)
        arrow(d,185,169,270,169,label='Reemplazo válido',size=8)
        box(d,270,48,160,48,'Nuevo archivo activo',size=10);arrow(d,350,145,350,96)
        words(d,225,221,'Reemplazo dentro de Edit de secretaría y su transacción.',420,10)
        words(d,225,24,'Activo S o nulo se consulta; Activo N queda fuera del detalle.',420,9)
    return d
page(heading('6.5 Diagrama de Estados',1),heading('6.5.1 Sesión de usuario'),fig(state_diagram('sesion'),'estado_sesion',250),heading('6.5.2 Solicitud con flujo configurable'),fig(state_diagram('solicitud'),'estado_solicitud',250),para('Los estados de sesión son lógicos. Los estados del trámite se almacenan en ESTADO_SOLICITUD y se relacionan mediante CARRERA_FLUJO_TRANSICION.',indent=36,leading=20,size=11))
page(heading('6.5.3 Carga de documentos'),fig(state_diagram('archivo'),'estado_carga',250),heading('6.5.4 Reemplazo de documentos'),fig(state_diagram('reemplazo'),'estado_reemplazo',250),para('La carga usa estados de procesamiento conceptual; el reemplazo muestra el indicador Activo realmente almacenado en SOLICITUD_DOCUMENTO. No se modela restauración de versiones.',indent=36,leading=20,size=11))

# 6.6 Modelo físico con todas las tablas y con claves del esquema real.
def er(names,overview=False):
    d=Drawing(451,590)
    cols=3 if overview else 2; rows=math.ceil(len(names)/cols); gx=147 if overview else 230
    bw=136 if overview else 213; rh=530/max(rows,1)
    positions={}; rowheights=[]
    for start in range(0,len(names),cols):
        rowheights.append(max(52 if overview else 34+len(schema[n])*11 for n in names[start:start+cols]))
    gap=min(42,(530-sum(rowheights))/max(1,rows-1))
    assert gap>=12,(names,gap)
    top=553
    for row,start in enumerate(range(0,len(names),cols)):
        for col,name in enumerate(names[start:start+cols]):
            h=52 if overview else 34+len(schema[name])*11
            positions[name]=(col*gx+2,top-h,bw,h)
        top-=rowheights[row]+gap
    # Connecteurs orthogonaux derrière les entités, avec identification explicite des FK.
    for index,(a,f,b,pk) in enumerate(fks):
        if a not in positions or b not in positions: continue
        ax,ay,aw,ah=positions[a]; bx,by,bw2,bh=positions[b]
        # En detalle las relaciones parten de la fila FK y llegan a la fila PK.
        fa=next(j for j,v in enumerate(schema[a]) if v[0]==f)
        fb=next(j for j,v in enumerate(schema[b]) if v[0]==pk)
        head_a=23 if len(a)>25 or (a.startswith('GRUPOS_') and len(a)>24) else 18
        head_b=23 if len(b)>25 or (b.startswith('GRUPOS_') and len(b)>24) else 18
        ya=ay+ah/2 if overview else ay+ah-head_a-8-fa*11
        yb=by+bh/2 if overview else by+bh-head_b-8-fb*11
        if ax==bx:
            track=ax+aw+3+(index%3)*2
            line(d,ax+aw,ya,track,ya,stroke=.4)
            line(d,track,ya,track,yb,stroke=.4)
            line(d,track,yb,bx+bw2,yb,stroke=.4)
        else:
            start=(ax+aw if ax<bx else ax,ya); end=(bx if ax<bx else bx+bw2,yb)
            mid=(start[0]+end[0])/2
            line(d,*start,mid,start[1],stroke=.4);line(d,mid,start[1],mid,end[1],stroke=.4);line(d,mid,end[1],*end,stroke=.4)
    for name,(x,y,w,h) in positions.items():
        d.add(Rect(x,y,w,h,strokeColor=colors.black,fillColor=colors.white,strokeWidth=.65))
        short=name.replace('CARRERA_','CARRERA\n',1) if len(name)>25 else name.replace('GRUPOS_','GRUPOS\n',1) if len(name)>24 else name
        fs=6.4 if overview else 8
        words(d,x+w/2,y+h-11,short,w-5,fs,True,leading=8)
        headh=23 if '\n' in short else 18
        line(d,x,y+h-headh,x+w,y+h-headh,stroke=.5)
        attrs=[a for a in schema[name] if 'PK' in a[2]] if overview else schema[name]
        for j,(field,typ,key) in enumerate(attrs):
            ty=y+h-headh-11-j*11
            lab=f'{key or "  "} {field}'
            # Types gardés dans les vues détaillées lorsque la ligne le permet.
            typ=typ.replace('TIMESTAMP WITHOUT TIME ZONE','timestamp').replace('CHARACTER VARYING','varchar')
            if not overview and pdfmetrics.stringWidth(lab+' : '+typ,'Helvetica',6.8)<w-8: lab+=' : '+typ
            s(d,x+4,ty,lab,6 if overview else 6.8,False,'start')
    s(d,225,10,'PK clave primaria   FK clave foránea   Relaciones N a 1 definidas por FK',8)
    return d
er_sections=[('Vista general',list(schema),True),('Sección I Usuarios y autorizaciones',['PERSONAS','USUARIOS','GRUPOS_USUARIOS','FORMAS','MODULOS','ACCESOS_GRUPOS','GRUPOS_ESTADOS_SOLICITUD','GRUPOS_FLUJO_TRANSICION'],False),('Sección II Organización académica',['FACULTAD','CARRERA','ALUMNO','TUTOR','ESTADO_SOLICITUD'],False),('Sección III Documentos y requisitos',['TIPO_DOCUMENTO','TIPO_EXTENSION','CARRERA_DOCUMENTO_REQUERIDO','SOLICITUD_DOCUMENTO'],False),('Sección IV Solicitudes flujo e historial',['SOLICITUD_TESIS','CARRERA_FLUJO_TRANSICION','ESTADO_SOLICITUD','HISTORIAL_SOLICITUD','REVISION_DECANO'],False)]
for i,(title,names,overview) in enumerate(er_sections,1):
    it=[heading('6.6 Diagrama Entidad Relación',1)] if i==1 else []
    it += [heading(f'6.6.{i} {title}'),fig(er(names,overview),f'er_{i}',550),
        para('Fuente: UAADbContext y script 20260903_crear_bd_postgresql.sql. Las columnas y claves corresponden al esquema incluido en el proyecto. El diagrama de detalle complementa la vista general.',indent=36,leading=19,size=10)]
    if i==5: it.append(para('REVISION_DECANO está presente en el esquema; no se verificó una acción independiente que guarde dictámenes desde RevisionSolicitudController.',indent=36,leading=19,size=10))
    page(*it)

# 6.7 Componentes lógicos, sin atribuir servicios externos por la sola presencia de paquetes.
COMPONENTS=[
('Diagrama de componente general',[('Navegador web','HTML CSS JavaScript'),('Vistas Razor','Interfaz y formularios'),('Controladores MVC','Validación y coordinación'),('Autenticación y filtro','Cookies y AccesoPantalla'),('UAADbContext','Entity Framework Core 6'),('Base de datos','PostgreSQL o SQL Server')],[(0,1,'HTTP / HTTPS'),(1,2,'Acciones MVC'),(2,3,'Autorización'),(2,4,'Consultas y cambios'),(4,5,'Proveedor configurado')]),
('Recepción y edición de solicitudes',[('EntradaDoc vistas','Registro y edición'),('EntradaDocController','Registrar Edit búsqueda'),('Catálogos académicos','Alumno carrera tutor'),('Requisitos documentales','CarreraDocumentoRequerido'),('Persistencia documental','SolicitudDocumento'),('Persistencia del trámite','SolicitudTesi e Historial')],[(0,1,'Formulario y adjuntos'),(1,2,'Consultar o actualizar'),(1,3,'Obtener requisitos'),(1,4,'Guardar bytes'),(1,5,'Transacción de recepción')]),
('Revisión y movimientos del trámite',[('Revisión vistas','Listado y detalle'),('RevisionSolicitudController','Detalle Archivo CambiarEstado'),('Ámbito del grupo','Facultad y estados visibles'),('Flujo por carrera','Origen destino y requisitos'),('Permisos de transición','GruposFlujoTransicion'),('Solicitud e historial','Estado fecha y observación')],[(0,1,'Consulta o movimiento'),(1,2,'PuedeAccederSolicitud'),(1,3,'ObtenerTransicion'),(1,4,'Validar grupo'),(1,5,'SaveChangesAsync')]),
('Seguridad y administración',[('LoginController','Login LogOut ActualizarPassword'),('Autenticación cookies','Identidad y claims'),('AccesoPantallaFilter','Forma permitida al grupo'),('AccesosGrupoController','Asignar y SincronizarPantallas'),('Catálogos de seguridad','Usuario Persona Grupo Forma'),('Relaciones de permisos','Formas estados transiciones')],[(0,1,'Crear o terminar identidad'),(1,2,'Claims de sesión'),(2,4,'Consultar formas del grupo'),(3,4,'Mantener catálogo'),(3,5,'Reemplazar selección')]),
('Acceso a datos y almacenamiento',[('Controladores del sistema','Operaciones MVC'),('Modelos de dominio','Entidades y relaciones'),('UAADbContext','OnModelCreating'),('Npgsql EF Core','Proveedor PostgreSQL'),('EF Core SQL Server','Proveedor alternativo'),('Base relacional','Tablas y binarios de adjuntos')],[(0,2,'Inyección y consultas'),(2,1,'Mapeo'),(2,3,'Selección PostgreSql'),(2,4,'Otra configuración'),(3,5,'SQL PostgreSQL'),(4,5,'SQL Server')])]
def components(nodes,edges):
    d=Drawing(451,440); pos=[]
    for i in range(len(nodes)):
        col=i%2; row=i//2; pos.append((8+240*col,335-135*row,195,82))
    for ni,(a,b,t) in enumerate(edges,1):
        ax,ay,aw,ah=pos[a];bx,by,bw,bh=pos[b]
        if ax==bx: arrow(d,ax+aw/2,ay,bx+bw/2,by+bh,label=str(ni),size=9)
        else:
            x1=ax+aw if ax<bx else ax; x2=bx if ax<bx else bx+bw
            yy1=ay+ah/2;yy2=by+bh/2
            # Libellés sur une ligne du connecteur pour éviter le texte dans les boîtes.
            line(d,x1,yy1,(x1+x2)/2,yy1);arrow(d,(x1+x2)/2,yy1,x2,yy2)
            words(d,225,(yy1+yy2)/2+9,str(ni),30,9)
    for (title,detail),(x,y,w,h) in zip(nodes,pos):
        box(d,x,y,w,h,title,[detail],10,stereo='«component»')
    s(d,225,17,'Los números identifican las dependencias descritas debajo.',9)
    return d
for i,(title,nodes,edges) in enumerate(COMPONENTS,1):
    it=[heading('6.7 Diagrama de Componentes',1)] if i==1 else []
    it += [heading(f'6.7.{i} {title}'),fig(components(nodes,edges),f'composants_{i}',420)]
    for j,(a,b,t) in enumerate(edges,1):
        it.append(para(f'{j}. {t}.',indent=36,leading=19,size=11,after=0))
    it.append(para('Las dependencias representan intercambios lógicos dentro de la aplicación MVC y su persistencia.',indent=36,leading=20,size=11))
    if i==5: it.append(para('Program.cs selecciona un solo proveedor según DatabaseProvider; las dos bases son alternativas de configuración.',indent=36,leading=20,size=11))
    page(*it)

def deployment():
    d=Drawing(451,500)
    box(d,80,365,292,94,'Equipo cliente',['Navegador web compatible','Interfaz HTML CSS JavaScript'],11,stereo='«device»')
    box(d,48,175,355,116,'Servidor de aplicación',['Entorno .NET 6 y ASP.NET Core MVC','Vistas Razor controladores y UAADbContext','Autenticación por cookies'],11,stereo='«executionEnvironment»')
    box(d,80,11,292,90,'Servidor de base de datos',['PostgreSQL con Npgsql o SQL Server','Tablas del sistema y adjuntos binarios'],11,stereo='«executionEnvironment»')
    arrow(d,225,365,225,291,label='HTTP / HTTPS',size=10)
    arrow(d,225,175,225,101,label='Conexión del proveedor configurado',size=9)
    return d
page(heading('6.8 Diagrama de despliegue',1),fig(deployment(),'despliegue',490),
     para('Topología lógica compatible con el código del proyecto. El navegador consume la aplicación web y el servidor utiliza el proveedor de base de datos configurado. La aplicación contempla redirección a HTTPS.',indent=36,leading=23,size=11),
     para('No se dispone de evidencia de un despliegue productivo concreto. Por ese motivo no se asignan direcciones IP, dominios, proveedor de hosting ni contenedores. Los nodos de aplicación y base pueden alojarse juntos o en equipos distintos.',indent=36,leading=23,size=11))
assert len(PAGES)==179,len(PAGES)

def pst(item,tablecell=False):
    return ParagraphStyle('body',fontName='TNRB' if item.get('bold') else 'TNR',fontSize=item.get('size',12),leading=item.get('leading',26),textColor=colors.black,spaceAfter=0,splitLongWords=True)
def flowable(item,width=CW):
    if item['type']=='text':
        return Paragraph(item['text'],pst(item)),width-item.get('indent',0)
    rows=[[Paragraph(html.escape(c).replace('\n','<br/>'),ParagraphStyle('cell',fontName='TNRB' if i==0 else 'TNR',fontSize=item['size'],leading=item['leading'])) for c in row] for i,row in enumerate(item['rows'])]
    t=Table(rows,colWidths=item['widths'],hAlign='LEFT')
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,colors.black),('VALIGN',(0,0),(-1,-1),'TOP'),('ALIGN',(0,0),(-1,0),'CENTER'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    return t,width

# Control previo de altura; no se permite desbordamiento ni reducción silenciosa.
heights=[]
for idx,items in enumerate(PAGES):
    total=0
    for item in items:
        if item['type']=='figure': hh=item['height']+8
        else:
            f,ww=flowable(item); _,hh=f.wrap(ww,10000); hh+=item.get('after',10 if item['type']=='table' else 0)
        total+=hh
    heights.append(total)
    if total>H-144: print('OVERFLOW',idx+25,round(total,1),items[0].get('text',''))
if max(heights)>H-144: raise RuntimeError('Ajustar las páginas desbordadas antes de generar.')

pdf=OUT/'Capitulo_6_Gestion_Tesis.pdf'
cv=canvas.Canvas(str(pdf),pagesize=(W,H))
cv.setTitle('Análisis y diseño del Sistema de Gestión de Tesis')
for idx,items in enumerate(PAGES):
    number=idx+25; cv.setFont('TNR',12);cv.drawRightString(W-72,H-46.5,str(number)); y=H-72
    for item in items:
        if item['type']=='text' and item.get('bold') and re.match(r'6\.\d(?:\.\d+)? ',item['text']) and 'continuación' not in item['text']:
            key=f'outline_{idx}_{item["text"][:10]}'
            cv.bookmarkPage(key);cv.addOutlineEntry(html.unescape(item['text']),key,0 if re.match(r'6\.\d ',item['text']) else 1,closed=False)
    for item in items:
        if item['type']=='figure':
            dr=item['drawing']; scale=min(CW/dr.width,item['height']/dr.height)
            cv.saveState();cv.translate(72+(CW-dr.width*scale)/2,y-dr.height*scale);cv.scale(scale,scale);renderPDF.draw(dr,cv,0,0);cv.restoreState();y-=item['height']+8
        else:
            f,ww=flowable(item);fw,hh=f.wrap(ww,10000);f.drawOn(cv,72+item.get('indent',0),y-hh);y-=hh+item.get('after',10 if item['type']=='table' else 0)
    cv.showPage()
cv.save()
from pypdf import PdfReader, PdfWriter
reader=PdfReader(pdf);writer=PdfWriter();writer.clone_document_from_reader(reader)
writer.set_page_label(0,178,style='/D',start=25)
with (QA/'pdf_etiquetas.pdf').open('wb') as stream:writer.write(stream)
pdf.write_bytes((QA/'pdf_etiquetas.pdf').read_bytes())

# Versión editable: todos los textos y cursos de eventos son párrafos y tablas nativos.
doc=Document();sec=doc.sections[0]
sec.page_width=Pt(W);sec.page_height=Pt(H)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Pt(72)
sec.header_distance=Pt(35)
pg=OxmlElement('w:pgNumType');pg.set(qn('w:start'),'25');sec._sectPr.append(pg)
st=doc.styles['Normal'];st.font.name='Times New Roman';st.font.size=Pt(12)
st.paragraph_format.line_spacing=Pt(26);st.paragraph_format.space_after=Pt(0)
for nm in ['Title','Heading 1','Heading 2','Heading 3']:
    doc.styles[nm].font.name='Times New Roman';doc.styles[nm].font.size=Pt(12)
    doc.styles[nm].font.color.rgb=__import__('docx').shared.RGBColor(0,0,0)
hp=sec.header.paragraphs[0];hp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
hp.paragraph_format.line_spacing=Pt(12)
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');hp._p.append(fld)
def runtext(p,t,bold=False,size=12):
    for chunk in re.split(r'(<b>.*?</b>)',t):
        if not chunk: continue
        isbold=chunk.startswith('<b>');content=re.sub('</?b>','',chunk)
        r=p.add_run(html.unescape(content));r.bold=bold or isbold;r.font.size=Pt(size)
def no_split(row):
    x=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(x)
for pi,items in enumerate(PAGES):
    # Page break before the first paragraph avoids a spare paragraph after every table.
    first=True
    for item in items:
        typ=item['type']
        if typ=='text':
            p=doc.add_paragraph();pf=p.paragraph_format
            if first and pi:pf.page_break_before=True
            pf.left_indent=Pt(item.get('indent',0));pf.line_spacing=Pt(item.get('leading',26));pf.space_after=Pt(item.get('after',5));pf.widow_control=False
            if item.get('bold') and re.match(r'6\.\d(?:\.\d+)? ',item['text']):
                lvl=OxmlElement('w:outlineLvl');lvl.set(qn('w:val'),'0' if re.match(r'6\.\d ',item['text']) else '1');p._p.get_or_add_pPr().append(lvl)
            runtext(p,item['text'],item.get('bold',False),item.get('size',12))
        elif typ=='figure':
            p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(8)
            dr=item['drawing'];scale=min(CW/dr.width,item['height']/dr.height)
            p.add_run().add_picture(item['image'],width=Pt(dr.width*scale),height=Pt(dr.height*scale))
        else:
            t=doc.add_table(rows=0,cols=2);t.autofit=False
            for col,ww in zip(t.columns,item['widths']):col.width=Pt(ww)
            for ri,vals in enumerate(item['rows']):
                row=t.add_row();no_split(row)
                for cell,ww,val in zip(row.cells,item['widths'],vals):
                    cell.width=Pt(ww);pr=cell._tc.get_or_add_tcPr()
                    mar=OxmlElement('w:tcMar')
                    for side,value in [('top',140),('bottom',140),('left',120),('right',120)]:
                        el=OxmlElement('w:'+side);el.set(qn('w:w'),str(value));el.set(qn('w:type'),'dxa');mar.append(el)
                    pr.append(mar);borders=OxmlElement('w:tcBorders')
                    for edge in ['top','bottom','left','right']:
                        e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'000000');borders.append(e)
                    pr.append(borders)
                    p=cell.paragraphs[0];p.paragraph_format.line_spacing=Pt(item['leading']);p.paragraph_format.space_after=Pt(0);p.paragraph_format.widow_control=False
                    if ri==0:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                    runtext(p,html.escape(val),ri==0,item['size'])
            # No repetition necessary: the table is entirely on the planned page.
            p=doc.add_paragraph();p.paragraph_format.line_spacing=Pt(1);p.paragraph_format.space_after=Pt(9);p.paragraph_format.space_before=Pt(0);p.add_run().font.size=Pt(1)
        first=False
docx=OUT/'Capitulo_6_Gestion_Tesis.docx';doc.save(docx)
(QA/'manifest.json').write_text(json.dumps({'pages':179,'numbering':[25,203],'case_ids':list(cases),'page_heights':heights,'sections':{'6.1':25,'6.2':28,'6.3':34,'6.4':169,'6.5':191,'6.6':193,'6.7':198,'6.8':203},'diagrams':43,'outputs':[str(docx),str(pdf)]},ensure_ascii=False,indent=2),encoding='utf-8')
print('GENERATED',docx,pdf,'pages',len(PAGES),'max height',max(heights))
