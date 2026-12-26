const assert=require('node:assert/strict')
const {chromium}=require('playwright')
async function test(){
 process.env.STUDY_ISOLATED='1'
 assert(process.env.STUDY_TEST_PASSWORD)
 const {createServer}=await import('vite')
 const server=await createServer({configFile:'vite.study.config.ts'})
 let browser,page
 try{
  await server.listen()
  const home=server.resolvedUrls.local[0]
  browser=await chromium.launch({channel:'chrome'})
  page=await browser.newPage({serviceWorkers:'block'})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('response',r=>{if(r.status()>=400 && !r.url().endsWith('/auth/me'))console.log(r.status(),r.url())})
  await page.goto(home)
  await page.fill('input[type=email]','localstudy@example.test')
  await page.fill('input[type=password]',process.env.STUDY_TEST_PASSWORD)
  await page.click('button.study-primary')
  await page.click('.links a[href="/practice/"]')
  await page.waitForSelector('#star')
  assert((await page.innerText('#stem')).trim().length>0)
  const toggle=async()=>{
   const response=page.waitForResponse(r=>r.url().endsWith('/learner/practice')&&r.request().postData()?.includes('"star"'))
   await page.click('#star')
   assert((await response).ok())
  }
  if((await page.innerText('#star')).includes('☆'))await toggle()
  await page.reload()
  await page.waitForSelector('#star')
  assert.match(await page.innerText('#star'),/★/)
  await toggle()
  console.log('login, question, DB persistence PASS')
  await page.goto(home)
  await page.click('.links a[href*="setup"]')
  await page.waitForSelector('#config:visible')
  page.once('dialog',d=>d.accept());await page.click('#start')
  await page.waitForFunction(()=>document.querySelector('#star').hidden && !document.querySelector('article').hidden)
  await page.goto(home)
  await page.getByText(/모의고사 진행 중/).first().waitFor()
  console.log('exam start and resume PASS')
  for(const width of [360,390,1280]){
   await page.setViewportSize({width,height:800})
   await page.click('a[href="/auditor/theory/"]')
   await page.locator('.toc button').nth(42).click()
   assert.match(await page.innerText('#main'),/제5조/)
   if(width===360)await page.click('.completion-toggle')
   assert.match(await page.innerText('#stat'),/1\/59/)
   await page.click('.mode-switch')
   await page.locator('.choice').nth(1).click()
   await page.click('.check-answer')
   assert.equal(await page.locator('.choice.sel.correct').count(),1)
   await page.click('#home')
   await page.getByText(/모의고사 진행 중/).first().waitFor()
   console.log(width,'PASS')
  }
  assert.deepEqual(errors,[])
 }catch(e){if(page)console.log(page.url(),(await page.innerText('body')).slice(0,180));throw e}
 finally{await browser?.close();await server.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1})
