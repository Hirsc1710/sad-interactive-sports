// Coordinates relative to torso; viewer-facing, mirror teaching.
export const poses=[
 {name:'Arme hoch',a:[[-.65,-.85],[-.65,-1.45],[.65,-.85],[.65,-1.45]],l:[[-.25,1.05],[-.35,1.75],[.25,1.05],[.35,1.75]]},
 {name:'Arme seitwärts',a:[[-.9,-.35],[-1.45,-.35],[.9,-.35],[1.45,-.35]],l:[[-.3,1.05],[-.5,1.75],[.3,1.05],[.5,1.75]]},
 {name:'Links zeigen',a:[[-.9,-.55],[-1.45,-.8],[.55,.18],[.25,.4]],l:[[-.45,1.02],[-.75,1.65],[.25,1.08],[.3,1.75]]},
 {name:'Rechts zeigen',a:[[-.55,.18],[-.25,.4],[.9,-.55],[1.45,-.8]],l:[[-.25,1.08],[-.3,1.75],[.45,1.02],[.75,1.65]]},
 {name:'Knie hoch – links',a:[[-.65,.05],[-.3,-.25],[.65,.05],[.3,-.25]],l:[[-.72,.38],[-.65,1.1],[.25,1.08],[.3,1.75]]},
 {name:'Knie hoch – rechts',a:[[-.65,.05],[-.3,-.25],[.65,.05],[.3,-.25]],l:[[-.25,1.08],[-.3,1.75],[.72,.38],[.65,1.1]]},
 {name:'Hände zur Hüfte',a:[[-.7,.1],[-.27,.65],[.7,.1],[.27,.65]],l:[[-.28,1.05],[-.4,1.75],[.28,1.05],[.4,1.75]]},
 {name:'Breiter Stand',a:[[-.65,-.05],[-.85,.5],[.65,-.05],[.85,.5]],l:[[-.6,1],[-.85,1.65],[.6,1],[.85,1.65]]}
];
export const routines=[[6,1,0,1,2,3,4,5],[1,2,1,3,0,6,0,7],[4,5,4,5,7,0,7,1],[7,2,3,0,4,5,1,6]];
export const target=(r,beat)=>poses[routines[r][Math.floor(Math.max(0,beat)/2)%8]];
export function joints(p){return [[-.38,-.35],[.38,-.35],...p.a,[ -.24,.65],[.24,.65],...p.l]}
const pairs=[[0,2],[2,3],[1,4],[4,5],[6,8],[8,9],[7,10],[10,11]];
const unit=(a,b)=>{let x=b[0]-a[0],y=b[1]-a[1],n=Math.hypot(x,y);return n>.001?[x/n,y/n]:null};
export function scorePose(lm,p){let ids=[11,12,13,15,14,16,23,24,25,27,26,28];if(!lm||ids.some(i=>!lm[i]||(lm[i].visibility??0)<.5))return null;let actual=ids.map(i=>[lm[i].x,lm[i].y]); // MediaPipe anatomical left/right reversed for viewer-facing model: sort using shoulder x.
if(actual[0][0]>actual[1][0])actual=[actual[1],actual[0],actual[4],actual[5],actual[2],actual[3],actual[7],actual[6],actual[10],actual[11],actual[8],actual[9]];
let ref=joints(p),sum=0;for(let [a,b] of pairs){let u=unit(actual[a],actual[b]),v=unit(ref[a],ref[b]);if(!u||!v)return null;sum+=Math.max(0,(u[0]*v[0]+u[1]*v[1]-.25)/.75)}return Math.round(100*sum/pairs.length)}
export function groupScore(landmarks,p,kids){let scores=landmarks.map(l=>scorePose(l,p)).filter(x=>x!==null).slice(0,kids);return {count:scores.length,quality:scores.length?Math.round(scores.reduce((a,b)=>a+b,0)/scores.length):null,points:Math.round(scores.reduce((a,b)=>a+b,0)/kids)}}
