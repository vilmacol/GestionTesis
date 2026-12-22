"""Respalda la configuración y limpia solo la clave guardada del servidor local.

No cambia roles, contraseñas ni datos de PostgreSQL. Requiere pgAdmin cerrado.
"""
from pathlib import Path
import argparse
import datetime
import os
import sqlite3
import subprocess
import tempfile

parser=argparse.ArgumentParser()
parser.add_argument('--repair',action='store_true')
args=parser.parse_args()
path=Path(os.environ['APPDATA'])/'pgAdmin'/'pgadmin4.db'
connection=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
columns=[r[1] for r in connection.execute('pragma table_info(server)')]
print('Campos de credenciales:',[c for c in columns if 'password' in c])
rows=connection.execute('SELECT id,name,host,port,username,save_password,password IS NOT NULL FROM server').fetchall()
print('Servidores y presencia de clave guardada:',rows)
selected=[r for r in rows if r[1]=='PostgreSQL 18' and r[2]=='localhost' and r[3]==5432 and r[4]=='postgres']
if len(selected)!=1:
    raise SystemExit('No se encontró una única conexión local coincidente. No se modifica nada.')
if args.repair:
    running=subprocess.run(['tasklist.exe','/FI','IMAGENAME eq pgAdmin4.exe','/FO','CSV','/NH'],capture_output=True,text=True,check=True)
    if 'pgadmin4.exe' in running.stdout.lower():
        raise SystemExit('pgAdmin sigue abierto. Cerrarlo antes de reparar la configuración.')
backup_dir=Path(tempfile.gettempdir())/('GestionTesis_pgAdmin_respaldo_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
backup_dir.mkdir()
backup_path=backup_dir/'pgadmin4.db'
with sqlite3.connect(backup_path) as backup:
    connection.backup(backup)
connection.close()
print('Respaldo:',backup_path)
if not args.repair:
    print('Inspección completa. No se modificó la configuración de pgAdmin.')
    raise SystemExit(0)
with sqlite3.connect(path) as editable:
    editable.execute('UPDATE server SET password=NULL,save_password=0 WHERE id=?',(selected[0][0],))
    result=editable.execute('SELECT id,name,save_password,password IS NULL FROM server WHERE id=?',(selected[0][0],)).fetchone()
    assert result[2]==0 and result[3]==1
print('Credencial local antigua eliminada. Registro del servidor conservado:',result[:2])
