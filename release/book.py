"""Typeset a bilingual companion on a Mac with ReportLab and pypdf installed."""
import json
from pathlib import Path

from pypdf import PdfReader
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'Assets'
FONT = Path('/System/Library/Fonts/Supplemental')
ATLAS = json.loads((ROOT / '.build/atlas.json').read_bytes())
CHINESE = json.loads((ROOT / 'release/zh-Hans.json').read_bytes())
BOOK = ROOT / 'docs' / 'Westlands-Atlas.pdf'
W, H = 900, 636
INK, RED, RULE, IVORY, GOLD = '#16312c', '#783425', '#987440', '#fff2cf', '#e5c389'
rl_config.useA85 = 0
for name, file, index in [('Display', 'Hoefler Text', 0), ('Roman','Baskerville',0),
                           ('Italic','Baskerville',2), ('Caps','Baskerville',4),
                           ('Song','Songti',6), ('SongBold','Songti',1)]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / (file + '.ttc')), subfontIndex=index))

pdf = Canvas(str(BOOK), pagesize=(W,H), invariant=1, pageCompression=1)
pdf.setTitle('Westlands  /  A Traveller’s Atlas')
pdf.setAuthor('Westlands')
pdf.setSubject('Twenty-four views of Middle-earth, in English and Simplified Chinese')

def line(x,y,u,v,col=RULE,weight=.65):
    pdf.setStrokeColor(HexColor(col))
    pdf.setLineWidth(weight)
    pdf.line(x,y,u,v)

def frame(x,y,w,h,col,weight=.8):
    pdf.setStrokeColor(HexColor(col))
    pdf.setLineWidth(weight)
    pdf.rect(x,y,w,h)

def label(s,x,y,face,size,col=INK,spacing=0,align=.5,limit=800):
    missing = {c for c in s if ord(c) not in pdfmetrics.getFont(face).face.charToGlyph}
    if missing:
        raise ValueError((s,face,missing))
    width = pdfmetrics.stringWidth(s,face,size) + (len(s)-1)*spacing
    factor = min(1,limit/width)
    if factor < .83:
        raise ValueError('Too little room for ' + s)
    t = pdf.beginText(x - align*width*factor,y)
    t.setFont(face,size*factor)
    t.setFillColor(HexColor(col))
    t.setCharSpace(spacing*factor)
    t.textOut(s)
    t.setCharSpace(0)
    pdf.drawText(t)

def art(name,x,y,w,h):
    pdf.drawImage(str(ART / name), x,y,w,h, mask='auto')

def page(dest, title, cover=False):
    pdf.bookmarkPage(dest)
    pdf.addOutlineEntry(title,dest)
    art('velvet.jpg' if cover else 'paper.jpg',0,0,W,H)
    for d,weight in [(14,1.1),(18,.45)]:
        frame(d,d,W-2*d,H-2*d,GOLD if cover else RULE,weight)

def link(dest,rect):
    pdf.linkRect('',dest,rect,relative=0,thickness=0)

views = ATLAS['views']
page('title','Westlands',True)
for dx,dy,angle in [(15,H-15,0),(W-15,H-15,90),(W-15,15,180),(15,15,270)]:
    pdf.saveState()
    pdf.translate(dx,dy)
    pdf.rotate(-angle)
    art('corner.png',0,-149,149,149)
    pdf.restoreState()
art('MarkCoast.png',357,369,186,186)
label('WESTLANDS',450,315,'Display',62,IVORY,9)
label('A Traveller’s Atlas',450,261,'Italic',34,GOLD,1.1)
art('ornament.png',309,198,282,39)
label(CHINESE['coverTitle'],450,162,'SongBold',19,IVORY,6)
label('MITHLOND    /    IMLADRIS    /    ORTHANC',450,65,'Caps',11,GOLD,2.3)
link('index',(30,30,W-30,H-30))
pdf.showPage()

page('index','Contents')
label('Contents',450,560,'Display',34,INK,1.3)
label(CHINESE['contentsTitle'],450,532,'SongBold',14,RED,4)
line(450,90,450,493)
for col,heading in enumerate(['Near at Hand','Far Afield']):
    x = 52 + 425*col
    label(heading,x+185,480,'Italic',23,RED,.45)
    for j in range(3):
        y = 438-130*j
        start = 12*col+4*j
        group = views[start]['chapter']
        label(group['en'].upper(),x,y,'Caps',12,INK,1.4,0,258)
        label(group['zh-Hans'],x+371,y,'SongBold',12,RED,1,1)
        line(x,y-8,x+371,y-8)
        for k,v in enumerate(views[start:start+4]):
            n = v['number']
            b = y-30-22*k
            label(f'{n:02}',x,b,'Roman',13,RULE,1,0)
            label(v['title']['en'],x+29,b,'Roman',15,INK,.12,0,226)
            label(v['title']['zh-Hans'],x+371,b,'Song',12,INK,.6,1,108)
            link(f'plate{n}',(x,b-6,x+372,b+13))
label('Choose a view. Select the plate number to return here.',450,46,'Italic',13,RED,.25)
pdf.showPage()

for v in views:
    n = v['number']
    page(f'plate{n}',v['title']['en'])
    frame(46,143,808,458,RULE)
    frame(48,145,804,454,INK,.5)
    art(Path(v['image']).name,50,147,800,450)
    label(v['country']['en'].upper(),51,111,'Caps',10,RED,1.1,0,199)
    label(v['country']['zh-Hans'],51,89,'SongBold',12,INK,1.1,0,171)
    label(v['title']['en'],450,107,'Display',25,INK,.35,.5,398)
    label(v['title']['zh-Hans'],450,83,'SongBold',14,RED,1.9)
    label(v['caption']['en'],450,59,'Italic',14,INK,.1,.5,625)
    label(v['caption']['zh-Hans'],450,38,'Song',11.5,INK,.7,.5,610)
    label('PLATE',817,110,'Caps',10,RED,2)
    line(789,100,845,100)
    label(f'{n:02}',817,75,'Display',21,INK,1)
    link('index',(774,56,856,131))
    pdf.showPage()
pdf.save()

proof = PdfReader(str(BOOK))
assert len(proof.pages) == 26
assert len(proof.pages[1]['/Annots']) == 24
for i,v in enumerate(views):
    p = proof.pages[i+2]
    text = ''.join(p.extract_text().split())
    assert all(''.join(s.split()) in text for key in ['title','caption'] for s in v[key].values())
    assert p['/Annots'][0].get_object()['/Dest'][0].idnum == proof.pages[1].indirect_reference.idnum
    assert proof.pages[1]['/Annots'][i].get_object()['/Dest'][0].idnum == p.indirect_reference.idnum
print('Verified both languages, 24 destinations and 24 return links')
