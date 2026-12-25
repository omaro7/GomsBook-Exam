type Asset={type:string;optionNo?:number;containsAnswerMark:boolean;path:string};
export default function QuestionMedia({source,jobId,number,option}:{source:Record<string,unknown>;jobId:string;number:number;option?:number}){
 const assets=(Array.isArray(source.assets)?source.assets:[]) as Asset[];
 return <>{assets.map((a,i)=>((option===undefined?a.type!=='OPTION_IMAGE':a.type==='OPTION_IMAGE'&&a.optionNo===option)&&<details key={`${jobId}-${number}-${i}`}><summary>{a.type==='SOURCE_PREVIEW'?'원본 이미지 (정답 표시 포함)':`그림 ${a.optionNo??''} · 관리자 전용`}</summary><p>원본 검토용 · 일반 학습 화면 공개 금지</p><img loading="lazy" style={{maxWidth:'100%',height:'auto'}} src={`/auditor/api/v1/extractions/${jobId}/assets/${number}/${i}`} alt={`문항 ${number} 이미지 ${i+1}`}/></details>))}</>;
}
