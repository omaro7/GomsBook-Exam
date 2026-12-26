const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const url=require('node:url').pathToFileURL(require('node:path').resolve(__dirname,'../dist-private/'+(process.argv[2] || 'software-engineering')+'.html')).href
;(async()=>{
 const browser=await chromium.launch({channel:'chrome'})
 try{
  const page=await browser.newPage()
  page.setDefaultTimeout(4000)
  page.on('pageerror',e=>console.error(e))
  await page.goto(url)
  await page.waitForSelector('.chapterlink')
  assert.equal(await page.locator('.chapterlink').count(),16)
  await page.locator('.chapterlink').nth(1).click()
  await page.getByText('학습완료',{exact:true}).click()
  await page.locator('.actions .primary').click()
  await page.locator('.choice').first().click()
  await page.locator('.quiznav .primary').click()
  await page.waitForSelector('.answerbox')
  assert.equal(await page.locator('.reason').count(),4)
  await page.reload()
  await page.waitForSelector('.complete')
  assert.match(await page.locator('aside small').innerText(),/1\/48/)
  await page.setViewportSize({width:360,height:800})
  for(let i=0;i<16;i++){
    await page.selectOption('.mobilepicker',String(i))
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'chapter '+i)
  }
  await page.emulateMedia({media:'print'})
  assert.equal(await page.locator('.print-only section:visible').count(),16)
  console.log('Reader OK')
 }finally{await browser.close()}
})()
