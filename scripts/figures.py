"""Find caption candidates, render previews, and export verified PDF regions."""
import argparse
import json
import re
from pathlib import Path
import pypdfium2 as pdf

CAP = re.compile(r"(?im)^[ \t]*(fig(?:ure)?\.?|table|图|表)\s*([A-Z]?\d+|[IVX]+)\s*([.:：、|]|\s+) *([^\n]{0,140})")

def captions(text):
    return [m.group().strip() for m in CAP.finditer(text)]

def rectangle(value):
    box = tuple(map(float, value.split(',')))
    if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
        raise ValueError("Expected x0,y0,x1,y1 in 0..1 from the top left")
    return box

def render(page, box, scale):
    w, h = page.get_size()
    x0,y0,x1,y1 = box
    bitmap = page.render(scale=scale, crop=(x0*w,(1-y1)*h,(1-x1)*w,y0*h))
    try:
        return bitmap.to_pil().copy()
    finally:
        bitmap.close()

def extract(doc, n, box, out, scale=2.5):
    if not 1 <= n <= len(doc):
        raise ValueError(f"PDF page must be in 1..{len(doc)}")
    if not 0 < scale <= 6:
        raise ValueError("Invalid scale")
    page = doc[n-1]
    try:
        image = render(page,box,scale)
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("xb") as f:
            image.save(f,format="PNG")
    finally:
        page.close()

def scan(doc, out):
    out.mkdir(parents=True,exist_ok=True)
    results=[]
    for i in range(len(doc)):
        page = doc[i]
        try:
            tp=page.get_textpage()
            try:
                text=tp.get_text_range().replace("\r","")
            finally:
                tp.close()
            found=captions(text)
            if found or len(text.strip())<80:
                path=out/f"page-{i+1:03}.png"
                with path.open('xb') as f:
                    render(page,(0,0,1,1),.85).save(f,format='PNG')
            results.append(dict(page=i+1,candidates=found,check_scan=len(text.strip())<80))
        finally:
            page.close()
    with (out/'index.json').open('x',encoding='utf8') as f:
        json.dump(results,f,ensure_ascii=False,indent=2)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('output',type=Path,help="New preview directory or new PNG file with --page")
    parser.add_argument('--page',type=int,help="PDF page starting at 1")
    parser.add_argument('--box',type=rectangle,default='0,0,1,1')
    parser.add_argument('--scale',type=float,default=2.5)
    a=parser.parse_args()
    with pdf.PdfDocument(a.pdf) as doc:
        if a.page is None:
            if a.output.exists():parser.error("Use a fresh preview folder")
            scan(doc,a.output)
        else:
            if a.output.suffix.lower()!='.png':parser.error("Use a .png file")
            extract(doc,a.page,a.box,a.output,a.scale)

if __name__=="__main__":
    main()
