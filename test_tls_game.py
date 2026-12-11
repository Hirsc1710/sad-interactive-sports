import asyncio,ssl,tempfile
from pathlib import Path
from aiohttp import web,ClientSession,TCPConnector
from cryptography import x509
from cryptography.hazmat.primitives import serialization
import tls_setup
from server import app
async def main():
 with tempfile.TemporaryDirectory() as d:
  tls_setup.CERTS=Path(d)
  ctx=tls_setup.prepare('127.0.0.1')
  root=x509.load_der_x509_certificate((Path(d)/'SAD-Lokal.cer').read_bytes())
  clientctx=ssl.create_default_context(cadata=root.public_bytes(serialization.Encoding.PEM).decode())
  runner=web.AppRunner(app);await runner.setup()
  http=web.TCPSite(runner,'127.0.0.1',0);https=web.TCPSite(runner,'127.0.0.1',0,ssl_context=ctx)
  await http.start();await https.start()
  aurl='https://127.0.0.1:'+str(https._server.sockets[0].getsockname()[1]);burl='http://127.0.0.1:'+str(http._server.sockets[0].getsockname()[1])
  try:
   async with ClientSession(connector=TCPConnector(ssl=clientctx)) as c:
    async def post(url,path,data):
     async with c.post(url+path,json=data) as r:
      assert r.status==200,await r.text();return await r.json()
    a=await post(aurl,'/room',{});a['role']='trainer';b={'code':a['code'],'role':'display',**await post(burl,'/join',{'code':a['code']})}
    game={'zones':20,'lit':[0,9,19],'remaining':45,'phase':'play'}
    await post(aurl,'/sync',{**a,'action':'state','points':30,'running':True,'game':game})
    result=await post(burl,'/sync',b);assert result['state']['game']==game and result['state']['points']==30
    for i in range(20):
     probe=f'tls-{i}';await post(aurl,'/sync',{**a,'action':'state','probe':probe});assert (await post(burl,'/sync',b))['state']['probe']==probe
     await post(burl,'/sync',{**b,'action':'ack','probe':probe});assert probe in (await post(aurl,'/sync',a))['acks']
    print('HTTPS-Zertifikat validiert, HTTPS-iPad zu HTTP-Handy: 20/20 Pakete, 20-Zonen-Spielzustand und Punkte OK')
  finally: await runner.cleanup()
asyncio.run(main())
