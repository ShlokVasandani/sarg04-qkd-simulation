const S=require('./sarg_core.js'); const fs=require('fs');
const mean=a=>a.reduce((x,y)=>x+y,0)/a.length, sd=a=>{const m=mean(a);return Math.sqrt(a.reduce((s,x)=>s+(x-m)*(x-m),0)/Math.max(1,a.length-1));};
const t0=Date.now(); const lap=n=>console.error(n,((Date.now()-t0)/1000).toFixed(1)+'s'); const out={};
const NS=20;
const sumr=(R,extra)=>{const ok=R.filter(r=>r.status==='ok'); return Object.assign({runs:R.length,established:ok.length,qber_mean:mean(R.map(r=>r.qber)),qber_sd:sd(R.map(r=>r.qber)),eve_mean:mean(R.map(r=>r.eveFrac)),sifted:mean(R.map(r=>r.sifted)),
  final_mean:mean(R.map(r=>r.final)),final_sd:sd(R.map(r=>r.final)),final_se:sd(R.map(r=>r.final))/Math.sqrt(R.length),frac:mean(R.map(r=>r.frac||0)),trueY1:mean(R.map(r=>r.trueY1)),lpY1:mean(R.map(r=>r.decoy?r.decoy.Y1:0)),
  y1_bound_ok:R.filter(r=>r.decoy&&r.decoy.Y1<=r.trueY1).length,secpass:ok.filter(r=>r.secPass).length,reason:[...new Set(R.filter(r=>r.status!=='ok').map(r=>r.reason))].join('; ')},extra);};
const run=(o,n=NS,sm=101)=>{const R=[];for(let k=1;k<=n;k++){const p=S.makeParams(Object.assign({},o,{seed:k*sm})); R.push(S.pipeline(S.simulate(p),p));}return R;};
const fib1={preset:'fiber',L:25,N:1e7,etaB:0.045,pd:1.7e-6,ed:0.01,mu:0.74};
const ATT=['none','intercept','beamsplit','pns','pns_usd4'];
out.E1=ATT.map(a=>sumr(run(Object.assign({},fib1,{attack:a})),{setup:'fibre 25 km, e_d 1%',attack:a})); lap('E1');
const ill={preset:'illus',N:2e6,mu:0.5,ed:0.01};
out.E2=ATT.map(a=>sumr(run(Object.assign({},ill,{attack:a}),NS,211),{setup:'illustrative 520 nm, 1 m',attack:a})); lap('E2');
out.E3=[1e6,3e6,1e7,3e7].map(N=>sumr(run(Object.assign({},fib1,{N}),NS,313),{N})); lap('E3');
out.E4=[['0.25/0.05 (default)',{}],['0.40/0.10',{nu1:0.40,nu2:0.10}],['0.15/0.02',{nu1:0.15,nu2:0.02}],['decoys off',{decoy:false}]].map(([n,o])=>sumr(run(Object.assign({},fib1,o),NS,419),{variant:n})); lap('E4');
out.E5=[['Baseline: GYS, e_d 1%',{}],['+ detector efficiency 10%',{etaB:0.10}],['+ dark counts 1e-7',{pd:1e-7}],['+ both (eta 10%, dark 1e-7)',{etaB:0.10,pd:1e-7}]].map(([n,o])=>sumr(run(Object.assign({},fib1,o),NS,523),{variant:n})); lap('E5');
// analytic checks of the decoy-intensity result
const G=S.GYS, an=[]; for(const nus of [[0.25,0.05],[0.40,0.10],[0.15,0.02]]) for(const ed of [0.033,0.01]) an.push({nus,ed,maxkm_practical:S.maxD(ed,'practical',nus),R25:S.bestA(25,ed,'practical',nus).R});
out.E6=an; lap('E6');
fs.writeFileSync('exp2_results.json',JSON.stringify(out,null,1)); console.log('done',((Date.now()-t0)/1000).toFixed(0)+'s');
