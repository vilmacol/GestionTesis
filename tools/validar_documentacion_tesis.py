from pathlib import Path
import zipfile

from docx import Document


path = Path(r"C:\Users\MSI\source\repos\GestionTesis\documentacion\Documentacion_Completa_Gestion_Tesis.docx")
doc = Document(path)
text = "\n".join(p.text for p in doc.paragraphs)
breaks = 0
for paragraph in doc.paragraphs:
    for run in paragraph.runs:
        breaks += len(run._element.xpath(".//w:br[@w:type='page']"))

print("exists", path.exists())
print("size", path.stat().st_size)
print("zip_ok", zipfile.is_zipfile(path))
print("paragraphs", len(doc.paragraphs))
print("tables", len(doc.tables))
print("page_breaks", breaks)
print("logical_pages", breaks + 1)
print("mentions_postgresql", text.lower().count("postgresql"))
print("mentions_sql_server", text.lower().count("sql server"))
print("has_cover_title", "Sistema de Gestion de Tesis" in text)
print(
    "has_reference_sections",
    all(
        section in text
        for section in [
            "Tabla de contenido",
            "Lista de abreviaturas",
            "Introduccion",
            "Problematica y justificacion",
            "Pruebas",
            "Herramientas utilizadas",
            "Anexos",
        ]
    ),
)
print(
    "placeholder_tokens",
    any(token in text for token in ["TU_PASSWORD", "codex-file-citation", "PLACEHOLDER", "Lorem ipsum"]),
)
