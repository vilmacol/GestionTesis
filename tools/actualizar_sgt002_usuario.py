from pathlib import Path
from copy import deepcopy
from docx import Document

root=Path(__file__).resolve().parents[1]
folder=root/'documentacion'/'Capitulo_6_Gestion_Tesis'
document=Document(folder/'Capitulo_6_Gestion_Tesis.docx')
changes={
    'Breve Descripción:':'El usuario desea cambiar voluntariamente la contraseña que utiliza para ingresar al sistema desde la opción Cambiar Contraseña de su perfil.',
    'Precondición:':'El usuario debe estar registrado y haber iniciado sesión en el sistema.',
    'Postcondición:':'La contraseña del usuario queda actualizada. En sus próximos ingresos deberá utilizar la nueva contraseña.',
    'Entrada principal:':'Usuario identificado, nueva contraseña y confirmación de la nueva contraseña.',
    'Regla del proceso:':'La nueva contraseña debe tener al menos ocho caracteres, una letra mayúscula y un carácter especial. Una vez guardado el cambio, la contraseña anterior deja de permitir el ingreso.',
    'Referencia de implementación:':'SGT - 001 Iniciar sesión.'
}
active=False
for p in document.paragraphs:
    if p.text.startswith('6.3.2 '):active=True
    if p.text.startswith('6.3.3 '):active=False
    if not active:continue
    for prefix,value in changes.items():
        if p.text.startswith(prefix):
            label='Caso de uso relacionado:' if prefix=='Referencia de implementación:' else prefix
            # Conservar formato, sangría y separación del documento original.
            first=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
            p.clear()
            run=p.add_run(label+' ')
            if first is not None:run._r.insert(0,first)
            run.bold=True
            run=p.add_run(value)
            if first is not None:run._r.insert(0,deepcopy(first))
            run.bold=False
            break

events=[
    ('1. El usuario selecciona la opción Cambiar Contraseña desde su perfil.',
     '1.1 Si no ha iniciado sesión, el sistema le solicita ingresar antes de acceder a esta opción.'),
    ('2. El sistema muestra el usuario y los campos Nueva Contraseña y Confirmar Contraseña.',
     '2.1 Si el usuario abandona la pantalla sin guardar, se conserva su contraseña actual.'),
    ('3. El usuario escribe la nueva contraseña y la repite en el campo de confirmación.',
     '3.1 Si los campos están incompletos o las contraseñas no coinciden, el sistema muestra un aviso y el usuario corrige los datos.'),
    ('4. El usuario selecciona Guardar una vez completados correctamente los campos.',
     '4.1 Si la nueva contraseña no cumple los requisitos indicados, el sistema muestra el motivo e impide guardar el cambio.'),
    ('5. El sistema actualiza la contraseña y muestra la pantalla principal.',
     '5.1 Si no se puede guardar el cambio, el sistema informa el problema y permite volver a intentarlo.')
]
table=document.tables[1]
while len(table.rows)>1:table._tbl.remove(table.rows[-1]._tr)
reference=Document(folder/'Capitulo_6_Gestion_Tesis.docx').tables[1].rows[1]
for normal,alternative in events:
    table._tbl.append(deepcopy(reference._tr))
    row=table.rows[-1]
    for cell,value in zip(row.cells,[normal,alternative]):
        p=cell.paragraphs[0]
        first=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
        p.clear();run=p.add_run(value)
        if first is not None:run._r.insert(0,first)
result=folder/'Capitulo_6_Gestion_Tesis_SGT002_Actualizado.docx'
document.save(result)
print(result)
