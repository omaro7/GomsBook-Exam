"""Display rules for reader_prepare. Never modify the underlying bank."""
import re

# Number of lines before unrelated material on the same PDF page.
ends={}
for count, keys in [
    (1, '2024-72 2024-41 2023-31 2023-43 2023-66 2023-93 2022-8 2022-21 2022-58 2022-83 2022-100 2020-21 2020-34 2020-43 2020-48 2019-21 2016-59'),
    (2, '2024-91 2021-48 2020-61 2020-106 2020-120 2019-11'),
    (3, '2023-37'), (4, '2024-63 2023-100 2021-97 2021-120')
]:
    ends.update(dict.fromkeys(keys.split(),count))

bad=re.compile(r'[\ue000-\uf8ff�□①-⑩]|(?:^|\n)\s*-\s*\d+\s*-$|원본 참조|^image$|^선택지\s*\d+$',re.I)
sql=re.compile(r'^(?:SELECT|INSERT|UPDATE|DELETE|CREATE|GRANT|REVOKE|DROP|ALTER|SET TRANSACTION)\b',re.I)
program=re.compile(r'^(?:public |int |class |void |#include|def |function |InputStream )')
math=re.compile(r'[∑√∫≤≥×÷∪∩∈⊆∧∨→]|[{}].*[{},]|[A-Za-z0-9)]\s*[=<>]\s*[-+(\w]')
def kind(s):
    if sql.match(s) or re.search(r'\b(?:SELECT|GRANT)\b.*;',s,re.I):return 'sql'
    if s.endswith(');') or (program.match(s) and (';' in s or '{' in s)):return 'program'
    if len(s)<130 and s.count('\n')<4 and math.search(s) and not re.search(r'<[a-zA-Z]+>',s):return 'formula'
    return ''

def upgrade(key,y,stem,labels,item,reason,normalize):
    opts=labels.copy()
    if key in ends:
        opts[-1]='\n'.join(opts[-1].splitlines()[:ends[key]]).strip()
    styles=[kind(v) for v in opts]
    safe=opts and all(v.strip() and not bad.search(v) for v in opts) and len(set(''.join(v.split()) for v in opts))==len(opts)
    if not item['cards'] and safe and (key in ends or (
            y>=2009 and y!=2025 and reason=='코드·표·수식' and max(map(len,opts))<=210
            and all(v.count('{')==v.count('}') for v in opts)
            and not any(re.search(r'(\n.{0,7}){3,}',v) for v in opts))):
        item['cards']=True
        reason=''
    if item['cards'] and (key in ends or any(styles)):
        item['options']=[s if style else normalize(s) for s,style in zip(opts,styles)]
        item['styles']=styles
    if not item['image'] or not item['cards'] or not stem or bad.search(stem):
        return reason
    # Keep the original alongside repaired options and ambiguous layouts.
    if key in ends or y<2010 or re.search(r'[\x00-\x08\x0b-\x1f]',stem) or re.search(r'그림|도표|다이어그램|아래|다음\s*(표|그림)|\(\s*\)|㉠|[▢■]',stem.partition('?')[0]):
        return reason
    head,mark,tail=stem.partition('?')
    tail=tail.strip()
    if not mark or len(head)<12 or len(head)>400:return reason
    block=kind(tail)
    # The table and its key markings stay visible in the original.
    if key in ('2026-61','2024-61','2017-54'):
        query=re.search(r'^(?:SELECT|CREATE TABLE)\b',tail,re.M)
        if query:
            item.update(material=tail[query.start():],style='sql')
        return reason
    if block in ('sql','program') and tail.endswith(('}',';')) and tail.count('{')==tail.count('}') and tail.count('(')==tail.count(')') :
        item.update(material=tail,style=block)
        if not re.search(r'그림|다이어그램|릴레이션|테이블|밑줄|다음과 같은 표|다음 데이터|\\d+ +\\d+',head):
            item.update(image=False,text=normalize(head+'?'))
    elif re.match(r'^가\.\s',tail) and not re.search(r'[{};=]|(?:\n.{0,6}){3,}|[Ÿ▶]|가\. .*가\. ',tail):
        parts=re.split(r'(?:^|\s)([가나다라마바사아자차])\.\s+',tail)
        if (3<=len(parts[1::2])<=10 and ''.join(parts[1::2])=='가나다라마바사아자차'[:len(parts)//2]
                and all(2<=len(v.strip())<=170 for v in parts[2::2])
                and not re.search(r'(?<!\S)[가-힣]\.\s', ' '.join(parts[2::2]))):
            item.update(image=False,text=normalize(head+'?'),style='list',
                        material='\n'.join(a+'. '+normalize(b) for a,b in zip(parts[1::2],parts[2::2])))
    elif y in (2010,2025) and (not tail or re.fullmatch(r'\(\d개 선택\)',tail)) and not re.search(
            r'다음 설명|다음의 설명|다음과|다음에서|보기|다음\s*(?:조건|자료|사례|예시|코드|상황|내용)|모두|몇 개|나열|묶|[{}=→]|[가-힣] [은는을를] |[가-힣] [가-힣] [가-힣] ',head
            ) and all(not re.match(r'^(?:가[,.]|\(가\)|[ㄱ-ㅎ]|\d+$)',v) for v in opts) and not any(styles) and not kind(head):
        item.update(image=False,text=normalize(stem))
    return reason
