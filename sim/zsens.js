const S=require('./sarg_core.js'); const fs=require('fs'); const G=S.GYS; const out=[]; const t0=Date.now();
const fib1={preset:'fiber',L:25,etaB:G.etaB,pd:G.pd,ed:0.01,mu:0.74};
for(const N of [1e8,1e9]) for(const z of [3,4.75,6.36]){ // one-sided Gaussian tail 1.3e-3, 1e-6, 1e-10
  const R=[]; const ns=N>1e8?1:3;
  for(let k=1;k<=ns;k++){S.setZ(z,z);const p=S.makeParams(Object.assign({},fib1,{N,seed:k*131}));const r=S.pipeline(S.simulate(p),p);R.push(r);}
  out.push({N,z,runs:R.length,established:R.filter(r=>r.status==='ok').length,frac:R.reduce((a,r)=>a+(r.frac||0),0)/R.length,per_pulse:R.reduce((a,r)=>a+(r.final||0),0)/R.length/N});
  fs.writeFileSync('zsens_results.json',JSON.stringify(out,null,1)); console.error(N,z,((Date.now()-t0)/1000).toFixed(0)+'s');}
