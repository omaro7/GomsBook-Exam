import io, unittest
from PIL import Image
from test_question_bank import BankTest
from test_admin import app
class LearningTest(BankTest):
    def post(self,url,body): return self.client.post(url,json=body,headers=self.header)
    def test_media_lifecycle(self):
        item=self.item(28);item['source']['visual_review']=True;item['choices'][0]['text']='[그림 선택지 1]';self.assertEqual(self.imp(self.job([item])).status_code,200)
        url=self.base+'/2026-028';base=url+'/learning';self.assertEqual(self.post(url+'/status',{'revision':1,'status':'PUBLISHED'}).status_code,422)
        r=self.client.put(base,json={'revision':1,'layout':'FULL_IMAGE'},headers=self.header);self.assertEqual(r.status_code,200,r.text)
        note={'revision':2,'source_checked':True,'no_answer_marks':True,'note':'test review evidence'};self.assertEqual(self.post(base+'/review',note).status_code,422)
        buf=io.BytesIO();Image.new('RGB',(32,32),'white').save(buf,'PNG');raw=buf.getvalue()
        r=self.client.post(base+'/assets/full',data={'revision':2},files={'file':('test.png',raw)},headers=self.header);self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(self.client.get(base+'/assets/full').status_code,200)
        note['revision']=3;self.assertEqual(self.post(base+'/review',{**note,'no_answer_marks':False}).status_code,422);r=self.post(base+'/review',note);self.assertEqual(r.status_code,200,r.text)
        r=self.post(url+'/status',{'revision':4,'status':'PUBLISHED'});self.assertEqual(r.status_code,200,r.text)
        r=self.client.post(base+'/assets/full',data={'revision':5},files={'file':('test.png',raw)},headers=self.header);self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['question']['status'],'DRAFT');self.assertNotIn('learning_review',r.json()['question']['source']);self.assertEqual(self.post(url+'/status',{'revision':6,'status':'PUBLISHED'}).status_code,422)
        app.dependency_overrides.clear();self.assertEqual(self.client.get(base+'/assets/full').status_code,401)
    def test_bad_inputs(self):
        self.imp(self.job([self.item(1)]));base=self.base+'/2026-001/learning'
        self.assertEqual(self.client.put(base,json={'revision':1,'stem':[{'type':'table','rows':[['x'],['a','b']]}]},headers=self.header).status_code,422)
        self.assertEqual(self.client.post(base+'/assets/question',data={'revision':1},files={'file':('x.png',b'not image')},headers=self.header).status_code,422)
        self.assertEqual(self.client.put(base,json={'revision':1,'options':{'99':[{'type':'text','text':'x'}]}},headers=self.header).status_code,422)
        self.assertEqual(self.client.put(base,json={'revision':99},headers=self.header).status_code,409)
for name in list(BankTest.__dict__):
    if name.startswith('test_'):setattr(LearningTest,name,None)
del BankTest
