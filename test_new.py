import asyncio
from aiohttp.test_utils import TestServer,TestClient
from server import app
async def main():
 async with TestClient(TestServer(app)) as c:
  async def post(path,d,status=200):
   r=await c.post(path,json=d);assert r.status==status,await r.text();return await r.json() if status==200 else None
  for path in ['/','/engine.js','/library.js','/vision.js','/mobile.js','/offline.js','/sw.js']:
   r=await c.get(path);assert r.status==200,(path,r.status);await r.read()
  a=await post('/room',{});a['role']='trainer';b={'code':a['code'],'role':'display',**await post('/join',{'code':a['code']})}
  for i,t in enumerate(['calibrate','confirm','start','pause','resume','stop','clear']):
   cmd={'id':str(i),'type':t,'config':{'children':20,'id':'duel'}}
   await post('/sync',{**b,'action':'command','command':cmd});assert (await post('/sync',a))['command']==cmd
   await post('/sync',{**b,'action':'command','command':cmd},409)
   await post('/sync',{**a,'action':'commandAck','id':str(i),'message':'OK'});assert (await post('/sync',b))['commandAck']['id']==str(i)
  for n in range(4,21):
   g={'zones':n,'lit':list(range(n)),'remaining':60,'phase':'play','id':'duel','targets':[{'i':i,'kind':'good','label':'⚡','color':'#fff','value':10,'done':False} for i in range(n)],'teams':[20,30],'children':n,'mode':'motion','hits':5,'misses':0,'message':''}
   await post('/sync',{**a,'action':'state','game':g,'points':50,'running':True});assert (await post('/sync',b))['state']['game']==g
  print('7 Dateien erreichbar; 7 Fernbefehle + Quittungen; 17 Zonengrößen synchronisiert')
asyncio.run(main())
