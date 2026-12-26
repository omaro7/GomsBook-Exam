import {build} from 'vite'
import {mkdir,readFile,writeFile} from 'node:fs/promises'

// Keep the textbook and all question data behind the learner session check.
for (const [slug,title] of [['software-engineering','소프트웨어공학'],['database','데이터베이스'],['system-architecture','시스템구조'],['security','보안']]) {
const {output} = await build({
  build: {
    write:false, target:'es2022',
    rollupOptions:{
      input:`src/${slug}/Reader.tsx`,
      output:{format:'iife',inlineDynamicImports:true}
    }
  }
})
if(output.length!==1 || output[0].type!=='chunk') throw Error('Expected one reader bundle')
const css = await readFile(slug==='software-engineering' ? 'src/textbook/book.css' : `src/${slug}/book.css`,'utf8')
const html = `<!doctype html><html lang="ko"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GomsBook-Exam | ${title}</title><style>${css}</style></head>
<body><div id="root"></div><script>${output[0].code}</script></body></html>`
await mkdir('dist-private',{recursive:true})
await writeFile(`dist-private/${slug}.html`,html)
}
