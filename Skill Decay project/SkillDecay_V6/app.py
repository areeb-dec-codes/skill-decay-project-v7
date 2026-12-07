import random
from ai_quiz import generate, load_environment
from bank import DATA,pool
import sqlite3, json, secrets, hashlib, hmac, math, os, re
from contextlib import contextmanager
from datetime import date, timedelta
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from http.cookies import SimpleCookie
ROOT=Path(__file__).parent
DB=ROOT/'skilldecay.db'
SCHEMA='''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT,email TEXT UNIQUE,password TEXT,rate REAL DEFAULT .05,threshold INTEGER DEFAULT 65); CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER REFERENCES users(id),expires TEXT); CREATE TABLE IF NOT EXISTS skills(id INTEGER PRIMARY KEY,user_id INTEGER REFERENCES users(id),name TEXT,category TEXT,baseline REAL,last TEXT,frequency INTEGER DEFAULT 0,quiz REAL DEFAULT 0, due TEXT); CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,skill_id INTEGER REFERENCES skills(id) ON DELETE CASCADE,day TEXT,kind TEXT,score REAL);'''
SCHEMA += '''CREATE TABLE IF NOT EXISTS attempts(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,payload TEXT NOT NULL);'''
@contextmanager
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON')
 try:
  yield c; c.commit()
 except BaseException:
  c.rollback(); raise
 finally:
  c.close()
def password(p,s=None):
 s=s or secrets.token_hex(16); return s+':'+hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),600000).hex()
def retention(s,rate):
 days=max(0,(date.today()-date.fromisoformat(s['last'])).days); return round(s['baseline']*math.exp(-rate*days/(1+.12*s['frequency']+.5*s['quiz']/100)),1)
def forecast(s,rate,days):
 return round(retention(s,rate)*math.exp(-rate*days/(1+.12*s['frequency']+.5*s['quiz']/100)),1)
def seed():
 with db() as c:
  c.executescript(SCHEMA)
  for col,typ in [('minutes','INTEGER DEFAULT 0'),('activity',"TEXT DEFAULT ''"),('confidence','REAL')]:
   if col not in [r[1] for r in c.execute('PRAGMA table_info(events)')]:c.execute(f'ALTER TABLE events ADD COLUMN {col} {typ}')
  if not c.execute('SELECT 1 FROM users WHERE email=?',('demo@skill.local',)).fetchone():
   uid=c.execute('INSERT INTO users(name,email,password) VALUES(?,?,?)',('Demo Student','demo@skill.local',password('Demo12345!'))).lastrowid
   for name,cat,days in [(k,k,2+i*3) for i,k in enumerate(DATA)]:
    last=str(date.today()-timedelta(days=days)); sid=c.execute('INSERT INTO skills(user_id,name,category,baseline,last,frequency,quiz,due) VALUES(?,?,?,?,?,?,?,?)',(uid,name,cat,90,last,3,80,str(date.today()+timedelta(days=7-days)))).lastrowid
    c.execute('INSERT INTO events(skill_id,day,kind,score) VALUES(?,?,?,?)',(sid,last,'practice',90))
QUESTIONS={'Programming':[['Which structure uses FIFO?',['Stack','Queue','Tree'],1],['Binary search requires?',['Sorted data','Random data','Duplicates'],0],['Which is a loop?',['if','class','while'],2]],'Mathematics':[['Derivative of x²?',['x','2x','2'],1],['Identity matrix diagonal?',['0','1','2'],1],['Integral of 1 dx?',['x+C','0','1'],0]],'Design':[['Contrast improves?',['Readability','File size','Latency'],0],['Responsive layout adapts to?',['Screen size','Password','Database'],0],['Consistent spacing supports?',['Visual hierarchy','Encryption','Storage'],0]],'Communication':[['Active listening involves?',['Interrupting','Clarifying','Ignoring'],1],['Feedback helps verify?',['Understanding','Bandwidth','Storage'],0],['Clear messages avoid?',['Ambiguity','Structure','Context'],0]]}
class Handler(BaseHTTPRequestHandler):
 def send(self,*a,**k):
  self._out=(a,k)
 def _flush(self,data,status=200,cookie=None,typ='application/json'):
  b=json.dumps(data).encode() if typ=='application/json' else data; self.send_response(status); self.send_header('Content-Type',typ); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Length',str(len(b))); 
  if cookie:self.send_header('Set-Cookie',cookie)
  self.end_headers(); self.wfile.write(b)
 def do_GET(self): self.handle_api(False)
 def do_POST(self): self.handle_api(True)
 def handle_api(self,post):
  self._out=None; self._handle(post)
  if self._out: self._flush(*self._out[0],**self._out[1])
 def _handle(self,post):
  try:
   if self.path=='/' and not post:return self.send((ROOT/'index.html').read_bytes(),typ='text/html; charset=utf-8')
   if self.path=='/app.js' and not post:return self.send((ROOT/'app.js').read_bytes(),typ='application/javascript')
   if self.path=='/style.css' and not post:return self.send((ROOT/'style.css').read_bytes(),typ='text/css')
   if post and self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send({'error':'JSON required'},415)
   if post and int(self.headers.get('Content-Length',0))>100000:return self.send({'error':'Too large'},413)
   d=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0)))) if post else {}; p=self.path
   with db() as c:
    if post and p in ['/api/login','/api/register']:
     email=str(d['email']).strip().lower(); pw=str(d['password']); name=str(d.get('name','')).strip()
     if p.endswith('register'):
      if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or not 1<=len(name)<=80 or not 8<=len(pw)<=128:raise ValueError('Valid name, email and password of 8–128 characters required')
      c.execute('INSERT INTO users(name,email,password) VALUES(?,?,?)',(name,email,password(pw)))
     u=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
     if not u or not hmac.compare_digest(u['password'],password(pw,u['password'].split(':')[0])):return self.send({'error':'Invalid credentials'},401)
     token=secrets.token_hex(32); c.execute('INSERT INTO sessions VALUES(?,?,?)',(token,u['id'],str(date.today()+timedelta(days=7)))); return self.send({'ok':True},cookie=f'sid={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=604800')
    ck=SimpleCookie(self.headers.get('Cookie','')); token=ck['sid'].value if 'sid' in ck else ''; u=c.execute('SELECT users.* FROM users JOIN sessions ON users.id=sessions.user_id WHERE token=? AND expires>?',(token,str(date.today()))).fetchone()
    if not u:return self.send({'error':'Please log in'},401)
    uid=u['id']
    if p=='/api/state' and not post:
     skills=[dict(s) for s in c.execute('SELECT * FROM skills WHERE user_id=?',(uid,))]; events=[dict(e) for e in c.execute('SELECT events.*,skills.name FROM events JOIN skills ON skills.id=events.skill_id WHERE skills.user_id=? ORDER BY day,id',(uid,))]
     for s in skills:s['retention']=retention(s,u['rate'])
     return self.send({'user':{k:u[k] for k in ['name','email','rate','threshold']},'skills':skills,'events':events,'today':str(date.today()),'topics':{k:list(dict.fromkeys(r[0] for r in v)) for k,v in DATA.items()}})
    if not post:return self.send({'error':'Not found'},404)
    if p=='/api/logout':c.execute('DELETE FROM sessions WHERE token=?',(token,));return self.send({'ok':True},cookie='sid=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict')
    if p=='/api/profile':
     name=str(d['name']).strip(); rate=float(d['rate']); threshold=int(d['threshold']);
     if not name or len(name)>80 or not .005<=rate<=.2 or not 20<=threshold<=95:raise ValueError('Invalid settings')
     c.execute('UPDATE users SET name=?,rate=?,threshold=? WHERE id=?',(name,rate,threshold,uid));return self.send({'ok':True})
    s=c.execute('SELECT * FROM skills WHERE id=? AND user_id=?',(d.get('id'),uid)).fetchone()
    if p=='/api/save':
     name=str(d['name']).strip(); cat=d['category']; baseline=float(d['baseline']); last=date.fromisoformat(d['last']); due=date.fromisoformat(d['due']);
     if not name or len(name)>100 or not isinstance(cat,str) or not 1<=len(cat)<=80 or not 0<=baseline<=100 or last>date.today():raise ValueError('Invalid skill details')
     if d.get('id'):
      if not s:return self.send({'error':'Not found'},404)
      c.execute('UPDATE skills SET name=?,category=?,baseline=?,last=?,due=? WHERE id=?',(name,cat,baseline,str(last),str(due),s['id']))
     else:c.execute('INSERT INTO skills(user_id,name,category,baseline,last,due) VALUES(?,?,?,?,?,?)',(uid,name,cat,baseline,str(last),str(due)))
    elif not s:return self.send({'error':'Skill not found'},404)
    elif p=='/api/delete':c.execute('DELETE FROM skills WHERE id=?',(s['id'],))
    elif p=='/api/questions':
     topic=d.get('topic',''); difficulty=d.get('difficulty','Mixed');
     if difficulty=='Adaptive':difficulty='Easy' if s['quiz']<50 else 'Medium' if s['quiz']<=75 else 'Hard'
     category=next((k for k in DATA if k.casefold()==s['category'].strip().casefold()),s['category'])
     rows=pool(category,topic,difficulty)
     if not rows and d.get('difficulty')=='Adaptive':rows=pool(category,topic,'Mixed')
     if s['category'] in QUESTIONS and not topic and difficulty=='Mixed':rows=[(*q,s['category'],'Mixed','Correct answer: '+q[1][q[2]]) for q in QUESTIONS[s['category']]]
     source='Offline question bank'
     if d.get('source')=='AI' or not rows:
      try:
       rows=generate(s['name'],category,str(topic)[:100],difficulty); source='AI generated'
      except ValueError as exc:
       self.log_error('AI quiz failed: %s',exc)
       if not rows:raise
       source='Offline fallback (AI unavailable)' 
     selected=random.sample(rows,min(5,len(rows))); payload=[]
     for q,opts,correct,t,level,explanation in selected:
      order=random.sample(range(len(opts)),len(opts)); payload.append([q,[opts[i] for i in order],order.index(correct),t,level,explanation])
     attempt=secrets.token_hex(24); c.execute('INSERT INTO attempts VALUES(?,?,?,?)',(attempt,uid,s['id'],json.dumps(payload)));return self.send({'attempt':attempt,'questions':[q[:2] for q in payload],'source':source})
    elif p in ['/api/practice','/api/quiz']:
     current=retention(s,u['rate']); score=s['quiz']; freq=s['frequency']; kind='practice'
     if p.endswith('quiz'):
      attempt=c.execute('SELECT * FROM attempts WHERE token=? AND user_id=? AND skill_id=?',(d.get('attempt'),uid,s['id'])).fetchone();
      if not attempt:raise ValueError('Invalid or already submitted quiz')
      qs=json.loads(attempt['payload']); answers=d['answers'];
      if len(answers)!=len(qs) or any(type(a)!=int or not 0<=a<len(q[1]) for a,q in zip(answers,qs)):raise ValueError('Answer every question')
      c.execute('DELETE FROM attempts WHERE token=?',(attempt['token'],)); score=round(100*sum(a==q[2] for a,q in zip(answers,qs))/len(qs),1); baseline=.4*current+.6*score; kind='quiz'
     else:
      minutes=int(d.get('minutes',25)); activity=str(d.get('activity','Revision'))
      if not 1<=minutes<=480 or activity not in ['Revision','Coding','Reading','Exercises']:raise ValueError('Invalid practice details')
      freq+=1;baseline=min(100,current+min(20,minutes*.6))
     c.execute('UPDATE skills SET baseline=?,last=?,frequency=?,quiz=?,due=? WHERE id=?',(baseline,str(date.today()),freq,score,str(date.today()+timedelta(days=7)),s['id']));c.execute('INSERT INTO events(skill_id,day,kind,score,minutes,activity,confidence) VALUES(?,?,?,?,?,?,?)',(s['id'],str(date.today()),kind,score if kind=='quiz' else baseline,minutes if kind=='practice' else 0,activity if kind=='practice' else '',max(0,min(100,float(d.get('confidence',50)))) if kind=='quiz' else None));return self.send({'ok':True,'score':score if kind=='quiz' else baseline,'review':[{'question':q[0],'correct':q[1][q[2]],'selected':q[1][a],'topic':q[3],'explanation':q[5]} for a,q in zip(answers,qs)] if kind=='quiz' else []})
    else:return self.send({'error':'Not found'},404)
    return self.send({'ok':True})
  except (ValueError,KeyError,TypeError,sqlite3.IntegrityError) as e:self.send({'error': 'Email already exists' if isinstance(e,sqlite3.IntegrityError) else str(e)},400)
  except Exception as e: self.log_error('%s',e); self.send({'error':'Server error'},500)
if __name__=='__main__':
 load_environment(); seed(); print('SkillDecay: http://localhost:8000')
 print('AI quiz:', 'GEMINI_API_KEY detected' if os.environ.get('GEMINI_API_KEY','').strip() else 'GEMINI_API_KEY missing (offline bank only)')
 ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()