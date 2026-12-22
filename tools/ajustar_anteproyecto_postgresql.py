from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph


SOURCE = Path(r"C:\Users\MSI\Desktop\TESIS\Anteproyecto.docx")
OUTPUT_DIR = Path(r"C:\Users\MSI\source\repos\GestionTesis\documentacion")
OUTPUT = OUTPUT_DIR / "Anteproyecto_ajustado_PostgreSQL.docx"


def set_run_font(run, name="Arial", size=11, bold=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def insert_paragraph_after(paragraph, text="", style=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if style:
        new_para.style = style
    if text:
        run = new_para.add_run(text)
        set_run_font(run)
    return new_para


def move_table_after(table, paragraph):
    paragraph._p.addnext(table._tbl)
    return Table(table._tbl, paragraph._parent)


def set_cell_text(cell, text, bold=False, fill=None):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    set_run_font(run, size=10, bold=bold)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if fill:
        tc_pr = cell._tc.get_or_add_tcPr()
        shd = tc_pr.find(qn("w:shd"))
        if shd is None:
            shd = OxmlElement("w:shd")
            tc_pr.append(shd)
        shd.set(qn("w:fill"), fill)


def set_table_borders(table):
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


def set_col_widths(table, widths_cm):
    for row in table.rows:
        for cell, width in zip(row.cells, widths_cm):
            cell.width = Cm(width)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document(SOURCE)

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text == "Desarrollo: implementación en C# .NET y SQL Server.":
            paragraph.text = "Desarrollo: implementación en C# .NET, ASP.NET Core y PostgreSQL."
            for run in paragraph.runs:
                set_run_font(run)

        if text.startswith("Se opta por la implementación WEB"):
            anchor = paragraph
            inserted = insert_paragraph_after(
                anchor,
                "Asimismo, se adopta PostgreSQL como motor de base de datos principal, por tratarse de una alternativa libre y de código abierto que reduce costos de licenciamiento y facilita la continuidad del proyecto en entornos académicos. Este motor ofrece estabilidad, cumplimiento de estándares SQL, integridad transaccional, extensibilidad y una comunidad activa, características que favorecen el crecimiento del sistema de Gestión de Tesis sin depender de herramientas propietarias.",
                "Normal",
            )
            inserted.paragraph_format.space_after = Pt(8)

    refs = next(p for p in doc.paragraphs if p.text.strip() == "Referencias")
    insert_anchor = refs._p.getprevious()
    anchor_para = Paragraph(insert_anchor, refs._parent)

    heading = insert_paragraph_after(anchor_para, "Calendario de actividades realizadas", "Heading 1")
    heading.runs[0].font.color.rgb = None
    heading.paragraph_format.space_before = Pt(12)
    heading.paragraph_format.space_after = Pt(6)

    intro = insert_paragraph_after(
        heading,
        "El siguiente calendario resume el avance construido durante el desarrollo del sistema. Las fechas se organizan por etapas de trabajo, considerando las funcionalidades implementadas, los ajustes técnicos y las decisiones de arquitectura realizadas hasta la incorporación de PostgreSQL como nuevo motor de base de datos.",
        "Normal",
    )
    intro.paragraph_format.space_after = Pt(8)

    rows = [
        (
            "Etapa 1",
            "Relevamiento funcional y definición inicial",
            "Se definió el objetivo del sistema para registrar solicitudes de tesis, datos del alumno, tutor, documentos requeridos, revisión y trazabilidad del proceso.",
        ),
        (
            "Etapa 2",
            "Estructura base del sistema",
            "Se configuró el proyecto web, el acceso por usuarios, grupos, formularios, módulos y permisos de pantalla.",
        ),
        (
            "Etapa 3",
            "ABM principales",
            "Se ajustaron las pantallas de facultades, carreras, tutores, alumnos, personas, usuarios, tipos de documentos, tipos de extensión y documentos requeridos por carrera.",
        ),
        (
            "Etapa 4",
            "Carga de solicitudes y documentos",
            "Se creó la pantalla de entrada de documentos, con registro de alumno, solicitud, tutor, carrera, documentos requeridos y archivos asociados a la solicitud.",
        ),
        (
            "Etapa 5",
            "Revisión de solicitudes",
            "Se incorporó el listado de solicitudes, detalle de información, apertura de archivos, comentarios y avance del proceso según permisos.",
        ),
        (
            "Etapa 6",
            "Flujo parametrizable",
            "Se reemplazó el manejo fijo de estados por transiciones configurables, permitiendo definir qué grupo puede visualizar y accionar cada paso del proceso.",
        ),
        (
            "Etapa 7",
            "Reconstrucción de base de datos",
            "Se adaptó el modelo para utilizar identificadores numéricos autogenerados y relaciones basadas en IDs, reduciendo la dependencia de códigos de texto.",
        ),
        (
            "Etapa 8",
            "Migración tecnológica a PostgreSQL",
            "Se adecuó el proyecto para conectarse a PostgreSQL, se creó el script de base de datos y se configuró el cambio de motor desde el archivo de configuración.",
        ),
        (
            "Etapa 9",
            "Pruebas y documentación",
            "Se validaron pantallas, mensajes de error, permisos, flujo de revisión y se actualizó la documentación del anteproyecto con las decisiones técnicas recientes.",
        ),
    ]

    table = doc.add_table(rows=len(rows) + 1, cols=3)
    headers = ("Periodo", "Actividad", "Resultado")
    for col, header in enumerate(headers):
        set_cell_text(table.cell(0, col), header, bold=True, fill="D9EAF7")

    for row_idx, row in enumerate(rows, start=1):
        for col_idx, value in enumerate(row):
            set_cell_text(table.cell(row_idx, col_idx), value)

    set_col_widths(table, [2.4, 5.1, 9.0])
    set_table_borders(table)
    move_table_after(table, intro)

    ref_para = insert_paragraph_after(
        refs,
        "PostgreSQL Global Development Group. PostgreSQL: License. Disponible en: https://www.postgresql.org/about/licence/",
        "List Paragraph",
    )
    for run in ref_para.runs:
        set_run_font(run)

    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
