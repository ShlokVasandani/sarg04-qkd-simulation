const S=require('./sarg_core.js'); const fs=require('fs');
const t0=Date.now(); const lap=n=>console.error(n,((Date.now()-t0)/1000).toFixed(1)+'s'); const out={};
const G=S.GYS;
// V1: per-photon-number yield and QBER, simulation vs closed form, fibre, several L and e_d
out.V1=[];
for(const ed of [0.01,0.033]) for(const L of [0,10,25,50]){
  const p=S.makeParams({preset:'fiber',L,N:6e6,etaB:G.etaB,pd:G.pd,ed,mu:0.74,seed:77,decoy:true});
  const sim=S.simulate(p); const eta=p.eta, YE=S.yieldsA(eta,p.pd,ed);
  for(const n of [1,2]){const b=sim.byN[n]; out.V1.push({ed,L,n,pulses:b.p,Y_sim:b.k/b.p,Y_th:YE.Y[n],E_sim:b.k?b.e/b.k:0,E_th:YE.E[n],kept:b.k});}
}
lap('V1');
// V2: gain and QBER per intensity class, simulation vs closed form
out.V2=[];
for(const ed of [0.01,0.033]) for(const L of [10,25,50]){
  const p=S.makeParams({preset:'fiber',L,N:8e6,etaB:G.etaB,pd:G.pd,ed,mu:0.74,seed:91,decoy:true});
  const sim=S.simulate(p); const YE=S.yieldsA(p.eta,p.pd,ed);
  const ints=[p.mu,p.nu1,p.nu2,0];
  ints.forEach((m,k)=>{const c=sim.cnt[k]; const [Q,EQ]=(function(){let Q=0,EQ=0;for(let n=0;n<24;n++){const w=S.pois(m,n);Q+=YE.Y[n]*w;EQ+=YE.Y[n]*YE.E[n]*w;}return [Q,EQ];})();
    out.V2.push({ed,L,intensity:m,pulses:c.pulses,Q_sim:c.kept/c.pulses,Q_th:Q,QBER_sim:c.kept?c.err/c.kept:0,QBER_th:Q>0?EQ/Q:0});});
}
lap('V2');
// V3: full pipeline vs asymptotic formula, as N grows (fibre 25 km, e_d 1%, mu 0.74)
const fib1={preset:'fiber',L:25,etaB:G.etaB,pd:G.pd,ed:0.01,mu:0.74};
const base=S.makeParams(Object.assign({},fib1,{N:1e6,seed:1}));
const YE=S.yieldsA(base.eta,G.pd,0.01), nus=[base.nu1,base.nu2];
const a=S.rateA(YE,G.f,base.mu,'practical',nus);
out.V3_analytic={mu:base.mu,nus,R:a.R,t1:a.t1,t2:a.t2,ec:a.ec,Q:a.Q,Em:a.Em,fracSecret:(a.t1+a.t2)/a.Q,fracNet:a.R/a.Q};
out.V3=[];
const plan=[[1e6,5],[3e6,5],[1e7,5],[3e7,5],[1e8,3]];
for(const [N,ns] of plan){const R=[];for(let k=1;k<=ns;k++){const p=S.makeParams(Object.assign({},fib1,{N,seed:k*131})); const r=S.pipeline(S.simulate(p),p); R.push(r);}
  const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
  out.V3.push({N,runs:ns,established:R.filter(r=>r.status==='ok').length,frac_mean:mean(R.map(r=>r.frac||0)),final_per_pulse:mean(R.map(r=>r.final))/N,final_mean:mean(R.map(r=>r.final)),sifted:mean(R.map(r=>r.sifted)),qber:mean(R.map(r=>r.qber)),y1ok:R.filter(r=>r.decoy&&r.decoy.Y1<=r.trueY1).length});
  lap('V3 N='+N); fs.writeFileSync('verify_results.json',JSON.stringify(out,null,1));}
// V4: e_d 3.3% at 1e8
const fib2=Object.assign({},fib1,{ed:0.033,mu:0.3});
{const R=[];for(let k=1;k<=2;k++){const p=S.makeParams(Object.assign({},fib2,{N:1e8,seed:k*7})); R.push(S.pipeline(S.simulate(p),p));}
 out.V4=R.map(r=>({status:r.status,qber:r.qber,frac:r.frac||0,final:r.final,reason:r.reason||''})); lap('V4');}
const YE2=S.yieldsA(S.makeParams(Object.assign({},fib2,{N:1e6})).eta,G.pd,0.033); out.V4_analytic=S.rateA(YE2,G.f,0.3,'practical',[0.25*0+0.15,0.02]).R; 
fs.writeFileSync('verify_results.json',JSON.stringify(out,null,1)); console.log('done',((Date.now()-t0)/1000).toFixed(0)+'s');
