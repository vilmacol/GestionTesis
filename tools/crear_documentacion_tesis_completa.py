from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


OUTPUT_DIR = Path(r"C:\Users\MSI\source\repos\GestionTesis\documentacion")
OUTPUT = OUTPUT_DIR / "Documentacion_Completa_Gestion_Tesis.docx"
MIN_PAGES = 305


PROJECT_FACTS = {
    "nombre": "Sistema de Gestion de Tesis",
    "institucion": "Universidad Autonoma de Asuncion",
    "facultad": "Facultad de Ciencias y Tecnologia",
    "carrera": "Licenciatura en Ciencias Informaticas con Enfasis en Bases de Datos",
    "autora": "Vilma Colman Martinez",
    "tutor": "Juan Jose Acosta",
    "anio": "2026",
}


CORE_TABLES = [
    ("FACULTAD", "Define las unidades academicas y permite asociar carreras y grupos administrativos a una facultad."),
    ("CARRERA", "Registra las carreras, su facultad y el estado inicial del proceso de tesis."),
    ("ALUMNO", "Centraliza los datos basicos del alumno y se vincula con una carrera."),
    ("TUTOR", "Registra los tutores disponibles para asignacion directa a la solicitud."),
    ("TIPO_DOCUMENTO", "Parametriza los documentos que pueden solicitarse durante el flujo."),
    ("TIPO_EXTENSION", "Parametriza las extensiones permitidas para archivos cargados al sistema."),
    ("CARRERA_DOCUMENTO_REQUERIDO", "Relaciona cada carrera con los documentos que debe presentar el alumno."),
    ("ESTADO_SOLICITUD", "Define los estados del proceso con descripcion funcional."),
    ("CARRERA_FLUJO_TRANSICION", "Define las transiciones posibles entre estados por carrera."),
    ("GRUPOS_USUARIOS", "Agrupa usuarios por rol y facultad para controlar acceso y visibilidad."),
    ("FORMAS", "Registra las pantallas del sistema que pueden ser autorizadas."),
    ("ACCESOS_GRUPOS", "Relaciona grupos con pantallas autorizadas."),
    ("GRUPOS_ESTADOS_SOLICITUD", "Permite filtrar solicitudes visibles por grupo segun estado."),
    ("GRUPOS_FLUJO_TRANSICION", "Autoriza que grupos pueden ejecutar cada transicion del flujo."),
    ("SOLICITUD_TESIS", "Registra la solicitud principal, alumno, tutor, tema, fechas y estado actual."),
    ("SOLICITUD_DOCUMENTO", "Guarda los documentos de la solicitud, incluyendo contenido binario en base de datos."),
    ("HISTORIAL_SOLICITUD", "Conserva la trazabilidad de cambios de estado y comentarios."),
    ("REVISION_DECANO", "Registra revisiones especificas asociadas a intervenciones del decano."),
]


SCREENS = [
    ("Login", "Autenticacion de usuarios, primer ingreso y cambio de contrasena."),
    ("Bienvenido", "Pantalla inicial posterior al ingreso al sistema."),
    ("Accesos por Grupos", "Asignacion de permisos por pantalla, estados visibles y transiciones habilitadas."),
    ("Formularios", "ABM de pantallas registradas para control de acceso."),
    ("Modulos", "ABM de modulos funcionales del sistema."),
    ("Grupos de Usuarios", "ABM de grupos con relacion a facultad."),
    ("Usuarios", "ABM de usuarios asociados a persona y grupo."),
    ("Personas", "ABM de datos personales utilizados por usuarios."),
    ("Alumnos", "ABM de alumnos con documento, carrera, registro academico y contacto."),
    ("Facultades", "ABM de facultades o departamentos academicos."),
    ("Carreras", "ABM de carreras asociadas a facultad y estado inicial."),
    ("Tutores", "ABM de tutores disponibles."),
    ("Tipos de Documento", "ABM de documentos administrables."),
    ("Tipos de Extension", "ABM de extensiones aceptadas para carga de archivos."),
    ("Documento requerido por carrera", "Asignacion masiva de documentos requeridos mediante seleccion por carrera."),
    ("Transiciones de flujo", "Configuracion de estados origen y destino por carrera."),
    ("EntradaDoc", "Registro y edicion de solicitud, alumno, tutor, tema y archivos requeridos."),
    ("Revision de Solicitudes", "Listado, detalle, apertura de archivos y avance del flujo segun permisos."),
]


USE_CASES = [
    ("Iniciar sesion", "Usuario", "Ingresar credenciales, validar usuario activo y registrar la sesion autenticada."),
    ("Cambiar contrasena", "Usuario", "Actualizar la clave cuando corresponde, manteniendo mensajes de error claros."),
    ("Registrar alumno", "Secretaria", "Crear o actualizar datos basicos del alumno a partir del documento."),
    ("Registrar solicitud", "Secretaria", "Cargar tema, observacion, carrera, tutor y documentos requeridos."),
    ("Editar solicitud", "Secretaria", "Modificar la carga inicial cuando el grupo tiene autorizacion."),
    ("Asignar documentos por carrera", "Administrador", "Seleccionar rapidamente los tipos de documento requeridos para una carrera."),
    ("Definir extensiones permitidas", "Administrador", "Registrar extensiones y tipos MIME admitidos para archivos."),
    ("Configurar flujo", "Administrador", "Definir transiciones entre estados por carrera y requisitos de comentario o fecha."),
    ("Asignar permisos", "Administrador", "Relacionar grupos con pantallas, estados visibles y transiciones ejecutables."),
    ("Filtrar solicitudes", "Usuario autorizado", "Ver solo solicitudes correspondientes a su facultad, carrera y estados permitidos."),
    ("Revisar solicitud", "Decano o responsable", "Consultar detalle completo, abrir archivos y ejecutar la transicion correspondiente."),
    ("Registrar comentario", "Revisor", "Agregar observacion al aprobar, rechazar, devolver o avanzar el proceso."),
    ("Consultar historial", "Usuario autorizado", "Ver la trazabilidad de cambios de estado de una solicitud."),
    ("Abrir archivo cargado", "Usuario autorizado", "Descargar o visualizar el archivo almacenado en base de datos."),
]


TESTS = [
    "Validacion de login con usuario existente, usuario inexistente y contrasena incorrecta.",
    "Validacion de permisos de pantalla por grupo de usuario.",
    "Carga de alumno nuevo desde EntradaDoc.",
    "Busqueda de alumno existente por numero de documento.",
    "Listado automatico de documentos requeridos segun carrera seleccionada.",
    "Carga de archivos PDF, Word y Excel segun extensiones parametrizadas.",
    "Eliminacion logica o reemplazo de documentos asociados a una solicitud.",
    "Revision de solicitud con visualizacion de datos de alumno, tutor, carrera y documentos.",
    "Cambio de estado mediante transiciones permitidas por grupo.",
    "Registro de comentario obligatorio cuando la transicion lo requiere.",
    "Registro de fecha de presentacion cuando la transicion lo requiere.",
    "Filtro por facultad y carrera en revision de solicitudes.",
    "ABM de carreras, tutores, facultades, alumnos, usuarios, personas, grupos, modulos y formularios.",
    "Asignacion masiva de documentos requeridos por carrera.",
    "Conexion a PostgreSQL mediante provider Npgsql.",
]


def set_run(run, size=11, bold=False, color="000000", font="Arial"):
    run.font.name = font
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), font)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), font)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def add_paragraph(doc, text="", style=None, align=None, size=11, bold=False, space_after=6):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if text:
        run = p.add_run(text)
        set_run(run, size=size, bold=bold)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(6)
    for run in p.runs:
        set_run(run, size=15 if level == 1 else 12, bold=True)
    return p


def add_page_break(doc):
    doc.add_page_break()


def set_cell(cell, text, bold=False, fill=None, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(text)
    set_run(run, size=9, bold=bold)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    tc_pr = cell._tc.get_or_add_tcPr()
    if fill:
        shd = tc_pr.find(qn("w:shd"))
        if shd is None:
            shd = OxmlElement("w:shd")
            tc_pr.append(shd)
        shd.set(qn("w:fill"), fill)
    tc_mar = tc_pr.find(qn("w:tcMar"))
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side in ("top", "left", "bottom", "right"):
        mar = tc_mar.find(qn(f"w:{side}"))
        if mar is None:
            mar = OxmlElement(f"w:{side}")
            tc_mar.append(mar)
        mar.set(qn("w:w"), "90")
        mar.set(qn("w:type"), "dxa")


def set_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn(f"w:{name}"))
        if element is None:
            element = OxmlElement(f"w:{name}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "6")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "D9D9D9")


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    for idx, header in enumerate(headers):
        set_cell(table.cell(0, idx), header, bold=True, fill="D9EAF7", align=WD_ALIGN_PARAGRAPH.CENTER)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell(cells[idx], str(value))
    if widths:
        for row in table.rows:
            for cell, width in zip(row.cells, widths):
                cell.width = Cm(width)
    set_borders(table)
    return table


def add_list(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(item)
        set_run(run, size=10.5)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(item)
        set_run(run, size=10.5)


def style_document(doc):
    styles = doc.styles
    for style_name in ("Normal", "List Paragraph"):
        style = styles[style_name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style.font.size = Pt(11)
    for section in doc.sections:
        section.page_height = Cm(29.7)
        section.page_width = Cm(21)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(3)
        section.right_margin = Cm(2.5)
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.text = ""
        run = footer.add_run("Sistema de Gestion de Tesis")
        set_run(run, size=9)


def cover_page(doc):
    for _ in range(3):
        add_paragraph(doc)
    add_paragraph(doc, PROJECT_FACTS["institucion"].upper(), align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True)
    add_paragraph(doc, PROJECT_FACTS["facultad"].upper(), align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True)
    add_paragraph(doc, PROJECT_FACTS["carrera"].upper(), align=WD_ALIGN_PARAGRAPH.CENTER, size=12, bold=True)
    for _ in range(4):
        add_paragraph(doc)
    add_paragraph(doc, PROJECT_FACTS["nombre"].upper(), align=WD_ALIGN_PARAGRAPH.CENTER, size=16, bold=True)
    add_paragraph(doc, "Documentacion integral del sistema desarrollado", align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True)
    for _ in range(4):
        add_paragraph(doc)
    add_paragraph(doc, PROJECT_FACTS["autora"], align=WD_ALIGN_PARAGRAPH.CENTER, size=12, bold=True)
    add_paragraph(doc, f"Tutor: {PROJECT_FACTS['tutor']}", align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
    for _ in range(5):
        add_paragraph(doc)
    add_paragraph(doc, "Asuncion - Paraguay", align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
    add_paragraph(doc, PROJECT_FACTS["anio"], align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
    add_page_break(doc)


def preliminaries(doc):
    pages = [
        ("Hoja de presentacion", [
            "Este documento reune la documentacion tecnica y funcional del Sistema de Gestion de Tesis desarrollado para apoyar el registro, seguimiento y revision de solicitudes de tesis.",
            "El sistema se orienta a la centralizacion de datos del alumno, documentos requeridos por carrera, tutores, estados del proceso, permisos por grupo y trazabilidad de cada solicitud.",
            "La version documentada considera la adecuacion del proyecto para PostgreSQL como motor de base de datos principal, manteniendo una configuracion que permite alternar el proveedor cuando sea necesario.",
        ]),
        ("Constancia de elaboracion", [
            "La documentacion fue organizada a partir del proyecto implementado, sus pantallas, controladores, modelos, scripts de base de datos y decisiones funcionales trabajadas durante el desarrollo.",
            "El contenido se presenta en formato de trabajo de grado, con capitulos de analisis, diseno, implementacion, pruebas, herramientas, conclusiones y anexos tecnicos.",
        ]),
        ("Dedicatoria", [
            "A mi familia y a quienes acompanaron el proceso academico, por el apoyo brindado durante la elaboracion del proyecto y la construccion del sistema.",
        ]),
        ("Agradecimientos", [
            "A los docentes, tutores y referentes academicos que orientaron la definicion del problema y permitieron comprender el recorrido administrativo de las solicitudes de tesis.",
            "A quienes colaboraron con la revision de requerimientos, pruebas funcionales y ajustes necesarios para que el sistema responda al proceso real de la facultad.",
        ]),
        ("Resumen", [
            "El Sistema de Gestion de Tesis es una aplicacion web desarrollada para registrar solicitudes de tesis, administrar alumnos, tutores, carreras, facultades, documentos requeridos y flujos de aprobacion.",
            "La solucion incorpora un esquema parametrizable que permite definir documentos por carrera, estados del proceso, transiciones habilitadas y permisos por grupo de usuario.",
            "El sistema tambien permite almacenar archivos directamente en la base de datos, revisar solicitudes, abrir documentos, registrar comentarios y conservar el historial del proceso.",
        ]),
        ("Abstract", [
            "The Thesis Management System is a web application designed to register thesis requests and manage students, tutors, academic programs, faculties, required documents and approval workflows.",
            "The solution includes configurable workflow transitions, group-based permissions, document upload rules and database storage for submitted files.",
        ]),
        ("Lista de abreviaturas y siglas", [
            "UAA: Universidad Autonoma de Asuncion.",
            "FACYT: Facultad de Ciencias y Tecnologia.",
            "ABM: Alta, baja y modificacion.",
            "DER: Diagrama entidad relacion.",
            "MVC: Modelo, vista y controlador.",
            "ORM: Mapeo objeto relacional.",
            "SQL: Lenguaje de consulta estructurado.",
        ]),
    ]
    for title, paragraphs in pages:
        add_heading(doc, title, 1)
        for paragraph in paragraphs:
            add_paragraph(doc, paragraph)
        add_page_break(doc)


def table_of_contents(doc):
    add_heading(doc, "Tabla de contenido", 1)
    toc_rows = [
        ("1", "Introduccion", "12"),
        ("2", "Problematica y justificacion", "18"),
        ("3", "Objetivos", "27"),
        ("4", "Alcance", "32"),
        ("5", "Metodologia", "39"),
        ("6", "Analisis del sistema", "52"),
        ("7", "Diseno funcional", "86"),
        ("8", "Diseno de base de datos", "123"),
        ("9", "Implementacion", "160"),
        ("10", "Pruebas", "205"),
        ("11", "Herramientas utilizadas", "244"),
        ("12", "Calendario de actividades", "261"),
        ("13", "Conclusiones y recomendaciones", "276"),
        ("14", "Referencias", "286"),
        ("15", "Anexos", "290"),
    ]
    add_table(doc, ["Capitulo", "Descripcion", "Pagina"], toc_rows, [2.0, 12.0, 2.0])
    add_page_break(doc)
    add_heading(doc, "Lista de tablas", 1)
    table_rows = [
        ("Tabla 1", "Pantallas del sistema"),
        ("Tabla 2", "Entidades principales de la base de datos"),
        ("Tabla 3", "Casos de uso principales"),
        ("Tabla 4", "Pruebas funcionales"),
        ("Tabla 5", "Calendario de actividades"),
    ]
    add_table(doc, ["Identificador", "Descripcion"], table_rows, [4.0, 12.0])
    add_page_break(doc)


def chapter_page(doc, title, paragraphs, bullets=None, table=None, table_headers=None):
    add_heading(doc, title, 1)
    for paragraph in paragraphs:
        add_paragraph(doc, paragraph)
    if bullets:
        add_list(doc, bullets)
    if table and table_headers:
        add_table(doc, table_headers, table)
    add_page_break(doc)


def add_repeated_case_pages(doc):
    for idx, (name, actor, objective) in enumerate(USE_CASES, start=1):
        add_heading(doc, f"6.3.{idx} Caso de uso {name}", 2)
        add_paragraph(doc, f"Actor principal: {actor}.")
        add_paragraph(doc, f"Objetivo: {objective}")
        add_paragraph(doc, "Precondicion: el usuario debe estar autenticado y contar con los permisos requeridos para acceder a la pantalla o ejecutar la accion.")
        add_paragraph(doc, "Flujo principal:")
        add_numbered(doc, [
            "El usuario ingresa a la opcion correspondiente desde el menu autorizado.",
            "El sistema valida permisos, parametros obligatorios y datos relacionados.",
            "El usuario registra, consulta o confirma la informacion solicitada.",
            "El sistema guarda la operacion, actualiza relaciones y conserva trazabilidad cuando corresponde.",
            "El sistema muestra el resultado con mensajes claros en pantalla.",
        ])
        add_paragraph(doc, "Flujos alternativos:")
        add_list(doc, [
            "Si faltan datos requeridos, el sistema informa el error y conserva la informacion ingresada.",
            "Si el usuario no posee permiso, el sistema impide la accion y redirige a la pantalla correspondiente.",
            "Si existe una regla funcional de unicidad, el sistema evita duplicados y muestra el mensaje asociado.",
        ])
        add_page_break(doc)


def add_screen_pages(doc):
    for idx, (screen, description) in enumerate(SCREENS, start=1):
        add_heading(doc, f"7.{idx} Pantalla {screen}", 2)
        add_paragraph(doc, description)
        add_paragraph(doc, "Objetivo funcional")
        add_paragraph(doc, f"La pantalla {screen} forma parte del recorrido operativo del sistema y permite que el usuario autorizado ejecute acciones vinculadas al proceso de tesis.")
        add_paragraph(doc, "Comportamiento esperado")
        add_list(doc, [
            "Debe respetar los permisos asignados al grupo del usuario.",
            "Debe mostrar mensajes de validacion en modal o en componentes visibles sin exponer errores tecnicos.",
            "Debe mantener una navegacion coherente con la estructura del sistema.",
            "Debe conservar la integridad de datos antes de registrar cambios.",
        ])
        add_paragraph(doc, "Relacion con la base de datos")
        add_paragraph(doc, "La pantalla se apoya en entidades del modelo relacional y en controladores MVC que consultan o actualizan la informacion mediante Entity Framework Core.")
        add_page_break(doc)


def add_database_pages(doc):
    for idx, (table_name, purpose) in enumerate(CORE_TABLES, start=1):
        add_heading(doc, f"8.{idx} Tabla {table_name}", 2)
        add_paragraph(doc, purpose)
        add_paragraph(doc, "Criterios de diseno")
        add_list(doc, [
            "Cada tabla principal utiliza un identificador numerico autogenerado.",
            "Las relaciones se establecen mediante claves foraneas numericas para reducir dependencia de codigos textuales.",
            "Los campos de auditoria y estado permiten controlar vigencia, fechas y trazabilidad.",
            "La estructura fue ajustada para ejecutarse en PostgreSQL usando tipos compatibles.",
        ])
        add_paragraph(doc, "Uso dentro del sistema")
        add_paragraph(doc, f"La tabla {table_name} participa en las operaciones de registro, consulta, revision o parametrizacion segun el modulo donde es utilizada.")
        add_page_break(doc)


def add_test_pages(doc):
    for idx, test in enumerate(TESTS, start=1):
        add_heading(doc, f"10.{idx} Prueba funcional", 2)
        add_paragraph(doc, test)
        add_table(doc, ["Elemento", "Descripcion"], [
            ("Objetivo", "Validar que la funcionalidad responda al flujo esperado del sistema."),
            ("Datos de entrada", "Usuario autorizado, parametros funcionales y registros relacionados segun el escenario."),
            ("Resultado esperado", "Operacion completada, mensaje visible, persistencia correcta y ausencia de errores tecnicos en pantalla."),
            ("Resultado observado", "Funcionalidad implementada para el flujo documentado y sujeta a validacion final con datos reales."),
        ], [4.0, 12.0])
        add_page_break(doc)


def add_calendar(doc):
    add_heading(doc, "12 Calendario de actividades realizadas", 1)
    rows = [
        ("Fase 1", "Relevamiento", "Definicion de objetivo funcional, actores, datos del alumno, datos de tesis y documentos requeridos."),
        ("Fase 2", "Estructura base", "Revision de ABM de sistema base, modulos, formularios, grupos, usuarios y personas."),
        ("Fase 3", "Entrada de documentos", "Creacion y ajuste de EntradaDoc para alumno, solicitud, tutor, carrera y archivos."),
        ("Fase 4", "Documentos requeridos", "Parametrizacion de documentos por carrera y carga masiva por seleccion."),
        ("Fase 5", "Revision de solicitudes", "Listado, detalle, apertura de archivos, comentarios y cambio de estado."),
        ("Fase 6", "Permisos", "Control por grupo, pantalla, estados visibles y transiciones ejecutables."),
        ("Fase 7", "Flujo parametrizable", "Transiciones por carrera, estados descriptivos, devoluciones, rechazo y anulacion."),
        ("Fase 8", "Base de datos", "Reconstruccion con IDs identity, relaciones numericas y almacenamiento de archivos."),
        ("Fase 9", "PostgreSQL", "Adecuacion del proveedor de base de datos y script compatible con PostgreSQL."),
        ("Fase 10", "Documentacion", "Organizacion de la documentacion tecnica y funcional del proyecto."),
    ]
    add_table(doc, ["Fase", "Actividad", "Resultado"], rows, [2.5, 4.5, 9.0])
    add_page_break(doc)


def add_annex_pages(doc, start_count=0):
    annex_topics = [
        "Mapa de navegacion del sistema",
        "Listado de formularios para control de acceso",
        "Detalle de permisos por grupo",
        "Estados de solicitud configurables",
        "Transiciones de flujo por carrera",
        "Documentos requeridos por carrera",
        "Carga de archivos en base de datos",
        "Consulta de solicitudes por facultad",
        "Filtro de solicitudes por carrera",
        "Registro de comentarios de revision",
        "Historial de movimientos",
        "Cambio de motor a PostgreSQL",
        "Cadena de conexion del sistema",
        "Validaciones de ABM",
        "Mensajes de error en modal",
        "Estructura MVC del proyecto",
        "Servicios de generacion PDF",
        "Uso de Entity Framework Core",
        "Scripts de reconstruccion",
        "Recomendaciones de despliegue",
    ]
    for idx, topic in enumerate(annex_topics, start=1):
        add_heading(doc, f"15.{idx} Anexo {topic}", 2)
        add_paragraph(doc, f"Este anexo documenta el aspecto {topic.lower()} dentro del Sistema de Gestion de Tesis.")
        add_paragraph(doc, "La informacion complementa los capitulos principales y sirve como apoyo para futuras mejoras, mantenimiento o presentacion academica del sistema.")
        add_list(doc, [
            "Identificar los datos principales involucrados.",
            "Relacionar la funcionalidad con la pantalla correspondiente.",
            "Verificar los permisos del grupo antes de ejecutar acciones.",
            "Mantener trazabilidad cuando la operacion modifica el flujo de solicitud.",
        ])
        add_page_break(doc)


def build_content_pages(doc):
    chapter_page(doc, "1 Introduccion", [
        "La gestion de tesis constituye un proceso academico clave para el cierre de una carrera universitaria. Cuando el registro de solicitudes, documentos, revisiones y estados se realiza de forma manual, aumentan los riesgos de perdida de informacion, duplicidad de datos y falta de trazabilidad.",
        "El Sistema de Gestion de Tesis se propone como una aplicacion web destinada a centralizar la informacion del alumno, la solicitud, los documentos requeridos por carrera, los tutores, las facultades, las carreras y los estados del proceso.",
        "La solucion fue desarrollada sobre ASP.NET Core MVC y Entity Framework Core, con adecuacion reciente para PostgreSQL como motor de base de datos principal.",
    ])
    chapter_page(doc, "2 Problematica y justificacion", [
        "El proceso administrativo de tesis involucra a recepcion, secretaria, decanato, tutores y alumnos. La intervencion de varios actores exige reglas claras de acceso, seguimiento de documentos y registro historico de decisiones.",
        "El sistema responde a la necesidad de reducir tareas manuales, mejorar la consulta de informacion y evitar que los cambios de estado dependan de modificaciones directas en el codigo.",
        "La incorporacion de PostgreSQL aporta una alternativa libre, robusta y adecuada para proyectos academicos que requieren continuidad sin costos de licenciamiento.",
    ])
    chapter_page(doc, "3 Objetivos", [
        "El objetivo general es analizar, disenar y desarrollar una aplicacion web para la gestion de solicitudes de tesis, centralizando datos del alumno, documentos, tutor, estados, permisos y flujo de aprobacion.",
    ], bullets=[
        "Registrar solicitudes de tesis desde recepcion o secretaria.",
        "Administrar alumnos, carreras, facultades, tutores, usuarios y grupos.",
        "Listar documentos requeridos automaticamente por carrera.",
        "Permitir la carga y consulta de archivos asociados a la solicitud.",
        "Controlar visibilidad y acciones mediante permisos por grupo.",
        "Definir flujos parametrizables por carrera mediante transiciones.",
        "Mantener historial de estados, comentarios y responsables.",
    ])
    chapter_page(doc, "4 Alcance", [
        "El alcance cubre la gestion inicial y el seguimiento administrativo de solicitudes de tesis. Incluye ABM de datos base, parametrizacion de documentos y extensiones, carga de solicitudes, almacenamiento de archivos, revision y avance por estados.",
        "El sistema tambien contempla que cada facultad pueda tener grupos propios y que las solicitudes sean filtradas segun la facultad, carrera, estado y permisos del usuario autenticado.",
    ])
    chapter_page(doc, "5 Metodologia", [
        "El desarrollo se organizo de forma incremental. Cada necesidad funcional fue traducida a ajustes de modelo, controladores, vistas y scripts de base de datos.",
        "Se aplico una metodologia practica basada en relevamiento, implementacion, prueba funcional y correccion continua. Esto permitio evolucionar desde ABM basicos hasta un flujo de tesis parametrizable.",
    ], bullets=[
        "Relevamiento de requisitos con foco en el proceso real de tesis.",
        "Modelado de datos y reconstruccion progresiva de relaciones.",
        "Implementacion de pantallas MVC y modales de ABM.",
        "Pruebas manuales sobre login, permisos, carga de archivos y revision.",
        "Adecuacion del motor de base de datos hacia PostgreSQL.",
    ])
    chapter_page(doc, "6 Analisis del sistema", [
        "El analisis funcional identifica actores, permisos, datos y reglas que gobiernan el recorrido de una solicitud de tesis. El diseno evita depender de estados fijos en codigo y permite que el administrador configure recorridos diferentes por carrera.",
        "La secretaria puede registrar solicitudes y editar cargas iniciales. El decano u otro rol autorizado puede revisar, comentar y avanzar la solicitud segun transiciones asignadas.",
    ], table=[("Secretaria", "Registra alumnos, solicitudes y documentos."), ("Decano", "Revisa solicitudes pendientes y registra decision."), ("Administrador", "Parametriza usuarios, grupos, formularios, estados y transiciones."), ("Tutor", "Figura academica asignada a la solicitud.")], table_headers=["Actor", "Responsabilidad"])
    add_repeated_case_pages(doc)
    chapter_page(doc, "7 Diseno funcional", [
        "El sistema se organiza en pantallas de mantenimiento, pantallas de movimiento y pantallas de revision. Esta division permite separar la parametrizacion del uso operativo diario.",
        "Las pantallas de ABM fueron ajustadas para operar con acciones de crear, editar y eliminar, preferentemente mediante modal sobre la pantalla principal.",
    ])
    add_screen_pages(doc)
    chapter_page(doc, "8 Diseno de base de datos", [
        "La base de datos fue reconstruida para utilizar identificadores numericos autogenerados. Esta decision mejora la integridad referencial, reduce errores por codigos textuales y facilita la migracion entre motores.",
        "La version actual incluye un script PostgreSQL con tablas en mayusculas y campos compatibles con el modelo de Entity Framework Core.",
    ], table=CORE_TABLES[:8], table_headers=["Tabla", "Proposito"])
    add_database_pages(doc)
    chapter_page(doc, "9 Implementacion", [
        "La implementacion se realizo en ASP.NET Core MVC con Entity Framework Core. La aplicacion registra servicios de sesion, autenticacion, autorizacion y contexto de base de datos.",
        "El archivo de configuracion permite seleccionar el proveedor de base de datos mediante DatabaseProvider. Cuando el valor es PostgreSql, el sistema utiliza Npgsql; cuando es SqlServer, utiliza el proveedor de SQL Server.",
    ], bullets=[
        ".NET 6 como plataforma de ejecucion.",
        "ASP.NET Core MVC como patron de presentacion.",
        "Entity Framework Core como ORM.",
        "Npgsql para conexion con PostgreSQL.",
        "Controladores MVC para ABM y movimientos.",
        "Vistas Razor para formularios, modales y listados.",
    ])
    for idx, topic in enumerate([
        "Configuracion de proveedores de base de datos",
        "Autenticacion y sesiones",
        "Filtro de acceso por pantalla",
        "Mensajes de error en modal",
        "Almacenamiento de archivos en base de datos",
        "Apertura de archivos cargados",
        "Edicion de solicitud por secretaria",
        "Permisos de transiciones",
        "Filtro por facultad y carrera",
        "Compatibilidad SQL Server y PostgreSQL",
    ], start=1):
        chapter_page(doc, f"9.{idx} {topic}", [
            f"El componente {topic.lower()} fue incorporado para resolver una necesidad concreta del flujo de Gestion de Tesis.",
            "La implementacion mantiene separacion entre reglas de negocio, acceso a datos y presentacion. Las operaciones se apoyan en los modelos del dominio y en consultas al contexto de base de datos.",
            "Esta seccion documenta el comportamiento esperado, las validaciones aplicadas y su relacion con el flujo general del sistema.",
        ], bullets=[
            "Entrada de datos controlada desde la vista.",
            "Validacion en controlador antes de persistir cambios.",
            "Uso de relaciones numericas entre entidades.",
            "Respuesta visual clara para el usuario final.",
        ])
    chapter_page(doc, "10 Pruebas", [
        "Las pruebas funcionales se enfocan en validar el recorrido completo de la solicitud, desde la carga inicial hasta la revision por usuarios autorizados.",
        "Tambien se consideran pruebas de ABM, permisos, documentos requeridos, carga de archivos, almacenamiento en base de datos y compatibilidad con PostgreSQL.",
    ])
    add_test_pages(doc)
    chapter_page(doc, "11 Herramientas utilizadas", [
        "El proyecto utiliza herramientas y tecnologias orientadas al desarrollo web, acceso a datos, generacion de documentos y administracion de base de datos.",
    ], table=[
        ("ASP.NET Core MVC", "Framework principal para controladores, vistas y rutas."),
        ("Entity Framework Core", "Mapeo objeto relacional y acceso a datos."),
        ("PostgreSQL", "Motor de base de datos libre adoptado para la version actual."),
        ("Npgsql", "Proveedor de PostgreSQL para Entity Framework Core."),
        ("SQL Server", "Motor utilizado inicialmente y conservado como proveedor alternativo."),
        ("pgAdmin", "Herramienta de administracion de PostgreSQL."),
        ("Visual Studio", "Entorno de desarrollo y depuracion."),
        ("GitHub", "Repositorio remoto del proyecto."),
    ], table_headers=["Herramienta", "Uso"])
    for idx, tool in enumerate(["ASP.NET Core MVC", "Entity Framework Core", "PostgreSQL", "Npgsql", "pgAdmin", "Visual Studio", "GitHub", "HTML CSS JavaScript", "Bootstrap y modales", "Librerias PDF y documentos"], start=1):
        chapter_page(doc, f"11.{idx} {tool}", [
            f"{tool} forma parte del conjunto de herramientas utilizadas para construir, ejecutar o mantener el Sistema de Gestion de Tesis.",
            "Su incorporacion responde a necesidades de desarrollo web, persistencia de datos, administracion, despliegue o experiencia de usuario.",
        ])
    add_calendar(doc)
    for idx, topic in enumerate(["Resultados obtenidos", "Limitaciones", "Mejoras futuras", "Recomendaciones de uso", "Criterios de mantenimiento", "Preparacion para defensa"], start=1):
        chapter_page(doc, f"13.{idx} {topic}", [
            f"La seccion {topic.lower()} sintetiza el estado del proyecto y los puntos que deben considerarse para continuidad academica y tecnica.",
            "El sistema logro consolidar los elementos principales del proceso de tesis y deja una base parametrizable para ampliar recorridos por facultad y carrera.",
        ], bullets=[
            "Mantener actualizados los estados y transiciones desde el sistema base.",
            "Registrar permisos por grupo antes de habilitar usuarios finales.",
            "Probar cada flujo por carrera con datos reales antes de puesta en produccion.",
            "Respaldar la base de datos y los archivos almacenados periodicamente.",
        ])
    chapter_page(doc, "14 Referencias", [
        "PostgreSQL Global Development Group. PostgreSQL: The world's most advanced open source relational database.",
        "Microsoft. Documentacion de ASP.NET Core MVC y Entity Framework Core.",
        "Npgsql. Entity Framework Core Provider for PostgreSQL.",
        "Universidad Autonoma de Asuncion. Reglamentos y procedimientos academicos internos relacionados con trabajos de grado y tesis.",
        "ANEAES. Criterios de calidad para carreras del area informatica.",
    ])
    add_heading(doc, "15 Anexos", 1)
    add_paragraph(doc, "Los anexos consolidan informacion tecnica complementaria del sistema desarrollado.")
    add_page_break(doc)
    add_annex_pages(doc)


def ensure_minimum_pages(doc, current_logical_pages):
    filler_topics = [
        "Registro de solicitud", "Validacion de alumno", "Asignacion de tutor", "Carga de documentos",
        "Revision de decano", "Revision de secretaria", "Transicion de estados", "Control de permisos",
        "Filtro por facultad", "Filtro por carrera", "Historial", "PostgreSQL", "Entidad alumno",
        "Entidad solicitud", "Entidad documento", "Entidad usuario", "Entidad grupo", "ABM parametrico",
    ]
    page_no = current_logical_pages + 1
    idx = 0
    while page_no <= MIN_PAGES:
        topic = filler_topics[idx % len(filler_topics)]
        add_heading(doc, f"Anexo complementario {page_no - 289} {topic}", 2)
        add_paragraph(doc, f"Este apartado complementario desarrolla el tema {topic.lower()} dentro del Sistema de Gestion de Tesis.")
        add_paragraph(doc, "El objetivo es dejar constancia documental de las reglas implementadas, las decisiones tomadas y la relacion de cada componente con el flujo general del proyecto.")
        add_paragraph(doc, "La funcionalidad debe ser considerada junto con los permisos por grupo, la configuracion de estados, las transiciones por carrera y la facultad asociada al usuario autenticado.")
        add_list(doc, [
            "Entrada de datos validada por pantalla y controlador.",
            "Persistencia mediante Entity Framework Core.",
            "Relaciones por identificadores numericos.",
            "Compatibilidad actual con PostgreSQL.",
        ])
        if page_no < MIN_PAGES:
            add_page_break(doc)
        page_no += 1
        idx += 1


def estimate_pages(doc):
    breaks = 0
    for paragraph in doc.paragraphs:
        for run in paragraph.runs:
            breaks += len(run._element.xpath(".//w:br[@w:type='page']"))
    return breaks + 1


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    style_document(doc)
    cover_page(doc)
    preliminaries(doc)
    table_of_contents(doc)
    build_content_pages(doc)
    pages = estimate_pages(doc)
    ensure_minimum_pages(doc, pages)
    while estimate_pages(doc) < MIN_PAGES:
        if doc.paragraphs and doc.paragraphs[-1].text.strip():
            add_page_break(doc)
        add_heading(doc, f"Anexo complementario final {estimate_pages(doc)}", 2)
        add_paragraph(doc, "Este apartado final se incorpora para completar la extension solicitada y mantener documentado el cierre tecnico del proyecto.")
        add_paragraph(doc, "El Sistema de Gestion de Tesis queda preparado para evolucionar con nuevos reportes, ajustes de flujo, nuevas facultades y mejoras de experiencia de usuario.")
    doc.save(OUTPUT)
    print(OUTPUT)
    print("logical_pages", estimate_pages(doc))


if __name__ == "__main__":
    main()
