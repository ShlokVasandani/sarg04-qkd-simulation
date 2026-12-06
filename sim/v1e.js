const S=require('./sarg_core.js');
function run(o,N,seeds){let K=0,Pn=0;const cnt={};for(const sd of seeds){const p=S.makeParams(Object.assign({preset:'fiber',L:0,N,decoy:false,seed:sd,ed:0,pd:0,etaB:1,mu:0.74},o));const sim=S.simulate(p);K+=sim.cnt[0].kept;Pn+=sim.cnt[0].pulses;}return [K,Pn];}
let [K,P]=run({},5e7,[11,22,33,44]);let Q=0.25*(1-Math.exp(-0.74));console.log('ideal eta=1: Q',K/P,'theory',Q,'z',((K/P-Q)/Math.sqrt(Q*(1-Q)/P)).toFixed(2));
[K,P]=run({etaB:0.045,L:25,pd:1.7e-6,ed:0.01},5e7,[101,202,303,404]);
const G=S.GYS;const p=S.makeParams({preset:'fiber',L:25,etaB:0.045,pd:1.7e-6,ed:0.01,mu:0.74,decoy:false});const YE=S.yieldsA(p.eta,1.7e-6,0.01);let Qt=0;for(let n=0;n<24;n++)Qt+=YE.Y[n]*S.pois(0.74,n);
console.log('fibre25: Q',K/P,'theory',Qt,'z',((K/P-Qt)/Math.sqrt(Qt*(1-Qt)/P)).toFixed(2),'kept',K);
