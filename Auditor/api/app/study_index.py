"""Read-only study index. No answer keys or learner records are indexed."""
from collections import Counter, defaultdict
from functools import lru_cache
from math import log, sqrt
from threading import Lock
import re
from sqlalchemy import text
from .practice import rows, reader_text, study_years
from .study_notes import matches

lock=Lock()
noise=re.compile(r'다음(?:중|의|과같은)?|가장|적절하지않은것은|적절한것은|옳지않은것은|옳은것은|거리가먼것은|알맞은것은|설명으로|설명중|대한|대하여|관련된|관한|올바른것은|해당하는것은')

def cleaned(s):
    return noise.sub('',re.sub('[^가-힣a-z0-9]','',s.lower()))

def index(c):
    years=tuple(study_years(c))
    stamp=tuple(c.execute(text("SELECT id,revision,status FROM bank_question ORDER BY id")).all())
    with lock:
        return build(years,stamp)

@lru_cache(maxsize=1)
def build(years,stamp):
    docs={}
    byterm=defaultdict(list)
    postings=defaultdict(list)
    for y in years:
        for n,item in rows(y,with_text=True).items():
            view=reader_text(y,n,item)
            stem=view.get('displayStem') or view['stem']
            labels=(view.get('displayLabels') or view['labels']) if view.get('cards') else []
            body=stem+'\n'+(view.get('material') or '')
            full='\n'.join([body,*labels])
            terms=[t['name'] for t in matches(full)]
            key=f'{y}-{n}'
            for term in terms:byterm[term].append(key)
            lead=cleaned(body)
            features={}
            for value,weight in [(v,0.55) for v in labels]+[(body,1.0)]:
                s=cleaned(value)
                for i in range(len(s)-2):features[s[i:i+3]]=weight
            for t in terms:features['#'+t]=1.6
            for word in features:postings[word].append(key)
            docs[key]=dict(year=y,subject=item['subject'],title=' '.join(stem.split())[:85] or '원본 이미지 문항',
                           terms=terms,vector=features,lead=lead)
    total=len(docs)
    for d in docs.values():
        vector=d['vector']
        for w in vector:
            vector[w]*=log((1+total)/(1+len(postings[w])))
        length=sqrt(sum(v*v for v in vector.values())) or 1
        for w in vector:vector[w]/=length
    return docs,dict(byterm),postings

def similar(data,key):
    docs,byterm,postings=data
    doc=docs[key]
    scores=Counter()
    for word,weight in doc['vector'].items():
        for other in postings[word]:
            if docs[other]['year']!=doc['year']:
                scores[other]+=weight*docs[other]['vector'][word]
    results=[]
    for other,score in scores.most_common():
        d=docs[other]
        common=[t for t in doc['terms'] if t in d['terms']]
        same=len(doc['lead'])>=16 and doc['lead']==d['lead']
        if same and score>=.7:kind='본문 일치 후보'
        elif score>=.23 and sum(1 for w in doc['vector'] if not w.startswith('#') and w in d['vector'])>=4:kind='유사 문항'
        elif common and score>=.035:kind='관련 용어'
        else:continue
        results.append(dict(key=other,kind=kind,common=common,score=round(score*100)))
        if len(results)==8:break
    return results
