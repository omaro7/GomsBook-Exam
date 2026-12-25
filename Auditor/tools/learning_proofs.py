"""Create admin-only learning proofs. Run from Auditor with the original Temp and audit inputs."""
import hashlib, json, sys
from pathlib import Path
from collections import Counter
from PIL import Image, ImageDraw
import pypdfium2.raw as raw
from restore_pdf_images import generate, original, questions, OUT

TARGET=Path("output/learning")
counts=Counter()

def render(year,doc,index):
    page=doc[index]
    try:
        objects=list(page.get_objects(max_depth=8))
        if year>=2011:
            for obj in objects:
                if obj.type==raw.FPDF_PAGEOBJ_TEXT and raw.FPDFTextObj_GetTextRenderMode(obj.raw)==2:
                    if not raw.FPDFTextObj_SetTextRenderMode(obj.raw,0) or raw.FPDFTextObj_GetTextRenderMode(obj.raw)!=0:
                        raise RuntimeError('text mode')
                    counts['strokes']+=1
        image=page.render(scale=2).to_pil().convert('RGB')
        if year==2007 and index==len(doc)-1:
            # The key starts on the last question page.
            t=page.get_textpage()
            k=t.get_text_range().rfind('정답')
            if k<0:raise ValueError('Missing key heading')
            top=int((page.get_height()-t.get_charbox(k)[3])*2)-6
            ImageDraw.Draw(image).rectangle((0,top,image.width,image.height),fill='white')
            t.close()
        return image
    finally:
        page.close()

def build(y, only=None):
    counts.clear()
    sha=hashlib.sha256(original(y).read_bytes()).hexdigest()
    folder=TARGET/sha
    if y in (2009,2010,2025):
        from scan_learning import build_scan
        build_scan(folder,OUT/sha,questions(y))
    else:
        generate(y,only=only,out=TARGET,render=render)
        if y==2018:
            from PIL import ImageFont
            f=folder/'16-0.png'
            im=Image.open(f).convert('RGB')
            draw=ImageDraw.Draw(im)
            for z,c in zip([146,316,472,642],'①②③④'):
                draw.rectangle((47,z-2,70,z+17),fill='white')
                draw.text((49,z-5),c,font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',16),fill='black')
            im.save(f)
    if only:return
    (folder/'audit.json').write_text(json.dumps(dict(year=y,status='REVIEW_REQUIRED',changes=counts)))
    print(y,counts,flush=True)

if __name__=='__main__':
    for year in map(int,sys.argv[1:]):build(year)
