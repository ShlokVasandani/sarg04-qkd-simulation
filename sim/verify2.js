const S=require('./sarg_core.js'); const fs=require('fs'); const G=S.GYS; const t0=Date.now(); const out={V12:[]};
const poolN=[3,3];
for(const ed of [0.01,0.033]) for(const L of [0,10,25,50]){
  const acc={byN:{1:{p:0,k:0,e:0},2:{p:0,k:0,e:0}},cnt:[0,1,2].map(()=>({p:0,k:0,e:0}))}; let ints,YE,eta;
  for(let s=1;s<=3;s++){const p=S.makeParams({preset:'fiber',L,N:2e7,etaB:G.etaB,pd:G.pd,ed,mu:0.74,seed:s*1009,decoy:true});
    const sim=S.simulate(p); ints=[p.mu,p.nu1,p.nu2]; eta=p.eta; YE=S.yieldsA(eta,p.pd,ed);
    [1,2].forEach(n=>{for(const f of ['p','k','e'])acc.byN[n][f]+=sim.byN[n][f];});
    [0,1,2].forEach(k=>{acc.cnt[k].p+=sim.cnt[k].pulses;acc.cnt[k].k+=sim.cnt[k].kept;acc.cnt[k].e+=sim.cnt[k].err;});}
  const row={ed,L,photon:[],gain:[]};
  [1,2].forEach(n=>{const b=acc.byN[n]; row.photon.push({n,kept:b.k,Y_sim:b.k/b.p,Y_th:YE.Y[n],E_sim:b.e/b.k,E_th:YE.E[n]});});
  ints.forEach((m,k)=>{let Q=0,EQ=0;for(let n=0;n<24;n++){const w=S.pois(m,n);Q+=YE.Y[n]*w;EQ+=YE.Y[n]*YE.E[n]*w;}const c=acc.cnt[k];
    row.gain.push({mu:m,kept:c.k,pulses:c.p,Q_sim:c.k/c.p,Q_th:Q,QBER_sim:c.e/c.k,QBER_th:EQ/Q});});
  out.V12.push(row); console.error(ed,L,((Date.now()-t0)/1000).toFixed(0)+'s');
}
const p3=S.makeParams({preset:'fiber',L:25,etaB:G.etaB,pd:G.pd,ed:0.033,mu:0.3,N:1e6});
out.V4_analytic={mu:0.3,nu1:p3.nu1,nu2:p3.nu2,R:S.rateA(S.yieldsA(p3.eta,G.pd,0.033),G.f,0.3,'practical',[p3.nu1,p3.nu2])};
fs.writeFileSync('verify2_results.json',JSON.stringify(out,null,1)); console.log('done');
