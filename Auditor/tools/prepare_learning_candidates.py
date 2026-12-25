"""2026 A-form candidate images only: normalize text fill+stroke to fill.
Requires pypdf, PyMuPDF, pypdfium2. Does not certify any image or publish it.
"""
import argparse, io, json, sys, hashlib
from pathlib import Path
from collections import Counter
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NumberObject
import fitz
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'worker'))
from auditor_2026 import extract_profile

def main():
    ap=argparse.ArgumentParser();ap.add_argument('pdf',type=Path);ap.add_argument('questions_json',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
    raw=args.pdf.read_bytes();rows,_,_=extract_profile(raw,args.pdf.name,2026)
    nums={q['questionNo'] for q in json.loads(args.questions_json.read_text(encoding='utf-8-sig')) if q['assets']}
    writer=PdfWriter(clone_from=io.BytesIO(raw));changes=0
    for page in writer.pages:
        stream=page.get_contents()
        if stream is None:continue
        for operands,op in stream.operations:
            if op==b'Tr' and operands and int(operands[0])==2:
                operands[0]=NumberObject(0);changes+=1
        page.replace_contents(stream)
    out=io.BytesIO();writer.write(out)
    doc=fitz.open(stream=out.getvalue(),filetype='pdf');original=fitz.open(stream=raw,filetype='pdf');args.output.mkdir(parents=True,exist_ok=True);report=[]
    for row in rows:
        n=row['number']
        if n not in nums:continue
        src=row['source'];page=doc[src['page']-1];old=original[src['page']-1];l,b,r,t=src['rect_pdf_points'];rect=fitz.Rect(l,page.rect.height-t,r,page.rect.height-b)
        def markers(p):
            return [(chr(ch[0]),span['type']) for span in p.get_texttrace() for ch in span['chars'] if chr(ch[0]) in '①②③④' and rect.contains(fitz.Point(*ch[2]))]
        before=markers(old);after=markers(page)
        if Counter(x[0] for x in after if x[1]==0)!=Counter('①②③④') or any(x[1]==1 for x in after):raise ValueError(f'Q{n} marker normalization failed: {after}')
        path=args.output/f'{row["id"]}-full-candidate.png';page.get_pixmap(matrix=fitz.Matrix(3,3),clip=rect,alpha=False).save(path)
        report.append({'questionId':row['id'],'file':path.name,'sourcePage':src['page'],'strokeMarkersBefore':sum(t==1 for _,t in before),'strokeMarkersAfter':sum(t==1 for _,t in after),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'status':'REVIEW_REQUIRED'})
    (args.output/'candidate-report.json').write_text(json.dumps({'changedTextRenderOperators':changes,'count':len(report),'warning':'Candidates only. Human review required for all marks and full content. No automatic approval.','items':report},ensure_ascii=False,indent=2),encoding='utf-8')
    print('Generated candidates:',len(report),'normalized operators:',changes)
if __name__=='__main__':main()
