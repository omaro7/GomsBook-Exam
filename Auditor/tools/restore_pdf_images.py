from pathlib import Path
import re,json,hashlib
import pypdfium2 as pdf,pypdfium2.raw as raw
from PIL import Image
base=Path('output/audit')
def questions(y):return json.loads((base/f'{y}.json').read_text('utf8'))['questions']
def original(y):return next(Path('Temp').rglob(questions(y)[0]['source']['file']))

# 2025 is a scan. Top edges in PDF points, left then right column.
SCAN=["129 285 520","125 330 528","82 266 495","82 266 417 565","82 221 517 658","82 271 535","82 235 388 524 691","","119 382 594","111 438","82 294 470","82 370","82 319 599","82 365 553","82 451","82 465","82 342","82","82","82","129 296 531","110 289 586","82 463","82 347 589","82 509","82 427","82 293 503 676","82 418","82 354 516","82","124 361 471 565","82 202 351 430 625","82 286 463 551","82 208 444 554","82 282 455 682","82 271 365 553","128 372 599","126 455 575","82 255 425 590","82 182 454 604","82 224 365 481","82 302"]
SPECIAL={
 30:[(x,t,x+122,t+108) for t in (555,662) for x in (307,427)],
 44:[(305,t,556,t+54) for t in (239,294,349,404)],
 45:[(305,t,556,t+44) for t in (532,577,622,667)],
 53:[(45,t,294,t+16) for t in (711,726,740,755)],
 55:[(305,t,556,t+45) for t in (388,434,480,526)]}
OUT=Path('output/restored')

def anchors(y):

 d=pdf.PdfDocument(original(y));pages=[]
 for i,p in enumerate(d):
  t=p.get_textpage()
  s=''.join(chr(raw.FPDFText_GetUnicode(t.raw,k)) for k in range(t.count_chars()))
  ms=[]
  for m in re.finditer(r'(?<!\d)(\d{1,3})\s*[.．](?!\d)|[①-⑤➀-➄]',s):
   x,b,r,a=t.get_charbox(m.start())
   ms.append([int(m[1]) if m[1] else m[0].translate(str.maketrans('➀➁➂➃➄','①②③④⑤')),round(x,1),round(p.get_height()-a,1)])
  pages.append([p.get_size(),ms])
 d.close()
 return pages

def generate(y,only=None,*,out=OUT,render=None):
 path=original(y)
 sha=hashlib.sha256(path.read_bytes()).hexdigest()
 dest=out/sha
 dest.mkdir(parents=True,exist_ok=True)
 d=pdf.PdfDocument(path)
 qs=questions(y)
 two=y in (2011,2013) or y>=2014
 cols=2 if two else 1
 marks=[] if y==2025 else anchors(y)
 starts=[]
 if y==2025:
  for i,line in enumerate(SCAN):
   for v in line.split():starts.append((i+2,int(v),len(starts)+1))
 else:
  for q in qs:
   n=q['number'];page=q['source']['page']-1
   (w,h),ms=marks[page]
   if y==2026:
    l,b,r,t=q['source']['rect_pdf_points'];x=l;top=h-t+2
   else:
    _,x,top=min((m for m in ms if m[0]==n),key=lambda m:m[1])
   starts.append((page*cols+int(two and x>w/2),top,n))
 starts.sort()
 assert sorted(a[2] for a in starts)==list(range(1,len(qs)+1))
 cache={}
 def region(c,l,t,r,b):
  page=c//cols
  if page not in cache:
   cache.clear()
   cache[page]=render(y,d,page) if render else d[page].render(scale=2).to_pil().convert('RGB')
  return cache[page].crop(tuple(round(z*2) for z in (l,t,r,b)))
 def combine(parts):
  result=Image.new('RGB',(max(p.width for p in parts),sum(p.height for p in parts)), 'white')
  y0=0
  for p in parts:result.paste(p,(0,y0));y0+=p.height
  return result
 report=json.loads((dest/'index.json').read_text()) if only else {}
 for j,(c,top,n) in enumerate(starts):
  if only and n not in only:continue
  w,h=d[c//cols].get_size()
  margin=5 if w>700 else 4
  left,right=(w/2+2,w*.954) if two and c%2 else (w*.046,w/2-2) if two else (w*.055,w*.945)
  bottom=h*(.965 if y in (2009,2010) else .94)
  if y<=2008:bottom=760
  if y==2025:bottom=777
  end,ny,_=starts[j+1] if j+1<len(starts) else (c,bottom+margin,0)
  b=ny-margin if end==c else bottom
  if y==2026:
   left,_,right,_=qs[n-1]['source']['rect_pdf_points']
  assert b>top,(y,n)
  parts=[region(c,left,top-margin,right,b)]
  if end>c and (y<2014 or (render and y!=2026 and y!=2025 and any(isinstance(m[0],str) and (m[1]>w/2)==bool(end%2) and m[2]<ny-margin for m in marks[end//cols][1]))):
   for col in range(c+1,end+1):
    first=min(v for k,v,_ in starts if k>=0) - 4
    until=ny-margin if col==end else bottom
    if until-first<12:continue
    l,r=((w/2+2,w*.96) if col%2 else (w*.04,w/2-2)) if two else (left,right)
    parts.append(region(col,l,first,r,until))
  full=combine(parts)
  full.save(dest/f'{n}-0.png',compress_level=2)
  boxes=[]
  if y==2025:boxes=SPECIAL.get(n,[])
  elif len(parts)==1:
   opts=sorted([m for m in marks[c//cols][1] if isinstance(m[0],str) and left<m[1]<right and top<m[2]<b],key=lambda m:m[0])
   if ''.join(m[0] for m in opts) in ('①②③④','①②③④⑤'):
    if all(z[2]-a[2]>11 for a,z in zip(opts,opts[1:])):
     boxes=[(left,m[2]-3,right,opts[i+1][2]-3 if i+1<len(opts) else b) for i,m in enumerate(opts)]
    elif len(opts)==4 and all(abs(opts[i][2]-opts[i+1][2])<3 for i in [0,2]) and opts[2][2]-opts[0][2]>12 and all(opts[i+1][1]-opts[i][1]>40 for i in [0,2]):
     boxes=[(left if i%2==0 else m[1]-3,m[2]-3,opts[i+1][1]-3 if i%2==0 else right,opts[i+2][2]-3 if i<2 else b) for i,m in enumerate(opts)]
  if (y,n)==(2026,28):
   boxes=[(left,t,right,t+96) for t in (384,480,576,672)]
  for i,box in enumerate(boxes,1):
   im=region(c,*box)
   if y==2025 and n==53:im=combine([region(c,45,696,294,712),im])
   im.save(dest/f'{n}-{i}.png',compress_level=2)
  report[str(n)]=[c//cols+1,len(boxes)]
 (dest/'index.json').write_text(json.dumps(report))
 d.close()
 print(y,len(report),sum(v[1] for v in report.values()),flush=True)
if __name__=='__main__':
 for y in range(2026,2003,-1):generate(y)
