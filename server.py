import os,secrets,time
from pathlib import Path
from aiohttp import web
ROOT=Path(__file__).parent
rooms={}
CLOUD=os.environ.get("SAD_CLOUD")=="1"
attempts={}

def limit(req,kind,max_count):
    now=time.monotonic()
    # Reverse proxy identity is not trusted; global cap complements secret room tokens.
    key=(kind,req.remote or "unknown")
    times=[t for t in attempts.get(key,[]) if now-t<60]
    if len(times)>=max_count: raise web.HTTPTooManyRequests(text="Zu viele Versuche. Bitte später erneut versuchen.")
    times.append(now);attempts[key]=times
    if len(attempts)>5000:
        for k,v in list(attempts.items()):
            if now-v[-1]>60: attempts.pop(k,None)

TTL=20

def clean():
    now=time.monotonic()
    for code,r in list(rooms.items()):
        if now-r['seen']>3600: del rooms[code]

def active(r,role):
    p=r['peers'].get(role)
    return bool(p and time.monotonic()-p['seen']<TTL)

def snapshot(r):
    return {'version':'1.6','state':r['state'],'roles':{k:active(r,k) for k in ('trainer','display')},'acks':r['acks'][-100:],'manual':r['manual'],'command':r.get('command'),'commandAck':r.get('commandAck')}

async def index(req):
    return web.FileResponse(ROOT/'index.html',headers={'Cache-Control':'no-store, max-age=0'})
async def create(req):
    clean()
    if CLOUD: limit(req,"create",30)
    if len(rooms)>=1000: raise web.HTTPServiceUnavailable()
    code=f'{secrets.randbelow(1000000):06d}'
    while code in rooms: code=f'{secrets.randbelow(1000000):06d}'
    token=secrets.token_urlsafe(24)
    rooms[code]={'peers':{'trainer':{'token':token,'seen':time.monotonic()}},'seen':time.monotonic(),'state':{'points':0,'running':False,'rev':0,'probe':None,'game':None},'acks':[],'manual':0}
    return web.json_response({'code':code,'token':token})
async def join(req):
    if CLOUD: limit(req,"join",60)
    d=await req.json(); r=rooms.get(str(d.get('code')))
    if not r: raise web.HTTPNotFound(text='Raum nicht gefunden')
    if active(r,'display'): raise web.HTTPConflict(text='Handy bereits verbunden. Dort trennen oder neuen Raum erstellen.')
    token=secrets.token_urlsafe(24); r['peers']['display']={'token':token,'seen':time.monotonic()};r['seen']=time.monotonic()
    return web.json_response({'token':token})
async def sync(req):
    d=await req.json();r=rooms.get(str(d.get('code')));role=d.get('role')
    if not r or role not in ('trainer','display'): raise web.HTTPNotFound(text='Raum fehlt')
    p=r['peers'].get(role)
    if not p or not secrets.compare_digest(str(d.get('token','')),p['token']): raise web.HTTPForbidden(text='Sitzung ungültig')
    p['seen']=r['seen']=time.monotonic(); action=d.get('action')
    if action=='leave': p['seen']=-1e9
    elif role=='display' and action=='command':
        cmd=d.get('command')
        if not isinstance(cmd,dict) or cmd.get('type') not in ('start','stop','calibrate','confirm','clear','pause','resume') or not isinstance(cmd.get('id'),str) or len(cmd['id'])>80: raise web.HTTPBadRequest()
        if r.get('command') and r.get('commandAck',{}).get('id')!=r['command']['id']: raise web.HTTPConflict(text='Voriger Befehl noch offen')
        r['command']=cmd
    elif role=='trainer' and action=='commandAck':
        if r.get('command') and d.get('id')==r['command']['id']: r['commandAck']={'id':d['id'],'message':str(d.get('message',''))[:300]}
    elif role=='trainer' and action=='state':
        s=r['state']; points=d.get('points',s['points']); running=d.get('running',s['running']);probe=d.get('probe')
        if type(points)!=int or not 0<=points<=1000000 or type(running)!=bool: raise web.HTTPBadRequest()
        if probe is not None and (not isinstance(probe,str) or len(probe)>80): raise web.HTTPBadRequest()
        game=d.get('game',s.get('game'))
        if game is not None:
            if not isinstance(game,dict) or not {'zones','lit','remaining','phase'}<=set(game) or len(str(game))>6500: raise web.HTTPBadRequest()
            if type(game['zones'])!=int or not 4<=game['zones']<=20: raise web.HTTPBadRequest()
            if not isinstance(game['lit'],list) or len(game['lit'])>game['zones'] or any(type(i)!=int or not 0<=i<game['zones'] for i in game['lit']): raise web.HTTPBadRequest()
            if type(game['remaining'])!=int or not 0<=game['remaining']<=180 or game['phase'] not in ('play','end','pause','calibrate','ready'): raise web.HTTPBadRequest()
        r['state']={'points':points,'running':running,'rev':s['rev']+1,'probe':probe,'game':game}
    elif role=='display' and action=='ack':
        probe=d.get('probe'); s=r['state']
        if isinstance(probe,str) and probe==s['probe'] and probe not in r['acks']: r['acks'].append(probe);r['acks']=r['acks'][-100:]
    elif role=='display' and action=='manual': r['manual']+=1
    return web.json_response(snapshot(r),headers={'Cache-Control':'no-store'})
async def certificate(req):
    if CLOUD: raise web.HTTPNotFound()
    from tls_setup import CERTS
    path=CERTS/'SAD-Lokal.cer'
    if not path.exists(): raise web.HTTPNotFound(text='HTTPS nicht eingerichtet')
    return web.FileResponse(path,headers={'Content-Type':'application/x-x509-ca-cert','Content-Disposition':'attachment; filename="SAD-Lokal.cer"','Cache-Control':'no-store'})
async def asset(req):
    name=req.match_info['name']
    if name not in ('engine.js','vision.js','mobile.js','offline.js','sw.js','library.js','dance.js','dance-core.js'): raise web.HTTPNotFound()
    return web.FileResponse(ROOT/name,headers={'Cache-Control':'no-cache'})
async def health(req):
    return web.json_response({'version':'1.6','mode':'cloud' if CLOUD else 'local'})
app=web.Application(client_max_size=8192);app.add_routes([web.get('/',index),web.get('/dance',lambda req:web.FileResponse(ROOT/'dance.html',headers={'Cache-Control':'no-store'})),web.get('/health',health),web.get('/{name:.*\\.js}',asset),web.get('/SAD-Lokal.cer',certificate),web.post('/room',create),web.post('/join',join),web.post('/sync',sync)])
async def start_tls(app):
    from tls_setup import prepare,local_ip
    ip=local_ip(); app['lan_ip']=ip
    try:
        ctx=prepare(ip)
        app['tls_context']=ctx
    except Exception as e:
        print('HTTPS Vorbereitung fehlgeschlagen:',e,flush=True)
        app['tls_context']=None
if __name__=='__main__':
    import asyncio
    async def serve():
        if CLOUD:
            runner=web.AppRunner(app);await runner.setup()
            await web.TCPSite(runner,"0.0.0.0",int(os.environ.get("PORT","8080"))).start()
            print("SAD 1.6 Cloud bereit; HTTPS durch Hosting-Anbieter",flush=True)
            try: await asyncio.Event().wait()
            finally: await runner.cleanup()
            return
        await start_tls(app)
        runner=web.AppRunner(app);await runner.setup()
        await web.TCPSite(runner,'0.0.0.0',int(os.environ.get('PORT','8080'))).start()
        ip=app['lan_ip'];print(f'Handy / Verbindung: http://{ip}:8080',flush=True)
        if app['tls_context']:
            try:
                await web.TCPSite(runner,'0.0.0.0',8443,ssl_context=app['tls_context']).start()
                print(f'iPad / Kamera: https://{ip}:8443',flush=True)
                print(f'iPad Zertifikat: http://{ip}:8080/SAD-Lokal.cer',flush=True)
            except OSError as e: print('HTTPS Port 8443 nicht verfuegbar:',e,flush=True)
        print('Server laeuft. Fenster geoeffnet lassen.',flush=True)
        try: await asyncio.Event().wait()
        finally: await runner.cleanup()
    try: asyncio.run(serve())
    except KeyboardInterrupt: pass
