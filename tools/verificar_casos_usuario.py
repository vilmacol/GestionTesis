from pathlib import Path
import re,json
from pypdf import PdfReader
import pypdfium2 as pdfium
import pdfplumber
from PIL import Image,ImageDraw
from docx import Document

root=Path(__file__).resolve().parents[1]
qa=root/'tmp/tesis_modelo'
pdf=qa/'Casos_Usuario_revision.pdf'
doc=Document(root/'documentacion/Capitulo_6_Gestion_Tesis/Capitulo_6_Gestion_Tesis_Enfoque_Usuario.docx')
active=False;text=[]
for p in doc.paragraphs:
    if p.text.startswith('6.3.1 '):active=True
    if p.text.startswith('6.4 '):active=False
    if active:text.append(p.text)
assert len([s for s in text if s.startswith('Breve Descripción:')])==53
assert not re.search(r'Controller|\bJSON\b|\bhash\b|ModelState|IdGrupo|IdUsuario|FecAlta|Referencia de implementación|\bde el\b', '\n'.join(text))
reader=PdfReader(pdf)
assert len(reader.pages)==179,len(reader.pages)
expected={};page=34
three={4,5,7,8,9,10,12,13,14,16,19,20,24,25,29,30,31,32,35,36,37,38,39,44,45,47,49,51,52}
for n in range(1,54):expected[n]=page;page+=3 if n in three else 2
for n,page in expected.items():
    assert re.search(rf'6\.3\.{n}\s',reader.pages[page-25].extract_text()),(n,page)
assert '6.4' in reader.pages[169-25].extract_text()
issues=[]
with pdfplumber.open(pdf) as d:
    for i,p in enumerate(d.pages,25):
        bad=[c for c in p.chars if c['x0']<1 or c['x1']>p.width-1 or c['top']<1 or c['bottom']>p.height-1]
        if bad:issues.append((i,'outside',len(bad)))
        if len(p.chars)<25:issues.append((i,'empty'))
assert not issues,issues
out=qa/'render_usuario';out.mkdir(exist_ok=True)
pd=pdfium.PdfDocument(pdf)
thumbs=[]
for i in range(len(pd)):
    im=pd[i].render(scale=1.5).to_pil().convert('RGB')
    im.save(out/f'page-{i+25:03}.png')
    thumb=im.copy();thumb.thumbnail((238,337))
    tile=Image.new('RGB',(252,364),'#dddddd');tile.paste(thumb,((252-thumb.width)//2,20))
    ImageDraw.Draw(tile).text((7,3),str(i+25),fill='black');thumbs.append(tile)
for off in range(0,len(thumbs),16):
    sheet=Image.new('RGB',(252*4,364*4),'white')
    for j,t in enumerate(thumbs[off:off+16]):sheet.paste(t,((j%4)*252,(j//4)*364))
    sheet.save(out/f'contacto-{off//16+1:02}.png')
print('VERIFICADO: 53 fichas; 179 páginas; inicio de cada ficha conservado; sin términos de implementación en las descripciones; 179 imágenes para revisión.')
