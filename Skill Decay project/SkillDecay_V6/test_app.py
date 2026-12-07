import unittest,tempfile,threading,json,urllib.request,urllib.error,http.cookiejar
from pathlib import Path
import app
class Test(unittest.TestCase):
 def test_workflow(self):
  with tempfile.TemporaryDirectory() as t:
   old=app.DB;app.DB=Path(t)/'test.db';app.seed();server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
   try:
    base='http://127.0.0.1:'+str(server.server_port);client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def req(p,d=None,status=200):
     r=urllib.request.Request(base+'/api/'+p,data=None if d is None else json.dumps(d).encode(),headers={'Content-Type':'application/json'}); 
     try: res=client.open(r)
     except urllib.error.HTTPError as e:res=e
     self.assertEqual(res.code,status);return json.load(res)
    req('state',status=401);req('login',{'email':'demo@skill.local','password':'wrong'},401);req('login',{'email':'demo@skill.local','password':'Demo12345!'});s=req('state');self.assertEqual(len(s['skills']),6);foreign=s['skills'][0]['id'];req('logout',{});req('register',{'name':'Tester','email':'test@example.com','password':'Password123'});self.assertEqual(req('state')['skills'],[]);req('delete',{'id':foreign},404);d={'name':'Python','category':'Programming','baseline':80,'last':s['today'],'due':s['today']};req('save',d);sid=req('state')['skills'][0]['id'];req('save',{**d,'id':sid,'name':'Python updated'});self.assertEqual(req('state')['skills'][0]['name'],'Python updated');self.assertEqual(req('practice',{'id':sid})['score'],95);a=req('questions',{'id':sid});self.assertEqual(len(a['questions']),3); correct={q[0]:q[1][q[2]] for q in app.QUESTIONS['Programming']}; answers=[q[1].index(correct[q[0]]) for q in a['questions']];req('quiz',{'id':sid,'attempt':a['attempt'],'answers':[3,4,5]},400);req('quiz',{'id':sid,'attempt':a['attempt'],'answers':[-1,0,0]},400);self.assertEqual(req('quiz',{'id':sid,'attempt':a['attempt'],'answers':answers})['score'],100);req('quiz',{'id':sid,'attempt':a['attempt'],'answers':answers},400);req('quiz',{'id':sid,'answers':[]},400);req('profile',{'name':'New name','rate':.1,'threshold':70});self.assertEqual(req('state')['user']['name'],'New name');self.assertEqual(len(req('state')['events']),2);req('delete',{'id':sid});self.assertEqual(req('state')['events'],[]);req('logout',{});req('state',status=401)
   finally:server.shutdown();server.server_close();app.DB=old
 def test_decay(self):
  from datetime import date,timedelta
  s={'baseline':90,'last':str(date.today()-timedelta(days=10)),'frequency':0,'quiz':0};self.assertLess(app.retention(s,.05),90);a=app.retention(s,.05);s['frequency']=5;self.assertGreater(app.retention(s,.05),a)
if __name__=='__main__':unittest.main()