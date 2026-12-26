export interface Chapter {
 title: string
 refs: string
 intro: string
 sections: [string, string | string[][]][]
 example: string
 audit: string
 trap: string
 questions: {stem:string, options:{text:string,correct:boolean,why:string}[]}[]
}
