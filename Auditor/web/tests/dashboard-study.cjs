const assert = require('node:assert/strict')
const {chromium} = require('playwright')
async function run() {
 const {createServer} = await import('vite')
 const server = await createServer({configFile:'vite.study.config.ts',server:{port:5198}})
 let browser
 try {
  await server.listen()
  const home=server.resolvedUrls.local[0]
  browser=await chromium.launch({channel:'chrome'})
  for(const width of [360,390,1280]){
   const page=await browser.newPage({viewport:{width,height:780},serviceWorkers:'block'})
   page.setDefaultTimeout(30000)
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   const responses={
    me:{username:'test'},questions:{items:[],total:0},
    records:{study:{favorites:[],records:{}},cards:{},history:{events:[],truncated:false}},
    repetition:{today:'',items:[],wrong_ids:[]},
    practice:{years:[2026],latest:{},stars:{},notes:{},reviews:{},now:Date.now()/1000}
   }
   await page.route('**/*',route=>{
    const url=new URL(route.request().url())
    if(url.origin!==new URL(home).origin)return route.abort()
    if(url.pathname.startsWith('/auditor/api/v1/learner/'))return route.fulfill({json:responses[url.pathname.split('/').pop()]})
    if(url.pathname==='/practice/')return route.fulfill({path:'../api/app/practice.html',contentType:'text/html'})
    if(url.pathname==='/practice/2026')return route.fulfill({json:[]})
    return route.continue()
   })
   try {
    await page.goto(home)
    const link=page.locator('a[href="/auditor/theory/"]')
    await link.click()
    await page.waitForURL('**/auditor/theory/')
    assert.equal(await page.locator('.toc button').count(),59)
    await page.locator('.toc button').first().click()
    await page.locator('.completion-toggle').click()
    await page.locator('.mode-switch').click()
    await page.locator('.choice').first().click()
    await page.locator('.check-answer').click()
    for(let i=0;i<2;i++)await page.locator('.mode-switch').click()
    assert.equal(await page.locator('.choice.correct').count(),1)
    await page.goBack()
    await link.click()
    await page.waitForSelector('.toc')
    assert.match(await page.locator('#stat').innerText(),/학습 1\/59/)
    for(const setup of [false,true]){
     await page.goto(home)
     await page.locator(setup?'a[href="/practice/?mode=setup"]':'a[href="/practice/"]').first().click()
     await page.waitForSelector(setup?'#config:visible':'#empty:visible')
    }
    assert.deepEqual(errors,[])
    console.log(width,'PASS')
   }catch(e){console.error(page.url(),errors,(await page.locator('body').innerText()).slice(0,350));throw e}
   finally{await page.close()}
  }
 }finally{await browser?.close();await server.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
