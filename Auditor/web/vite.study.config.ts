import { readFile } from 'node:fs/promises'
import { defineConfig, mergeConfig } from 'vite'
import base from './vite.config'

export default mergeConfig(base, defineConfig({
  server: {
    host: '127.0.0.1',
    proxy: {
      '/auditor/api/': process.env.STUDY_ISOLATED === '1' ? {target:'http://127.0.0.1:18939', rewrite:path=>path.replace(/^[/]auditor[/]api/, '')} : 'http://127.0.0.1:18080',
      '/practice/': process.env.STUDY_ISOLATED === '1' ? 'http://127.0.0.1:18939' : 'http://127.0.0.1:18080'
    }
  },
  plugins: [{
    name: 'local-auditor-study',
    apply: 'serve',
    transformIndexHtml: {
      order: 'pre',
      handler: html => html.replaceAll('src="/auditor/', 'src="/')
    },
    configureServer(server) {
      server.middlewares.use('/auditor/theory/', async (req, res) => {
        if (!['127.0.0.1','::1','::ffff:127.0.0.1'].includes(req.socket.remoteAddress || '')) {
          res.writeHead(403).end()
          return
        }
        try {
          const page = await readFile('../../Temp/auditor-study.html')
          res.writeHead(200, {'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'}).end(page)
        } catch {
          res.writeHead(404).end('Run prepare-study.py first')
        }
      })
    }
  }]
}))
