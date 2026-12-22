from pathlib import Path
import json, re
from pypdf import PdfReader
import pdfplumber
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
root=Path(__file__).resolve().parents[1]
qa=root/'tmp'/'tesis_modelo'
pdf=root/'documentacion'/'Capitulo_6_Gestion_Tesis'/'Capitulo_6_Gestion_Tesis.pdf'
reader=PdfReader(pdf)
assert len(reader.pages)==179
starts={'6.1 Listado':25,'6.2 Diagrama':28,'6.3 Descripciones':34,'6.4 Diagrama':169,'6.5 Diagrama':191,'6.6 Diagrama':193,'6.7 Diagrama':198,'6.8 Diagrama':203}
for text,n in starts.items(): assert text in reader.pages[n-25].extract_text(),(text,n)
titles=[]
for p in reader.pages:
    s=p.extract_text()
    titles.extend(re.findall(r'6\.3\.(\d+) (?!.*continuación)',s))
assert set(map(int,titles))==set(range(1,54))
# Cualquier texto fuera del papel o texto de cuerpo por debajo del margen es un error.
issues=[]
with pdfplumber.open(pdf) as d:
    for i,p in enumerate(d.pages,25):
        bad=[c for c in p.chars if c['x0']<1 or c['x1']>p.width-1 or c['top']<1 or c['bottom']>p.height-1]
        if bad: issues.append((i,'outside',len(bad)))
        if len(p.chars)<25: issues.append((i,'empty'))
assert not issues,issues
render=qa/'render_final';render.mkdir(exist_ok=True)
pd=pdfium.PdfDocument(pdf)
thumbs=[]
for i in range(len(pd)):
    im=pd[i].render(scale=1.5).to_pil().convert('RGB')
    im.save(render/f'page-{i+25:03}.png')
    thumb=im.copy();thumb.thumbnail((178,252))
    tile=Image.new('RGB',(192,279),'#dddddd');tile.paste(thumb,((192-thumb.width)//2,20))
    ImageDraw.Draw(tile).text((7,3),str(i+25),fill='black');thumbs.append(tile)
for off in range(0,len(thumbs),20):
    contact=Image.new('RGB',(192*5,279*4),'white')
    for j,tile in enumerate(thumbs[off:off+20]):contact.paste(tile,((j%5)*192,(j//5)*279))
    contact.save(qa/f'contacto_{off//20+1:02}.png')
pd.close()
print('VERIFIED pages=179 sections=8 cases=53 outside_text=0 rendered_pages=179 contacts=9')
