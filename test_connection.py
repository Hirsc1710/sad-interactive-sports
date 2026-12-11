import asyncio
from aiohttp.test_utils import TestServer,TestClient
from server import app
async def main():
 async with TestClient(TestServer(app)) as c:
  async def post(path,d):
   r=await c.post(path,json=d);assert r.status==200,await r.text();return await r.json()
  a=await post('/room',{});a['role']='trainer';b={'code':a['code'],'role':'display',**await post('/join',{'code':a['code']})}
  async def sync(s,action='',**kw):return await post('/sync',{**s,'action':action,**kw})
  assert all((await sync(a))['roles'].values());print('Raum und Rollen OK')
  await sync(a,'state',points=10,running=True);assert (await sync(b))['state']['points']==10;assert (await sync(b))['state']['running'];print('Punkte und Animation OK')
  for i in range(20):
   probe=f'test-{i}';await sync(a,'state',probe=probe);assert (await sync(b))['state']['probe']==probe;await sync(b,'ack',probe=probe);assert probe in (await sync(a))['acks']
  print('20/20 Ende-zu-Ende-Pakete (HTTP-Clients) OK')
  await sync(b,'manual');assert (await sync(a))['manual']==1;print('Manuelle Antwort OK')
  await sync(b,'leave');assert not (await sync(a))['roles']['display'];await sync(a,'state',points=0,running=False);assert (await sync(b))['state']['points']==0;assert all((await sync(a))['roles'].values());print('Trennung, Wiederanmeldung und Zustand OK')
  r=await c.post('/sync',json={**b,'token':'falsch'});assert r.status==403;print('Sitzungsschutz OK')
asyncio.run(main())
