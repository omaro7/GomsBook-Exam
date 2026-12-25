"""Build reversible display-only corrections from output/reader-baseline.jsonl."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json,re,csv
import numpy as np
from PIL import Image, ImageDraw

out=Path('output/reader')
source=json.loads(Path('api/app/practice_sources.json').read_text())
data=[json.loads(s) for s in Path('output/reader-baseline.jsonl').read_text('ascii').splitlines()]
assert len(data)==2520 and sum(not r[4] for r in data)==640
candidates=json.loads((out/'candidates.json').read_text())
selected=json.loads(Path('tools/reader_selected.json').read_text())
from reader_structured import upgrade
# Display-only transcriptions checked against the v17 HTML and learning images.
reviewed=json.loads(Path('tools/reader_reviewed.json').read_text(encoding='utf8'))
report=[]
words=Counter()
for _,_,stem,labels,*_ in data:
    for text in [stem,*labels]:
        words.update(re.findall(r'[가-힣A-Za-z]{2,}',text))
special=set('정보시스템 소프트웨어 감리법인 프로젝트 관리계획서 요구사항 데이터베이스 사업관리 시스템 정보화 위험관리 설계단계 계획수립 위험분석 시스템개발 한국지능정보사회진흥원 업무수행 수행계획서 기술평가 아키텍처 릴레이션 네트워크 발주기관 적절하지 적합하지 스크럼 스프린트 개발자 변경관리 일치하지 가장 적절한 확인하는 수행하는 하는지를 적절하게 방법으로 적용하기 작업공정 해당하는 마이크로서비스 적절하지 운영체제 성능평가 경우에는 으로서 지체상금율 모니터링'.split())
def normalize(text):
    # Join only across line boundaries; preserve punctuation and technical tokens.
    def boundary(m):
        left,right=m[1],m[2]
        token=left+right
        if token in special or (words[token]>=2 and (words[token]>words[left] or words[token]>words[right])):
            return token
        if re.fullmatch(r'을|를|은|는|이지만|이다|으로|으로서|으로써|에서|에게|와|과|의|인가|하는가|한다|하였다|됩니다|니까|하는데|에서는|이고|하며|하도록|하였을|하는|라고|에|이나|에는|이며|하여|하지|부터|까지|로서|로|에도|되어|하거나|한다면|하도록|하여야|하는지|하는지를',right):
            return token
        return left+' '+right
    s=re.sub(r'([가-힣A-Za-z]+)\n([가-힣A-Za-z]+)',boundary,text.strip())
    s=re.sub(r'([」』)\]])\n(에서|에|을|를|과|이|은|는|의|와|로)',r'\1\2',s)
    s=re.sub(r'\s+',' ',s)
    s=re.sub(r' +([.,?！!」』)])',r'\1',s)
    s=re.sub(r'([「『(]) +',r'\1',s)
    s=re.sub(r'([가-힣]) (한다|하였다|하지|되는|된다|하는|하여|한다면)(?=[ .?]|$)',lambda m:m[1]+m[2] if words[m[1]+m[2]]>=3 else m[0],s)
    return s

def issue(opts):
    if any(not v or re.search(r'[①-⑩□�\ue000-\uf8ff\x00-\x1f]|\[(?:그림|이미지|원문|선택지|수동)|원본 참조|^보기 *\d+$|^선택지 *\d+$',v.replace('\n',' ')) for v in opts):return '누락·특수 문자'
    if len(set(re.sub(r'\s','',v) for v in opts))!=len(opts):return '선택지 중복'
    if any(re.search(r'[{};]|\bSELECT\b|\bFROM\b|\bJOIN\b|[∑√∫≤≥]|(?:\n[^\n]{0,12}){3,}',v,re.I) for v in opts):return '코드·표·수식'
    if any(len(v)>240 for v in opts):return '긴 복합 보기'
    return ''

def prefix(stem):
    first,sep,tail=stem.partition('?')
    if not sep or len(first)<9 or re.search(r'[\ue000-\uf8ff�□]',first):return ''
    tail=tail.strip()
    if tail.startswith(('(단,','(단 ','(단，','(조인','(여기서','(ER','(소수')):
        level=0
        for i,c in enumerate(tail):
            level+=int(c=='(')-int(c==')')
            if not level:return first+'? '+tail[:i+1]
        return ''
    return first+'?'

def fig(y,n,key):
    im=Image.open(Path('output/learning')/source[str(y)]/f'{n}-0.png').convert('L')
    x,t,r,b=candidates[key]
    # Trim remaining lines of the question above the first frame or diagram.
    ink=np.asarray(im)[t:b,x:r]<190
    spans=np.flatnonzero(np.diff(np.r_[0,ink.sum(axis=1)>1,0])).reshape(-1,2)
    if key not in intact:
        for i,(a,z) in enumerate(spans):
            if z-a>34 or ink[a:z].sum(axis=1).max()>ink.shape[1]*.48:
                if i:t+=int((a+spans[i-1][1])/2)
                break
    box=[x,t,r,b]
    return box,im.crop(tuple(box))
intact=set("""2026-10 2026-27 2026-31 2026-33 2026-38 2026-46 2026-47 2026-49 2026-50 2026-53 2026-54 2026-56 2026-69 2026-71 2026-92 2024-1 2024-35 2024-42 2024-45 2024-50 2024-52 2024-56 2024-60 2024-64 2024-70 2024-79 2023-36 2023-59 2023-61 2023-63 2022-59 2022-73 2021-4 2021-34 2021-39 2021-48 2021-50 2021-58 2021-66 2021-73 2020-45 2020-59 2020-68 2020-70 2019-40 2019-59 2019-63 2019-68 2019-71 2019-73 2018-13 2018-28 2018-31 2018-32 2018-39 2018-48 2018-50 2018-53 2018-59 2017-30 2017-46 2017-69 2017-71 2016-40 2016-50 2016-57 2014-71 2013-52 2011-92 2008-32 2008-60 2007-49 2007-58 2007-66 2006-58""".split())
exclude=set()
rows=[];manifest={};images=[]
for y,n,stem,labels,cards,image,code in data:
    k=f'{y}-{n}'
    reason=issue(labels) if labels else '원본 확인 필요'
    oldreason=reason or ('연도별 제한' if y in (2004,2005,2010,2025) else '길이·표시 제한')
    clean=normalize(stem)
    if y in (2004,2005) and clean.startswith('? ') and clean.count('?')==1:clean=clean[2:]+'?'
    choices=[normalize(v) for v in labels]
    if y<=2008 and any(re.search(r'^[A-Z]{2,} [가-힣]|[가-힣] [은는을를] ',v) for v in labels):reason=reason or '어순 확인 필요'
    if not cards and y==2025 and any(re.search(r'[「『].*[」』]{2}|[가-힣] [가-힣] [가-힣] ',v) for v in labels):reason=reason or 'OCR 확인 필요'
    if cards and reason in ('어순 확인 필요','코드·표·수식'):
        reason=''
    if any('그림 선택지' in v or '이미지 참조' in v for v in labels):reason='원본 확인 필요'
    show=not reason
    # Do not rely on an option-only rendering for diagrams or extracted code.
    if reason: image=True
    if y in (2004,2005,2010) and show and clean.startswith('다음 중') and clean.endswith('?') and not re.search(r'다음과|아래|[()]{2}|표와|그림|보기|[\ue000-\uf8ff]|코드|[가-힣] [은는을를] ',clean) and not code:
        image=False
    if re.search(r'[\ue000-\uf8ff�□]',stem):image=True
    item=dict(sig=sha256('\0'.join([stem,*labels]).encode()).hexdigest(),image=image,cards=show)
    if clean!=' '.join(stem.split()):item['text']=clean
    if choices!=[' '.join(s.split()) for s in labels]:item['options']=choices
    if n in selected.get(str(y),[]) and k not in exclude and show and prefix(stem):
        box,crop=fig(y,n,k)
        item.update(box=box,text=normalize(prefix(stem)),image=False)
        (out/'figures').mkdir(exist_ok=True)
        crop.save(out/'figures'/f'{k}.png')
        images.append((k,crop))
    before='번호' if not show else '이미지' if item['image'] else '기본'
    reason=upgrade(k,y,stem,labels,item,reason,normalize)
    if k in reviewed and item['sig']==reviewed[k]['sig']:
        item=reviewed[k]
        reason=''
    show=item['cards']
    report.append([k,before,'번호' if not show else '이미지+카드' if item['image'] else '텍스트+카드',item.get('style',''),','.join(sorted(set(filter(None,item.get('styles',[]))))),reason])
    result='그림·표 분리' if 'box' in item else '원본+카드' if show and item['image'] else '텍스트+카드' if show else '원본 유지'
    rows.append([y,n,'번호만' if not cards else '선택 카드',oldreason if not cards else '',result,reason,int(clean!=' '.join(stem.split())),sum(a!=' '.join(b.split()) for a,b in zip(choices,labels))])
    manifest[k]=item
with (out/'structured.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['문항','기존','변경','본문 자료','선택지 형식','검수 항목'])
    w.writerows(report)
for start in range(0,len(images),36):
    sheet=Image.new('RGB',(1116,792),'#d9e2eb')
    draw=ImageDraw.Draw(sheet)
    for idx,(key,im) in enumerate(images[start:start+36]):
        x=idx%6*186;y=idx//6*132
        im.thumbnail((182,110))
        sheet.paste(im,(x,y+17))
        draw.text((x+2,y+1),key,fill='black')
    sheet.save(out/f'check-{start//36}.png')
for name,subset in [('audit',rows),('image-only',[v for v in rows if v[2]=='번호만'])]:
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream);w.writerow(['연도','문항','기존','기존 제한','변경','검수 항목','본문 공백 보정','보기 보정 수']);w.writerows(subset)
    print(name,Counter(v[4] for v in subset),sum(v[6] for v in subset),sum(v[7] for v in subset))
Path('api/app/reader_layout.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf8')
