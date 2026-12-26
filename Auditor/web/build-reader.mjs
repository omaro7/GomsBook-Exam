import {build} from 'vite'
import {mkdir,readFile,writeFile} from 'node:fs/promises'

// Keep the textbook and all question data behind the learner session check.
const {output} = await build({
  build: {
    write:false, target:'es2022',
    rollupOptions:{
      input:'src/software-engineering/Reader.tsx',
      output:{format:'iife',inlineDynamicImports:true}
    }
  }
})
if(output.length!==1 || output[0].type!=='chunk') throw Error('Expected one reader bundle')
const css = await readFile('src/software-engineering/book.css','utf8')
const html = `<!doctype html><html lang="ko"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GomsBook-Exam | 소프트웨어공학</title><style>${css}</style></head>
<body><div id="root"></div><script>${output[0].code}</script></body></html>`
await mkdir('dist-private',{recursive:true})
await writeFile('dist-private/software-engineering.html',html)
