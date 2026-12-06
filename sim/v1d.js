const S=require('./sarg_core.js');const G=S.GYS;
for(const L of [25,50]){let Pu=0,K=[0,0,0],P=[0,0,0],Er=[0,0,0];let ints,YE;
 for(let s=0;s<6;s++){const p=S.makeParams({preset:'fiber',L,N:2e7,etaB:G.etaB,pd:G.pd,ed:0.01,mu:0.74,seed:9000+s*6007,decoy:true});const sim=S.simulate(p);ints=[p.mu,p.nu1,p.nu2];YE=S.yieldsA(p.eta,p.pd,0.01);
  [0,1,2].forEach(k=>{K[k]+=sim.cnt[k].kept;P[k]+=sim.cnt[k].pulses;Er[k]+=sim.cnt[k].err;});}
 ints.forEach((m,k)=>{let Q=0,EQ=0;for(let n=0;n<24;n++){const w=S.pois(m,n);Q+=YE.Y[n]*w;EQ+=YE.Y[n]*YE.E[n]*w;}
  const q=K[k]/P[k];console.log('L',L,'mu',m,'kept',K[k],'Q',q.toExponential(3),Q.toExponential(3),'z',((q-Q)/Math.sqrt(Q*(1-Q)/P[k])).toFixed(2),'QBER',(Er[k]/K[k]).toFixed(4),(EQ/Q).toFixed(4),'z',((Er[k]/K[k]-EQ/Q)/Math.sqrt(EQ/Q*(1-EQ/Q)/K[k])).toFixed(2));});}
// nu check
for(const nus of [[0.4,0.1],[0.25,0.05]]){let best=0;for(const mu of [0.5,0.56,0.62,0.74,0.86,1.0,1.1,1.2]){ if(mu<=nus[0])continue; const YE=S.yieldsA(Math.pow(10,0)*G.etaB,G.pd,0.033);const r=S.rateA(YE,G.f,mu,'practical',nus).R;best=Math.max(best,r);} console.log('nus',nus,'best R at L=0 over mu>=0.5',best);}
console.log(JSON.stringify(require('./exp2_results.json').E6.map(x=>[x.nus,x.ed,x.maxkm_practical.toFixed(1)])));
