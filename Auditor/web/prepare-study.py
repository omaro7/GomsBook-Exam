from pathlib import Path
import hashlib
from study_notes import extension
from calculations import calculations
import json
from pypdf import PdfReader

root = Path(__file__).resolve().parents[2]
folder = root / "Temp/GomsBook-Auditor-Study-Codex-Handoff-v0.2.2"
html = (folder / "GomsBook-Auditor-Study-v0.2.2.html").read_text("utf8")
lessons, sources, articles = [
    json.JSONDecoder().raw_decode(html.split(name + "=", 1)[1])[0]
    for name in ("lessons", "sources", "articles")
]
if (len({x["part"] for x in lessons}), len(lessons), len(articles)) != (7, 42, 131):
    raise ValueError("Unexpected v0.2.2 data")
for lesson in lessons:
    if not (len(lesson["why"]) == len(lesson["opts"]) == 4 and lesson["a"] in range(4)):
        raise ValueError(lesson["title"])
if len(sources) != 9 or len({s["hash"] for s in sources}) != 9:
    raise ValueError("Missing or duplicate PDF")
pdfs = {p.name:p for p in (folder / "sources").glob("*.pdf")}
if set(pdfs) != {s["name"] for s in sources}:
    raise ValueError("PDF inventory mismatch")
for s in sources:
    path = pdfs[s["name"]]
    if hashlib.sha256(path.read_bytes()).hexdigest() != s["hash"] or len(PdfReader(path).pages) != s["count"]:
        raise ValueError(path)
if sum(s["count"] for s in sources) != 1391:
    raise ValueError("PDF page count")
for a in articles:
    if not 1 <= a["page"] <= sources[a["source"]-1]["count"]:
        raise ValueError(a["page"])

def replace_once(old, new):
    global html
    if html.count(old) != 1:
        raise ValueError(old)
    html = html.replace(old, new)

extra = extension() + calculations()
if len(extra) != 17 or any(len(x['why']) != 4 or len(x['opts']) != 4 or x['a'] not in range(4) for x in extra):
    raise ValueError('Invalid extension')
replace_once("], sources=", "," + json.dumps(extra, ensure_ascii=False)[1:-1] + "], sources=")
html = html.replace("v0.2.2</", "v0.8.0</")
replace_once("</style>", Path(__file__).with_name("theory.css").read_text("utf8") + "</style>")
replace_once("<header>", '<header><a id="home" hidden href="/auditor/">← 학습 홈</a>')
replace_once("<script>", '<script>if(location.protocol!=="file:")document.getElementById("home").hidden=false;')
replace_once("정답·해설 확인", "정답 및 해설 확인")
replace_once("</style>", """
.panel{overflow-wrap:anywhere}
main:is(.quiz-view,.theory-view){margin-bottom:calc(var(--hud,210px) + 24px)}
footer.study-footer{padding-left:max(12px,env(safe-area-inset-left),calc((100vw - 940px)/2));
padding-right:max(12px,env(safe-area-inset-right),calc((100vw - 940px)/2))}
@media(max-height:480px){header{position:static}footer.study-footer button{padding:5px}}
</style>""")
replace_once("render();</script>", """
new ResizeObserver(()=>document.documentElement.style.setProperty('--hud',$('foot').offsetHeight+'px')).observe($('foot'));
render();</script>""")
replace_once("if(mode==='조문')articleSearch('')", """
if(mode==='조문')articleSearch('');
const favorite = document.querySelector('#main button[onclick^="toggle"][onclick*="fav"]');
if(favorite && ['이론','문제'].includes(mode)) favorite.setAttribute('aria-pressed',saved.fav.includes(idx));
if(mode==='이론'){
  const panel=$('main').querySelector('.panel');
  const copy=document.createElement('div');
  const aside=document.createElement('aside');
  copy.className='study-copy';
  aside.className='study-aside';
  copy.append(...panel.querySelectorAll(':scope > h3, :scope > p'));
  aside.append(...panel.querySelectorAll(':scope > .trap, :scope > .source, :scope > .row:last-child'));
  panel.append(copy,aside);
}
if(mode==='자료'){
  document.querySelectorAll('#main details').forEach((d,i)=>d.querySelector('summary').after(sourceLabel(i)));
}
const box=document.querySelector('#main .source');
if(box){
  for(const ref of l.src.split(';')){
    const match=ref.match(/^(\\d+):([0-9,–]+)/);
    if(!match)continue;
    const id=Number(match[1]);
    const pages=match[2].split(',').map(range=>range.split('–').map(Number));
    const d=document.createElement('details');
    const summary=document.createElement('summary');
    summary.textContent=sourceLabel(id-1)+' · PDF 물리 '+match[2]+'쪽';
    d.append(summary,sources[id-1].name);
    for(const a of articles.filter(a=>a.source===id && pages.some(([lo,hi=lo])=>lo<=a.page && a.page<=hi))){
      const line=document.createElement('p');
      line.textContent='p.'+a.page+' · '+a.text.split(')')[0].slice(0,75)+')';
      d.append(line);
    }
    box.append(d);
  }
}
""")
replace_once("function render(){", """
function sourceLabel(i){
 return ['핵심 · 감리 발주·관리 2022','핵심 · 감리 수행 2022','핵심 · 공공정보화사업관리 2023.02',
 '첨부 고시 · 감리기준 2024.06.27','보충 · 감리점검해설서 2008.03.03','핵심 · 투자관리 2026',
 '보충 · 관리점검 2015.02','첨부 고시 · 구축·운영 2025.01.02','첨부 고시 · 안정성 2026.04.13'][i];
}
function render(){""")
replace_once("자료 1·2·4·5는", "법령은 첨부 고시 4·8·9 기준입니다. 가이드 작성 당시 규정과 구분하세요. 자료 1·2·4·5는")
replace_once("render();</script>", """render();
if(location.hash==='#calculations')go('이론',lessons.findIndex(l=>l.part.startsWith('09 ')));
</script>""")
replace_once('학습 로드맵</h2>', '학습 로드맵</h2><button class="primary" onclick="go(&quot;이론&quot;,47)">CPM · PERT · EVM 계산 심화 →</button>')
out = root / "Temp/auditor-study.html"
out.write_text(html, encoding="utf8")
print(out)
