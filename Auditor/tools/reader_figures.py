"""Locate inline figure candidates in answer-neutral PDF renders. Review before enabling."""
from pathlib import Path
import re,json,sys
import numpy as np
from PIL import Image,ImageDraw
from restore_pdf_images import anchors,questions

out=Path("output/reader")
out.mkdir(exist_ok=True)
sources=json.loads(Path("api/app/practice_sources.json").read_text('utf8'))
boxes={}
thumbs=[]
for y in [2026,*range(2024,2015,-1),2014,2013,2012,2011,2008,2007,2006]:
    qs=questions(y)
    folder=Path('output/learning')/sources[str(y)]
    marks=anchors(y)
    for q in qs:
        n=q["number"]
        key=f'{y}-{n}'
        stem=q["question"]
        if not (re.search('그림|도표|다이어그램|다음 *표|다음과 *같|아래 *표|다음 *조건|스키마|릴레이션|테이블|일정|트리|그래프|행렬|회로|구조도|네트워크|관계도|다음은|데이터베이스',stem) or y==2026 and q['source'].get('visual_review')):continue
        if '?' not in stem:continue
        page=q['source']['page']-1
        (w,h),ms=marks[page]
        if y==2026:
            left,_,right,t=q['source']['rect_pdf_points']
            top=h-t+2
        else:
            _,x,top=min((m for m in ms if m[0]==n),key=lambda m:m[1])
            left,right=((w/2+2,w*.954) if x>w/2 else (w*.046,w/2-2)) if y>=2013 else (w*.055,w*.945)
        first=[m[2] for m in ms if m[0]=='①' and left<m[1]<right and m[2]>top]
        if not first:continue
        end=round((min(first)-top+(5 if w>700 else 4))*2)
        im=Image.open(folder/f'{n}-0.png').convert('L')
        if end>im.height-8 or end<115:continue
        ink=np.array(im)<190
        rows=ink.sum(axis=1)>1
        spans=np.flatnonzero(np.diff(np.r_[0,rows,0])).reshape(-1,2)
        before=[(int(a),int(b)) for a,b in spans if a<end-6 and b-a>=3]
        if len(before)<2:continue
        # End the stem before a diagram/table. Avoid splitting uninterrupted text.
        heights=[b-a for a,b in before[:2]]
        line=max(heights[0],14)
        cut=None
        for j,(a,b) in enumerate(before[1:],1):
            prev=before[j-1][1]
            if b-a>line*1.65 or a-prev>line*.85 or ink[a:b].sum(axis=1).max()>im.width*.45:
                cut=(prev+a)//2
                break
        if cut is None or end-cut<70:continue
        end=min(end-3,im.height)
        band=ink[cut:end]
        if not band.any():continue
        if not (max(b-a for a,b in before)>line*1.55 or band.sum(axis=1).max()>im.width*.45):continue
        xs=np.nonzero(band)[1]
        box=[max(0,int(xs.min())-5),cut,min(im.width,int(xs.max())+6),end]
        boxes[key]=box
        thumbs.append((key,im.crop(tuple(box))))
    print(y,len(boxes),flush=True)
(out/'candidates.json').write_text(json.dumps(boxes))
for start in range(0,len(thumbs),36):
    sheet=Image.new('RGB',(6*186,6*132),'#d9e2eb')
    draw=ImageDraw.Draw(sheet)
    for idx,(key,im) in enumerate(thumbs[start:start+36]):
        x=idx%6*186;y=idx//6*132
        im.thumbnail((182,110))
        sheet.paste(im,(x,y+17))
        draw.text((x+2,y+1),key,fill='black')
    sheet.save(out/f'sheet-{start//36}.png')
