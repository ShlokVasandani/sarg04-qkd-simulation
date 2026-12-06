const S=require('./sarg_core.js');const G=S.GYS;
for(const [ed,L] of [[0.01,25],[0.01,50],[0.01,10]]){let P=[0,0],K=[0,0],E=[0,0];
 for(let s=1;s<=4;s++){const p=S.makeParams({preset:'fiber',L,N:3e7,etaB:G.etaB,pd:G.pd,ed,mu:0.74,seed:s*1009,decoy:true});const sim=S.simulate(p);
  [1,2].forEach((n,i)=>{P[i]+=sim.byN[n].p;K[i]+=sim.byN[n].k;E[i]+=sim.byN[n].e;});}
 const YE=S.yieldsA(Math.pow(10,-G.alpha*L/10)*G.etaB,G.pd,ed);
 console.log(ed,L,'n=1 kept',K[0],'Y',(K[0]/P[0]).toExponential(3),YE.Y[1].toExponential(3),'E',(E[0]/K[0]).toFixed(4),YE.E[1].toFixed(4),'se',Math.sqrt(YE.E[1]*(1-YE.E[1])/K[0]).toFixed(4),'| n=2 E',(E[1]/K[1]).toFixed(4),YE.E[2].toFixed(4));}
