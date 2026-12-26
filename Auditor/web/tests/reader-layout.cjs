const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const url=require('node:url').pathToFileURL(require('node:path').resolve('../../Temp/auditor-study.html')).href
;(async()=>{
 const browser=await chromium.launch({channel:'chrome'})
 try{
 for(const [width,height] of [[360,640],[390,844],[1366,768],[1520,820]]){
  const page=await browser.newPage({viewport:{width,height}})
  await page.goto(url)
  const result=await page.evaluate(()=>{
   const rect=s=>document.querySelector(s).getBoundingClientRect()
   let theory=0,quiz=0,first=0,over=0
   for(let i=0;i<lessons.length;i++){
    go('이론',i)
    if(!i)first=[rect('header').height,rect('.study-copy p').top,rect('footer').height]
    if(rect('.study-copy').bottom<=rect('footer').top)theory++
    if(rect('.study-copy p').top>=rect('footer').top||document.documentElement.scrollWidth>innerWidth)over++
    go('문제',i)
    if(rect('.choice:last-of-type').bottom<=rect('footer').top)quiz++
    if(document.documentElement.scrollWidth>innerWidth)over++
   }
   return {first,theory,quiz,over}
  })
  console.log(width,result)
  assert.equal(result.over,0)
  await page.close()
 }
 }finally{await browser.close()}
})()
