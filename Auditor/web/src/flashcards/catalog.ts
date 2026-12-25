import {useEffect,useState} from 'react';
import type {Card} from './engine';
export type CatalogState={cards:Card[];loading:boolean;error:string};
import {loadCatalog} from './catalogClient';
export function useCatalog(){const [state,setState]=useState<CatalogState>({cards:[],loading:true,error:''});const [attempt,setAttempt]=useState(0);
 useEffect(()=>{const ac=new AbortController();setState({cards:[],loading:true,error:''});loadCatalog(ac.signal).then(cards=>{if(!ac.signal.aborted)setState({cards,loading:false,error:''})}).catch(e=>{if(!ac.signal.aborted)setState({cards:[],loading:false,error:String(e)})});return()=>ac.abort()},[attempt]);
 return {...state,retry:()=>setAttempt(n=>n+1)};
}
