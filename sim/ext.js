const S=require('./sarg_core.js'); const fs=require('fs'); const G=S.GYS; const t0=Date.now();
const out={runs:[]};
const fib1={preset:'fiber',L:25,etaB:G.etaB,pd:G.pd,ed:0.01,mu:0.74};
const fib2=Object.assign({},fib1,{ed:0.033,mu:0.3});
const plan=[['ed1',fib1,3e8,1],['ed33',fib2,3e8,1],['ed1',fib1,1e9,1],['ed33',fib2,1e9,1],['ed1',fib1,3e8,2]];
for(const [tag,f,N,k] of plan){const p=S.makeParams(Object.assign({},f,{N,seed:k*977})); const r=S.pipeline(S.simulate(p),p);
 out.runs.push({tag,N,seed:k*977,status:r.status,qber:r.qber,frac:r.frac||0,final:r.final,per_pulse:(r.final||0)/N,reason:r.reason||'',secs:(Date.now()-t0)/1000});
 fs.writeFileSync('ext_results.json',JSON.stringify(out,null,1)); console.error(tag,N,((Date.now()-t0)/1000).toFixed(0)+'s');}
console.log('done');
