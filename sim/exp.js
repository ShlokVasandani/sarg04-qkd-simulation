const S=require('./sarg_core.js'); const fs=require('fs');
const mean=a=>a.reduce((x,y)=>x+y,0)/a.length, sd=a=>{const m=mean(a);return Math.sqrt(a.reduce((s,x)=>s+(x-m)*(x-m),0)/Math.max(1,a.length-1));};
const out={}; const t0=Date.now(); const lap=n=>console.error(n,((Date.now()-t0)/1000).toFixed(1)+'s');
const NUS=[0.25,0.05];
const bis=(f,lo,hi)=>{for(let i=0;i<60;i++){const m=(lo+hi)/2; if(f(m)>0) lo=m; else hi=m;} return lo;};
const t1={};
t1.thr1=bis(e=>S.priv1(e),1e-6,0.45); t1.thr2=bis(e=>S.priv2(e),1e-6,0.45);
{const p=S.makeParams({mu:0.05,decoy:false,etaB:1,pd:0,ed:0,lossdB:0,N:4e6,seed:1}); const s=S.simulate(p); t1.sift=s.cnt[0].kept/s.clicks; t1.sift_err=s.cnt[0].err/Math.max(1,s.cnt[0].kept);}
{const p=S.makeParams({mu:0.05,decoy:false,etaB:1,pd:0,ed:0,lossdB:0,N:4e6,seed:2,attack:'intercept'}); const s=S.simulate(p); t1.ir_qber=s.cnt[0].err/s.cnt[0].kept;}
t1.usd_pair=[1,2,3,4].map(k=>S.usdPair(k)); t1.usd4=[1,2,3,4,5].map(k=>S.USD4[k]);
t1.ed_to_qber=[0.01,0.033,0.05].map(e=>[e,2*e/(1+2*e)]);
t1.maxD_ed33_ideal2=S.maxD(0.033,'ideal2',NUS); t1.maxD_ed33_ideal1=S.maxD(0.033,'ideal1',NUS);
t1.maxD_ed33_practical=S.maxD(0.033,'practical',NUS); t1.maxD_ed33_nodecoy=S.maxD(0.033,'nodecoy',NUS);
out.T1=t1; lap('T1');
const ATT=['none','intercept','beamsplit','pns','pns_usd4']; const t2=[];
for(const [label,base] of [['illustrative 520 nm, 1 m',{preset:'illus',N:2e6,mu:0.5,ed:0.01}],['fibre 25 km GYS',{preset:'fiber',L:25,N:1e7,mu:0.76,etaB:0.045,pd:1.7e-6,ed:0.033}]]){
  for(const a of ATT){const R=[]; for(let k=1;k<=10;k++){const p=S.makeParams(Object.assign({},base,{attack:a,seed:k*101})); const s=S.simulate(p); R.push(S.pipeline(s,p));}
    const ok=R.filter(r=>r.status==='ok');
    t2.push({setup:label,attack:a,runs:R.length,established:ok.length,qber_mean:mean(R.map(r=>r.qber)),qber_sd:sd(R.map(r=>r.qber)),eve_mean:mean(R.map(r=>r.eveFrac)),eve_sd:sd(R.map(r=>r.eveFrac)),
      sifted:mean(R.map(r=>r.sifted)),final_mean:mean(R.map(r=>r.final)),final_sd:sd(R.map(r=>r.final)),secpass:ok.filter(r=>r.secPass).length,reason:[...new Set(R.filter(r=>r.status!=='ok').map(r=>r.reason))].join('; ')});}
}
out.T2=t2; lap('T2');
const G0=S.GYS, base={ed:0.033,G:G0,nus:NUS};
const variants=[
 ['Baseline (GYS fibre, e_d 3.3%)',{}],
 ['Better alignment: e_d 3.3% to 1%',{ed:0.01}],
 ['Detector efficiency 4.5% to 10%',{G:{...G0,etaB:0.10}}],
 ['Detector efficiency 4.5% to 20%',{G:{...G0,etaB:0.20}}],
 ['Dark counts 1.7e-6 to 1e-7',{G:{...G0,pd:1e-7}}],
 ['Reconciliation f 1.22 to 1.05',{G:{...G0,f:1.05}}],
 ['Lower-loss fibre 0.21 to 0.17 dB/km',{G:{...G0,alpha:0.17}}],
 ['Decoy intensities 0.25/0.05 to 0.40/0.10',{nus:[0.40,0.10]}],
 ['Decoy intensities 0.25/0.05 to 0.15/0.02',{nus:[0.15,0.02]}],
 ['Combined: e_d 1%, eta 10%, dark 1e-7, f 1.05',{ed:0.01,G:{...G0,etaB:0.10,pd:1e-7,f:1.05}}],
];
const t3=[];
for(const [name,o] of variants){const c=Object.assign({},base,o); const row={variant:name};
  for(const mode of ['ideal2','practical','nodecoy']){row['maxkm_'+mode]=S.maxD(c.ed,mode,c.nus,c.G);
    for(const L of [25,50]){const b=S.bestA(L,c.ed,mode,c.nus,c.G); row[`rate${L}_${mode}`]=b.R; row[`mu${L}_${mode}`]=b.mu;}}
  t3.push(row);}
out.T3=t3; lap('T3');
out.T4=[0.005,0.01,0.02,0.033,0.05,0.07].map(ed=>({ed,ideal2:S.maxD(ed,'ideal2',NUS),ideal1:S.maxD(ed,'ideal1',NUS),practical:S.maxD(ed,'practical',NUS),nodecoy:S.maxD(ed,'nodecoy',NUS)})); lap('T4');
out.T5=[0,10,25,50,75,90,100].map(L=>({L,ideal2:S.bestA(L,0.033,'ideal2',NUS).R,ideal1:S.bestA(L,0.033,'ideal1',NUS).R,practical:S.bestA(L,0.033,'practical',NUS).R,nodecoy:S.bestA(L,0.033,'nodecoy',NUS).R})); lap('T5');
const fib={preset:'fiber',L:25,N:1e7,etaB:0.045,pd:1.7e-6,ed:0.033,mu:0.76};
const mc=[
 ['Decoys on, mu 0.76 (baseline)',{}],['Decoys off, mu 0.76',{decoy:false}],
 ['Decoys on, mu 0.30',{mu:0.30}],['Decoys on, mu 0.50',{mu:0.50}],['Decoys on, mu 1.00',{mu:1.0}],
 ['Decoys on, e_d 1%',{ed:0.01}],['Decoys on, eta 10%',{etaB:0.10}],['Decoys on, dark 1e-7',{pd:1e-7}],
 ['Decoys on, nu 0.40/0.10',{nu1:0.40,nu2:0.10}],['Decoys on, nu 0.15/0.02',{nu1:0.15,nu2:0.02}],
 ['Combined: decoys, e_d 1%, eta 10%, dark 1e-7',{ed:0.01,etaB:0.10,pd:1e-7}],
];
const t6=[];
for(const [name,o] of mc){const R=[]; for(let k=1;k<=5;k++){const p=S.makeParams(Object.assign({},fib,o,{seed:k*977})); const s=S.simulate(p); R.push(S.pipeline(s,p));}
  t6.push({variant:name,established:R.filter(r=>r.status==='ok').length,runs:R.length,qber:mean(R.map(r=>r.qber)),sifted:mean(R.map(r=>r.sifted)),frac:mean(R.map(r=>r.frac||0)),final_mean:mean(R.map(r=>r.final)),final_sd:sd(R.map(r=>r.final)),final_per_pulse:mean(R.map(r=>r.final))/fib.N});}
out.T6=t6; lap('T6');
const t7=[]; for(const N of [1e6,3e6,1e7,3e7]){const R=[]; for(let k=1;k<=5;k++){const p=S.makeParams(Object.assign({},fib,{N,seed:k*313})); const s=S.simulate(p); R.push(S.pipeline(s,p));}
  t7.push({N,established:R.filter(r=>r.status==='ok').length,runs:5,frac:mean(R.map(r=>r.frac||0)),final_mean:mean(R.map(r=>r.final)),final_per_pulse:mean(R.map(r=>r.final))/N});}
out.T7=t7; lap('T7');
fs.writeFileSync('exp_results.json',JSON.stringify(out,null,1));
console.log('done',((Date.now()-t0)/1000).toFixed(0)+'s');
