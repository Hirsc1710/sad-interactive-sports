/* SAD 1.6 – deterministic rules, independent of camera and network. */
(function(root){'use strict';
const games=[
{id:'stars',name:'Sternenjäger',icon:'★',color:'#f9ce56',desc:'Trefft leuchtende Sterne. Goldene Bonussterne wechseln regelmäßig.',skill:'Reaktion, Orientierung',mode:'both'},
{id:'colors',name:'Farbenreaktion',icon:'●',color:'#49e3bc',desc:'Nur Felder der angesagten Farbe treffen. Andere Felder kosten Punkte.',skill:'Selektive Aufmerksamkeit',mode:'both'},
{id:'targets',name:'Zielscheiben',icon:'◎',color:'#ff706f',desc:'Ziele treffen: Zentrum 30, mittlerer Ring 20, Rand 10 Punkte.',skill:'Zielgenauigkeit',mode:'both'},
{id:'duel',name:'Mannschaftsduell',icon:'⚡',color:'#9cc9ff',desc:'Blau gegen Rot. Jede Mannschaft sammelt auf ihrer eigenen Hälfte.',skill:'Teamarbeit',mode:'both'},
{id:'bubbles',name:'Blasenfänger',icon:'◉',color:'#76dcff',desc:'Fang die wandernden Blasen, bevor sie verschwinden.',skill:'Antizipation',mode:'both'},
{id:'challenge',name:'Bewegungs-Challenge',icon:'◆',color:'#80ef93',desc:'Aktiviere möglichst viele verschiedene Felder pro Runde. Wiederholungen zählen nicht.',skill:'Ganzkörperkoordination',mode:'motion'},
{id:'traffic',name:'Ampel-Sprint',icon:'●',color:'#60ef8e',desc:'Bei Grün bewegen, bei Rot stillstehen. Fehler kosten Punkte.',skill:'Impulskontrolle',mode:'motion'},
{id:'sequence',name:'Zahlenjagd',icon:'1',color:'#e4a4ff',desc:'Jede Spielfeldhälfte hat eine Zahlenfolge. Trefft 1, 2, 3 in der richtigen Reihenfolge.',skill:'Gedächtnis, Reaktion',mode:'both'},
{id:'goals',name:'Torjäger',icon:'▣',color:'#eaff9b',desc:'Nur offene Tore treffen. Ein offenes Tor wechselt nach jedem Treffer.',skill:'Schusspräzision',mode:'ball'},
{id:'defense',name:'Torwart-Retter',icon:'✦',color:'#ffae68',desc:'Rette wandernde Gefahrenfelder, bevor ihre Zeit abläuft.',skill:'Reaktion, Raumdeckung',mode:'both'},
{id:'treasure',name:'Schatzsuche',icon:'◆',color:'#fbbf24',desc:'Gold und Edelsteine sammeln, Fallen vermeiden.',skill:'Entscheidung, Orientierung',mode:'both'},
{id:'relay',name:'Team-Staffel',icon:'➜',color:'#77d8ff',desc:'Je Team ein aktives Feld. Nach einem Treffer wandert die Aufgabe zum nächsten Feld.',skill:'Kooperation, Schnelligkeit',mode:'both'}];
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)); const colors=['#ff626d','#4ec6ff','#ffd75e','#65ef9a'];const names=['Rot','Blau','Gelb','Grün'];
function layout(n){let cols=n<=4?2:n<=6?3:4;return {cols,rows:Math.ceil(n/cols)}}
function geometry(n){let {cols,rows}=layout(n);return Array.from({length:n},(_,i)=>({x:(i%cols+.5)/cols,y:(Math.floor(i/cols)+.5)/rows,w:1/cols,h:1/rows}))}
function cell(n,x,y){const {cols,rows}=layout(n);let i=Math.floor(clamp(y,0,.999999)*rows)*cols+Math.floor(clamp(x,0,.999999)*cols);return i<n?i:-1}
function config(c={}){const num=(v,d,a,b)=>Number.isFinite(+v)?clamp(Math.round(+v),a,b):d;let id=games.some(g=>g.id===c.id)?c.id:'stars';let mode=c.mode==='ball'?'ball':'motion';let def=games.find(g=>g.id===id);if(def.mode!=='both')mode=def.mode;return {id,mode,children:num(c.children,15,1,20),duration:num(c.duration,60,15,180),difficulty:num(c.difficulty,2,1,3),sensitivity:num(c.sensitivity,48,20,100),ballColor:['orange','yellow','green','blue','pink','white'].includes(c.ballColor)?c.ballColor:'orange',age:['3-5','6-8','9-12','13+'].includes(c.age)?c.age:'6-8'}}
function create(c,now=0,rng=Math.random){c=config(c);let n=Math.max(4,c.children);if(['duel','sequence','relay'].includes(c.id))n=Math.ceil(n/4)*4;if(c.id==='sequence')n=Math.max(8,n);let g={c,n,points:0,teams:[0,0],phase:'play',start:now,end:now+c.duration*1000,next:now,targets:[],used:new Set(),last:Array(n).fill(-Infinity),hits:0,misses:0,round:0,seq:[1,1],rng,message:'',color:0};refresh(g,now);return g}
function side(g,i){return geometry(g.n)[i].x<.5?0:1}
function shuffle(g,arr){return arr.map(v=>[g.rng(),v]).sort((a,b)=>a[0]-b[0]).map(v=>v[1])}
function target(i,kind='good',label='',color='',value=10){return {i,kind,label,color,value}}
function refresh(g,t){const id=g.c.id,n=g.n,all=Array.from({length:n},(_,i)=>i),pick=shuffle(g,all),k=clamp(Math.ceil(g.c.children*(g.c.difficulty===1?.7:.45)),1,n),period=Math.round([0,4200,3000,2000][g.c.difficulty]*({'3-5':1.4,'6-8':1.1,'9-12':.95,'13+':.85}[g.c.age]));g.round++;g.next=t+period;g.used.clear();g.message='';
if(id==='stars')g.targets=pick.slice(0,k).map((i,j)=>target(i,'good',j===0?'✦':'★',j===0?'#fff09a':'#f9ce56',j===0?20:10));
if(id==='colors'){g.color=Math.floor(g.rng()*4);g.message='Nur '+names[g.color];g.targets=all.map((i,j)=>{let color=(j+g.round)%4;return target(i,color===g.color?'good':'bad','●',colors[color])})}
if(id==='targets')g.targets=pick.slice(0,k).map(i=>target(i,'good','◎','#ff7070'));
if(id==='duel')g.targets=all.map(i=>target(i,'good','⚡',side(g,i)?'#ff6969':'#5ab0ff'));
if(id==='bubbles')g.targets=pick.slice(0,k).map(i=>target(i,'good','◉','#76dcff'));
if(id==='challenge'){g.targets=all.map(i=>target(i,'good','◆','#75ef9c'));g.message='Alle Felder einmal!'}
if(id==='traffic'){let green=g.round%3!==0;g.targets=all.map(i=>target(i,green?'good':'bad',green?'LOS':'STOP',green?'#56e891':'#ff626d'));g.message=green?'GRÜN – bewegen!':'ROT – stillstehen!'}
if(id==='sequence'){g.seq=[1,1];g.targets=[];for(let s=0;s<2;s++){let list=pick.filter(i=>side(g,i)===s).slice(0,3);list.forEach((i,j)=>g.targets.push(target(i,'good',String(j+1),s?'#ff8b89':'#8fc7ff',10)))}g.message='Reihenfolge: 1 → 2 → 3'}
if(id==='goals')g.targets=pick.slice(0,Math.max(1,Math.ceil(k/2))).map(i=>target(i,'good','▣','#d7ff70',20));
if(id==='defense'){g.targets=pick.slice(0,k).map(i=>target(i,'good','✦','#ffae68',15));g.message='Rette alle Gefahrenfelder!'}
if(id==='treasure')g.targets=pick.slice(0,Math.min(n,k+Math.max(1,Math.floor(k/2)))).map((i,j)=>j<k?target(i,'good',j%3?'◆':'★',j%3?'#7cebd5':'#ffd35b',j%3?10:25):target(i,'bad','✕','#ff6666'));
if(id==='relay'){g.targets=[0,1].map(s=>target(pick.find(i=>side(g,i)===s),'good','➜',s?'#ff8b89':'#8fc7ff',15));g.message='Je Team ein Feld – gemeinsam weiter!'}
}
function step(g,t,events=[]){if(g.phase!=='play')return;if(t>=g.end){g.phase='end';return}if(t>=g.next){if(g.c.id==='defense')g.misses+=g.targets.filter(a=>!g.used.has(a.i)).length;refresh(g,t)}const cooldown=[0,850,650,450][g.c.difficulty]*({'3-5':1.3,'6-8':1,'9-12':.9,'13+':.8}[g.c.age]);for(let e of events){let i=e.i;if(!Number.isInteger(i)||i<0||i>=g.n||t-g.last[i]<cooldown)continue;let a=g.targets.find(v=>v.i===i);if(!a)continue;let id=g.c.id,s=side(g,i);if(id==='sequence'&&Number(a.label)!==g.seq[s])continue;if(g.used.has(i)&&!['duel','traffic'].includes(id))continue;g.last[i]=t;if(a.kind==='bad'){g.points=Math.max(0,g.points-5);g.misses++;continue}let value=a.value;if(id==='targets'){let p=geometry(g.n)[i],d=Math.hypot((e.x-p.x)/p.w,(e.y-p.y)/p.h);value=d<.13?30:d<.30?20:10}g.points+=value;g.hits++;g.teams[s]+=value;g.used.add(i);if(id==='sequence')g.seq[s]++;if(id==='relay'||id==='goals'){let candidates=Array.from({length:g.n},(_,j)=>j).filter(j=>!g.targets.some(v=>v.i===j)&&(id!=='relay'||side(g,j)===s));if(candidates.length){let j=shuffle(g,candidates)[0];g.targets=g.targets.filter(v=>v.i!==i);g.targets.push(target(j,'good',a.label,a.color,a.value));g.used.delete(j)}}}}
function snapshot(g,t){return {zones:g.n,lit:g.targets.filter(a=>!g.used.has(a.i)||['duel','traffic'].includes(g.c.id)).map(a=>a.i),remaining:Math.max(0,Math.ceil((g.end-t)/1000)),phase:g.phase,id:g.c.id,targets:g.targets.map(a=>({...a,done:g.used.has(a.i)&&!['duel','traffic'].includes(g.c.id)})),teams:g.teams.slice(),hits:g.hits,misses:g.misses,message:g.message,children:g.c.children,mode:g.c.mode}}
const api={games,config,layout,geometry,cell,create,step,snapshot};if(typeof module!=='undefined')module.exports=api;else root.SAD=api;
})(typeof window==='undefined'?globalThis:window);
