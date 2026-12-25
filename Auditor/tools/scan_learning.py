"""Build neutral learning copies from the unmarked A paper or reset all option typography."""
import re,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import pypdfium2 as pdf
from restore_pdf_images import original,base

def stack(parts):
    w=max(i.width for i in parts)
    out=Image.new('RGB',(w,sum(i.height+12 for i in parts)),'white')
    y=0
    for part in parts:
        out.paste(part,((w-part.width)//2,y))
        y+=part.height+12
    return out

def paragraph(text,w=960):
    font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',26)
    rows=[]
    for line in text.splitlines():
        part=''
        for word in re.findall(r'\S+\s*',line):
            if part and font.getlength(part+word)>w-50:
                rows.append(part.rstrip());part=''
            while font.getlength(word)>w-50:
                if part:rows.append(part);part=''
                rows.append(word[:30]);word=word[30:]
            part+=word
        rows.append(part.rstrip())
    out=Image.new('RGB',(w,20+43*len(rows)),'white')
    draw=ImageDraw.Draw(out)
    for k,row in enumerate(rows):draw.text((18,6+43*k),row,font=font,fill='#121a23')
    return out

def paper09(folder,qs):
    path=next(f for f in Path('Temp').rglob('2009*.pdf') if f!=original(2009))
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='ced85929fca15c703ebc45c57ea9be04fdc55dd31ae61950b464a578b72f313a'
    d=pdf.PdfDocument(path)
    import pypdfium2.raw as raw
    starts=[];cache={}
    for i,p in enumerate(d):
        t=p.get_textpage()
        s=''.join(chr(raw.FPDFText_GetUnicode(t.raw,k)) for k in range(t.count_chars()))
        for m in re.finditer(r'(?<!\d)(\d{1,3})\s*\.',s):
            l,b,r,a=t.get_charbox(m.start())
            if 55<l<61:starts.append((int(m[1]),i,p.get_height()-a-5))
    assert [v[0] for v in starts]==list(range(1,101))
    report={}
    # Keep graphical choices together with the stem when their layout spans pages.
    for j,(n,i,top) in enumerate(starts):
        _,end,stop=starts[j+1] if j+1<len(starts) else (0,i,787)
        parts=[]
        for k in range(i,end+1):
            if k not in cache:
                cache.clear()
                cache[k]=d[k].render(scale=2).to_pil().convert('RGB')
            a=top if k==i else 48
            b=stop if k==end else 788
            if b-a>12:
                crop=cache[k].crop((90,round(a*2),1110,round(b*2)))
                if crop.convert('L').getextrema()[0]<150:parts.append(crop)
        stack(parts).save(folder/f'{n}-0.png',compress_level=2)
        count=0
        if n in (26,35,40):
            boxes={
             26:[(7,x,y,x+184,y+114) for y in (344,460) for x in (82,285)],
             35:[(10,48,590,274,743),(10,282,590,510,743),(11,40,38,225,174),(11,245,38,462,174)],
             40:[(12,48,y,180,y+48) for y in (526,575,623,671)]}
            for count,(pg,l,t,r,b) in enumerate(boxes[n],1):
                d[pg].render(scale=2).to_pil().crop((2*l,2*t,2*r,2*b)).save(folder/f'{n}-{count}.png')
        else:
            for c in qs[n-1]['choices']:
                count+=1
                value=c['text'].replace('image','').strip()
                paragraph(' ①②③④⑤'[count]+'  '+value).save(folder/f'{n}-{count}.png')
        report[n]=[i+1,count]
    d.close()
    return report

def build_scan(folder,src,qs):
    folder.mkdir(exist_ok=True,parents=True)
    y=qs[0]['year']
    if y==2009:
        report=paper09(folder,qs)
    else:
        report=typeset(folder,src,qs,y)
    (folder/'index.json').write_text(json.dumps(report))

def typeset(folder,src,qs,y):
    index=json.loads((src/'index.json').read_text())
    report={}
    figures={int(p.stem.split('_')[1].strip('.')):p for p in Path('Temp').rglob('2025*.png') if len(p.stem.split('_'))==3}
    patches=json.loads((base/'choice-fix/patch.json').read_text('utf8'))
    coords=json.loads((base/'anchors.json').read_text())['2010']
    for q in qs:
        n=q['number']
        values=[c['text'] for c in q['choices']]
        parts=[]
        if y==2010:
            p=q['source']['page']-1
            points=coords[p][1]
            start=next(m[2] for m in points if m[0]==n and m[1]<100)
            ends=[m[2] for m in points if m[0] in ('①', '➀') and m[2]>start]
            cutoff=round(2*(min(ends)-start+1)) if ends else 0
            im=Image.open(src/f'{n}-0.png')
            if n==66:
                values=patches[q['id']]['texts']
                parts.append(paragraph(f"{n}. "+patches[q['id']]['stem']))
            elif 28<cutoff<im.height-8:
                parts.append(im.crop((0,0,im.width,cutoff)))
            else:
                parts.append(paragraph(f"{n}. "+q['question']))
        else:
            parts.append(paragraph(f"{n}. "+re.sub(r'\[그림\s*필요\]','',q['question'])))
            if n in figures:
                fig=Image.open(figures[n]).convert('RGB')
                fig.thumbnail((925,1500))
                parts.append(fig)
            if n==53:
                values=['a1  /  b1  /  c1  /  d1','–  /  b1  /  c2  /  d2','a4  /  b2  /  c3  /  –','–  /  b3  /  c3  /  d3']
                parts.append(paragraph('A  /  B  /  C  /  D'))
            if n==55:
                parts.append(paragraph('기본키: E1은 PK1, E2는 PK2, E1_E2는 (PK1, PK2)'))
                values=['E1(PK1, A1)    E2(PK2, A2, FK1)','E1(PK1, A1, FK2)    E2(PK2, A2)','E1(PK1, A1)    E2(PK2, A2)','E1_E2(PK1, A1, PK2, A2)']
        assert len(values) in (4,5)
        for i,value in enumerate(values,1):
            label=' ①②③④⑤'[i]
            if y==2025 and n in (30,44,45):
                im=Image.open(src/f'{n}-{i}.png')
                if n==30:im=im.crop((0,34,im.width,im.height))
                else:im=im.crop((52 if n==44 else 33,0,im.width,im.height))
                opt=stack([paragraph(label),im])
            else:
                opt=paragraph(label+'  '+re.sub(r'\n-\s*\d+\s*-$','',value.strip()))
            opt.save(folder/f'{n}-{i}.png',compress_level=2)
            parts.append(opt)
        stack(parts).save(folder/f'{n}-0.png',compress_level=2)
        report[n]=[index[str(n)][0],len(values)]
    return report
