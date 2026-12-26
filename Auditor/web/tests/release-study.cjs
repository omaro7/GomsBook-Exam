const assert=require('node:assert/strict')
const {chromium}=require('playwright')
async function run(){
 const browser=await chromium.launch({channel:'chrome'})
 try{
  const page=await browser.newPage({serviceWorkers:'block'})
  page.setDefaultTimeout(10000)
  const base='http://127.0.0.1:18940/auditor/'
  assert.equal((await page.request.get(base+'api/v1/learner/theory/reader.html')).status(),401)
  await page.goto(base)
  await page.fill('input[type=email]','localstudy@example.test')
  await page.fill('input[type=password]',process.env.STUDY_TEST_PASSWORD)
  await page.click('button.study-primary')
  await page.click('a[href$="#calculations"]')
  console.log(page.url(),(await page.innerText('body')).slice(0,100))
  await page.waitForSelector('.mode-switch')
  assert.match(await page.innerText('#main'),/CPM ①/)
  await page.click('.mode-switch')
  await page.locator('.choice').nth(1).click()
  await page.click('.check-answer')
  assert.equal(await page.locator('.choice.sel.correct').count(),1)
  await page.click('#home')
  await page.click('a[href="/auditor/theory/"]')
  assert.equal(await page.locator('.toc button').count(),59)
  console.log('release PASS')
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
