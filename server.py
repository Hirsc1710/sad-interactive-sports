from aiohttp import web
from pathlib import Path
import json, os, re
root=Path(__file__).parent
rooms={}
async def signal(request):
 ws=web.WebSocketResponse(max_msg_size=600000,heartbeat=15); await ws.prepare(request)
 key=role=None
 try:
  async for msg in ws:
   if msg.type==web.WSMsgType.TEXT:
    try:d=json.loads(msg.data)
    except ValueError:continue
    if not isinstance(d,dict):continue
    if d.get('type')=='join' and key is None:
     k,r=d.get('room'),d.get('role')
     if not isinstance(k,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,64}',k) or r not in ('trainer','display'):
      await ws.send_json({'type':'error','message':'Raumschlüssel: 8–64 Buchstaben/Ziffern, - oder _'});continue
     room=rooms.setdefault(k,{})
     if r in room:await ws.send_json({'type':'error','message':'Diese Rolle ist bereits verbunden'});continue
     key,role=k,r;room[r]=ws
     for s in room.values():await s.send_json({'type':'paired' if len(room)==2 else 'waiting'})
    elif key and d.get('type') in ('ping','pong','offer','answer','ice'):
     other=rooms.get(key,{}).get('display' if role=='trainer' else 'trainer')
     if other and not other.closed:await other.send_json(d)
   elif msg.type==web.WSMsgType.BINARY and key and role=='trainer':
    other=rooms.get(key,{}).get('display')
    if other and not other.closed and len(msg.data)<=500000:await other.send_bytes(msg.data)
 finally:
  if key:
   room=rooms.get(key,{})
   if room.get(role) is ws:room.pop(role,None)
   for s in room.values():
    if not s.closed:await s.send_json({'type':'left'})
   if not room:rooms.pop(key,None)
 return ws
async def home(request):return web.FileResponse(root/'index.html',headers={'Cache-Control':'no-cache'})
async def health(request):return web.json_response({'ok':True,'version':'8.4'})
async def static(request):
 name=request.match_info['name'];allowed={'index.html','koerperspiele.html','projection.html','rtc.js','manifest.json','service-worker.js','icon-192.png','icon-512.png'}
 if name not in allowed:raise web.HTTPNotFound()
 return web.FileResponse(root/name,headers={'Cache-Control':'no-cache'})
app=web.Application();app.router.add_get('/signal',signal);app.router.add_get('/health',health);app.router.add_get('/',home);app.router.add_get('/{name}',static)
if __name__=='__main__':web.run_app(app,host='0.0.0.0',port=int(os.environ.get('PORT','8080')))
