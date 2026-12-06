const S=require('./sarg_core.js');const G=S.GYS;
let P=0,K=0,E=0,zs=[];
for(let s=0;s<6;s++){const p=S.makeParams({preset:'fiber',L:10,N:2e7,etaB:G.etaB,pd:G.pd,ed:0.01,mu:0.74,seed:5000+s*7919,decoy:true});const sim=S.simulate(p);const b=sim.byN[1];P+=b.p;K+=b.k;E+=b.e;
 const YE=S.yieldsA(p.eta,G.pd,0.01);zs.push(((b.k/b.p-YE.Y[1])/Math.sqrt(YE.Y[1]*(1-YE.Y[1])/b.p)).toFixed(2));}
const YE=S.yieldsA(Math.pow(10,-G.alpha*10/10)*G.etaB,G.pd,0.01);
console.log('pooled Y',K/P,YE.Y[1],'z',((K/P-YE.Y[1])/Math.sqrt(YE.Y[1]*(1-YE.Y[1])/P)).toFixed(2),'per-seed z',zs.join(' '),'E',E/K,YE.E[1]);
