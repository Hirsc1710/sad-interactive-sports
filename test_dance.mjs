import fs from 'node:fs';import assert from 'node:assert/strict';
const {poses,routines,target,joints,scorePose,groupScore}=await import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync('dance-core.js')).toString('base64'));
const ids=[11,12,13,15,14,16,23,24,25,27,26,28];
function make(p){let a=Array(33).fill(null);joints(p).forEach((q,i)=>a[ids[i]]={x:q[0],y:q[1],visibility:1});return a}
for(let r=0;r<4;r++)for(let b=0;b<100;b++)assert(poses.includes(target(r,b)));
for(let p of poses){assert.equal(scorePose(make(p),p),100);for(let n=1;n<=20;n++){let g=groupScore(Array.from({length:n},()=>make(p)),p,n);assert.deepEqual(g,{count:n,quality:100,points:100})}}
assert.equal(groupScore([],poses[0],20).points,0);assert.equal(groupScore([make(poses[0])],poses[0],20).points,5);assert(scorePose(make(poses[0]),poses[1])<100);console.log('4 Choreografien, 8 Zielhaltungen, 160 Gruppengrößen/Haltungs-Kombinationen, fehlende Personen und Fehlhaltung geprüft.');
