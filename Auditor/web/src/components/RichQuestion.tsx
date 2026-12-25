import {useState} from 'react';
import katex from 'katex';
import 'katex/dist/katex.min.css';
import './rich.css';
export type Block={type:'text'|'code'|'math'|'table';text?:string;language?:string;rows?:string[][]};
export type Rich={layout:'BLOCKS'|'FULL_IMAGE';stem:Block[];options:Record<string,Block[]>};
export type Question={id:string;number:number;subject:string;question:string;choices:{number:number;text:string}[];source:Record<string,unknown>};
const tokens=/\b(SELECT|FROM|WHERE|JOIN|LEFT|RIGHT|ON|AS|AND|OR|NOT|EXISTS|GROUP|BY|ORDER|UPDATE|SET|INSERT|INTO|DELETE|CREATE|TABLE|public|private|protected|class|interface|extends|implements|void|int|boolean|char|String|return|if|else|switch|case|break|new|static|def|import|for|while|const|let|function)\b/g;
function MathBlock({value}:{value:string}){let html:string;try{html=katex.renderToString(value,{displayMode:true,throwOnError:true,trust:false,maxExpand:100,maxSize:10});}catch{return <pre>{value}</pre>;}return <div className="rich-math" dangerouslySetInnerHTML={{__html:html}}/>;}
export function Blocks({blocks,fallback}:{blocks?:Block[];fallback:string}){if(!blocks?.length)return <div className="rich-text">{fallback}</div>;return <>{blocks.map((b,i)=>b.type==='table'?<div key={i} className="rich-scroll"><table><tbody>{b.rows?.map((r,j)=><tr key={j}>{r.map((v,k)=>j===0?<th key={k}>{v}</th>:<td key={k}>{v}</td>)}</tr>)}</tbody></table></div>:b.type==='code'?<pre key={i} className="rich-code"><code>{(b.text??'').split(tokens).map((s,k)=>k%2?<span className="rich-keyword" key={k}>{s}</span>:s)}</code></pre>:b.type==='math'?<MathBlock key={i} value={b.text??''}/>:<div key={i} className="rich-text">{b.text}</div>)}</>;}
export default function RichQuestion({item,slots,assetUrl}:{item:Question;slots:string[];assetUrl:(slot:string)=>string}){
 const [selected,setSelected]=useState<number[]>([]);const rich=(item.source.rich_content??{layout:'BLOCKS',stem:[],options:{}}) as Rich;const full=rich.layout==='FULL_IMAGE';
 const image=(slot:string,alt:string)=>slots.includes(slot)?<img className="rich-image" src={assetUrl(slot)} alt={alt}/>:null;
 return <article className="rich-question"><header><strong>{item.number}번</strong> · {item.subject}</header>{full?image('full','문제 및 전체 선택지'): <><Blocks blocks={rich.stem} fallback={item.question}/>{image('question','문제 관련 그림')}</>}{full&& !slots.includes('full')&&<p>학습 이미지가 등록되지 않았습니다.</p>}<fieldset><legend>선택지</legend>{item.choices.map(c=><label className="rich-option" key={c.number}><input type="checkbox" checked={selected.includes(c.number)} onChange={e=>setSelected(old=>e.target.checked?[...old,c.number]:old.filter(n=>n!==c.number))}/><span>{c.number}.</span><div>{!full&&<><Blocks blocks={rich.options?.[String(c.number)]} fallback={slots.includes(`option-${c.number}`)&&/^\[그림 선택지/.test(c.text)?'':c.text}/>{image(`option-${c.number}`,`선택지 ${c.number} 그림`)}</>}</div></label>)}</fieldset><p>미리보기 · 정답 및 채점은 표시하지 않습니다.</p></article>;
}
