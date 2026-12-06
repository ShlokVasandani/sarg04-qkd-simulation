"use strict";
// Model code copied from the published SARG04 Lab page (maths, LP, analytic model, Monte-Carlo, post-processing). UI code omitted.
const LN2=Math.LN2, SQ=Math.SQRT1_2;
const h2=x=>(x<=0||x>=1)?0:-(x*Math.log(x)+(1-x)*Math.log(1-x))/LN2;
const ent=p=>p.reduce((s,v)=>v>0?s-v*Math.log(v)/LN2:s,0);
const FACT=[1];for(let i=1;i<40;i++)FACT[i]=FACT[i-1]*i;
const pois=(m,n)=>Math.exp(-m)*Math.pow(m,n)/FACT[n];
function priv1(e){ if(e<=0) return 1; if(e>=0.4) return 0; return Math.max(0,1-(ent([1-2*e,e/2,e/2,e])-h2(e))); }
function phase2(e){ e=Math.max(e,1e-12); const c=4-12*e; if(Math.abs(c)>=4) return 0.5;
  const s=Math.sqrt(1.5/(1-c*c/16)), x=(c*s+6*Math.SQRT2)/8; return Math.min(0.5,x*e+(3-2*x+s)/6); }
const priv2=e=>Math.max(0,1-h2(phase2(e)));
const USD4=[0]; for(let k=1;k<64;k++){ const a=Math.pow(SQ,k); USD4.push(Math.max(0, k%2 ? 1-Math.SQRT2*a : 1-2*a)); }
const usdPair=k=>1-Math.pow(SQ,k);
function lpSolve(c,A,b,lo,hi){
  const n=c.length;const rows=[],rhs=[];
  for(let i=0;i<A.length;i++){let s=b[i];for(let j=0;j<n;j++)s-=A[i][j]*lo[j];rows.push(A[i].slice());rhs.push(s);}
  for(let j=0;j<n;j++){const r=new Array(n).fill(0);r[j]=1;rows.push(r);rhs.push(hi[j]-lo[j]);}
  const m=rows.length;const art=[];for(let i=0;i<m;i++)if(rhs[i]<0)art.push(i);
  const nc=n+m+art.length,W=nc+1;const T=[];const basis=new Int32Array(m);
  for(let i=0;i<m;i++){const row=new Float64Array(W),neg=rhs[i]<0,sg=neg?-1:1;
    for(let j=0;j<n;j++)row[j]=sg*rows[i][j];row[n+i]=sg;row[nc]=sg*rhs[i];
    if(neg){const k=art.indexOf(i);row[n+m+k]=1;basis[i]=n+m+k;}else basis[i]=n+i;T.push(row);}
  function pivot(r,col){const pr=T[r],pv=pr[col];for(let j=0;j<W;j++)pr[j]/=pv;
    for(let i=0;i<m;i++)if(i!==r){const f=T[i][col];if(Math.abs(f)>1e-12){const ri=T[i];for(let j=0;j<W;j++)ri[j]-=f*pr[j];}}basis[r]=col;}
  function opt(cost,allowed){for(let it=0;it<5000;it++){let en=-1;
      for(let j=0;j<nc;j++){if(!allowed[j])continue;let rc=cost[j];for(let i=0;i<m;i++)rc-=cost[basis[i]]*T[i][j];if(rc<-1e-11){en=j;break;}}
      if(en<0)return true;let lv=-1,best=Infinity;
      for(let i=0;i<m;i++){const a=T[i][en];if(a>1e-11){const r=T[i][nc]/a;if(r<best-1e-14||(Math.abs(r-best)<=1e-14&&basis[i]<basis[lv])){best=r;lv=i;}}}
      if(lv<0)return false;pivot(lv,en);}return false;}
  const all=new Array(nc).fill(true);
  if(art.length){const c1=new Float64Array(nc);for(let k=0;k<art.length;k++)c1[n+m+k]=1;opt(c1,all);
    let s=0;for(let i=0;i<m;i++)if(basis[i]>=n+m)s+=T[i][nc];if(s>1e-9)return{ok:false};
    for(let i=0;i<m;i++)if(basis[i]>=n+m){for(let j=0;j<n+m;j++)if(Math.abs(T[i][j])>1e-9){pivot(i,j);break;}}}
  const c2=new Float64Array(nc);for(let j=0;j<n;j++)c2[j]=c[j];
  if(!opt(c2,all.map((_,j)=>j<n+m)))return{ok:false};
  const y=new Float64Array(nc);for(let i=0;i<m;i++)y[basis[i]]=T[i][nc];
  let val=0;for(let j=0;j<n;j++)val+=c[j]*(lo[j]+y[j]);return{ok:true,val};
}
const MCUT=10;
function lpDecoy(ints,Ql,Qh,El,Eh,Y0l,Y0h){
  const P=ints.map(m=>Array.from({length:MCUT},(_,n)=>pois(m,n))), tail=P.map(r=>1-r.reduce((a,b)=>a+b,0));
  const A=[],b=[];ints.forEach((_,i)=>{A.push(P[i]);b.push(Qh[i]);A.push(P[i].map(v=>-v));b.push(-(Ql[i]-tail[i]));});
  const lo=[Y0l,...Array(MCUT-1).fill(0)],hi=[Y0h,...Array(MCUT-1).fill(1)],o={};
  for(const n of [1,2]){const c=Array(MCUT).fill(0);c[n]=1;const r=lpSolve(c,A,b,lo,hi);o['Y'+n]=r.ok?Math.max(0,r.val):0;}
  const A2=[],b2=[];ints.forEach((_,i)=>{A2.push(P[i]);b2.push(Eh[i]);A2.push(P[i].map(v=>-v));b2.push(-(El[i]-tail[i]));});
  const lo2=[Y0l/2,...Array(MCUT-1).fill(0)],hi2=[Y0h/2,...Array(MCUT-1).fill(1)];
  for(const n of [1,2]){const c=Array(MCUT).fill(0);c[n]=-1;const r=lpSolve(c,A2,b2,lo2,hi2);o['W'+n]=r.ok?-r.val:1;}
  o.e1=o.Y1>0?Math.min(0.5,o.W1/o.Y1):0.5; o.e2=o.Y2>0?Math.min(0.5,o.W2/o.Y2):0.5; return o;
}
function yieldsA(eta,pd,ed){const Y=[],E=[];for(let n=0;n<24;n++){const en=1-Math.pow(1-eta,n);Y.push(en*(ed/2+0.25)+(1-en)*pd/2);E.push((en*ed/2+(1-en)*pd/4)/Y[n]);}return{Y,E};}
function gainsA(YE,m){let Q=0,EQ=0;for(let n=0;n<24;n++){const p=pois(m,n);Q+=YE.Y[n]*p;EQ+=YE.Y[n]*YE.E[n]*p;}return[Q,EQ];}
function rateA(YE,f,mu,mode,nus){
  const [Q,EQ]=gainsA(YE,mu), Em=EQ/Q, ec=Q*f*h2(Em), P=[pois(mu,0),pois(mu,1),pois(mu,2)];
  let t1=0,t2=0;
  if(mode==='ideal2'||mode==='ideal1'){ t1=YE.Y[1]*P[1]*priv1(YE.E[1]); if(mode==='ideal2') t2=YE.Y[2]*P[2]*priv2(YE.E[2]); }
  else if(mode==='practical'){ const ints=[mu,nus[0],nus[1],0]; const g=ints.map(m=>gainsA(YE,m));
    const Qs=g.map(x=>x[0]),EQs=g.map(x=>x[1]); const r=lpDecoy(ints,Qs,Qs,EQs,EQs,Qs[3],Qs[3]);
    t1=r.Y1*P[1]*priv1(r.e1); t2=r.Y2*P[2]*priv2(r.e2); }
  else { const om=Q-(1-P[0]-P[1]-P[2])*0.25; if(om>0){ const q2=Math.min(om,P[2]*0.25), q1=Math.min(om-q2,P[1]*0.25), eu=Math.min(0.5,Em*Q/om); t1=q1*priv1(eu); t2=q2*priv2(eu);} }
  return {R:Math.max(0,t1+t2-ec),t1,t2,ec,Q,Em};
}
const GYS={alpha:0.21,etaB:0.045,pd:1.7e-6,f:1.22};
const MU_FULL=(()=>{const a=[];for(let i=0;i<36;i++)a.push(0.002*Math.pow(150,i/35));for(let m=0.32;m<=1.3;m+=0.06)a.push(m);return a;})();
const MU_FAST=(()=>{const a=[];for(let i=0;i<14;i++)a.push(0.004*Math.pow(75,i/13));for(let m=0.38;m<=1.2;m+=0.12)a.push(m);return a;})();
// G is an optional override of the fibre parameters (alpha, etaB, pd, f)
function bestA(L,ed,mode,nus,G){G=G||GYS;const eta=Math.pow(10,-G.alpha*L/10)*G.etaB, YE=yieldsA(eta,G.pd,ed);
  let best=0,bm=0; for(const m of (mode==='practical'?MU_FAST:MU_FULL)){ if(mode==='practical'&&(m<=nus[0])) continue; const r=rateA(YE,G.f,m,mode,nus).R; if(r>best){best=r;bm=m;}} return {R:best,mu:bm}; }
function maxD(ed,mode,nus,G){ if(bestA(0,ed,mode,nus,G).R<=0) return 0; let lo=0,hi=300; for(let i=0;i<22;i++){const m=(lo+hi)/2; if(bestA(m,ed,mode,nus,G).R>0) lo=m; else hi=m;} return lo; }
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const VEC=[[[1,0],[0,1]],[[SQ,SQ],[SQ,-SQ]]];
const P0=[0,1].map(m=>[0,1].map(s=>[0,1].map(v=>{const d=VEC[m][0][0]*VEC[s][v][0]+VEC[m][0][1]*VEC[s][v][1];return d*d;})));
const SNAME=[['H','V'],['+','−']];
const keyBit=basis=>1-basis;
function simulate(p){
  const r=mulberry32(p.seed>>>0), N=p.N, eta=p.eta, etaB=p.etaB, etaCh=p.etaCh, pd=p.pd, ed=p.ed;
  const inten=[p.mu,p.nu1,p.nu2,0], cp=p.decoy?[0.5,0.7,0.9]:[1,1,1], expL=inten.map(x=>Math.exp(-x));
  const detP=new Float64Array(64); for(let n=0;n<64;n++) detP[n]=1-Math.pow(1-eta,n);
  let fMulti=1,fSingle=1;
  if(p.attack==='pns'||p.attack==='pns_usd4'){ const mu=p.mu, g=1-Math.exp(-eta*mu), p1=pois(mu,1); let gm;
    if(p.attack==='pns') gm=(1-Math.exp(-mu)-p1)*etaB; else { gm=pois(mu,2)*etaB; for(let n=3;n<40;n++) gm+=pois(mu,n)*USD4[n]*etaB; }
    if(gm>=g){fMulti=g/gm;fSingle=0;} else {fMulti=1;fSingle=Math.min(1,(g-gm)/(p1*etaB));} }
  const cnt=[0,1,2,3].map(()=>({pulses:0,kept:0,err:0})), byN={1:{p:0,k:0,e:0},2:{p:0,k:0,e:0}};
  const A=[],B=[],EV=[]; let clicks=0; const trace=[];
  for(let i=0;i<N;i++){
    const u=r(); const cls= u<cp[0]?0:(u<cp[1]?1:(u<cp[2]?2:3));
    let n=0,prod=r(); const L=expL[cls]; while(prod>L){n++;prod*=r();}
    const ab=r()<0.5?0:1, av=r()<0.5?0:1, ov=r()<0.5?0:1;
    const pz= ab===0?av:ov, px= ab===1?av:ov;
    let rb=ab, rv=av, pdet=detP[n<64?n:63], eveK=0, eveSure=false, eb=-1, ev=-1;
    if(p.attack==='intercept'){ eb=r()<0.5?0:1; ev= r()<P0[eb][ab][av]?0:1; rb=eb; rv=ev; }
    else if(p.attack==='beamsplit'){ let mb=0; for(let k=0;k<n;k++) if(r()<etaCh) mb++; eveK=n-mb; pdet=1-Math.pow(1-etaB,mb); }
    else if(p.attack==='pns'){ let fwd=false; if(n>=2){eveK=n-1; fwd=r()<fMulti;} else if(n===1) fwd=r()<fSingle;
      pdet=fwd?etaB:0; }
    else if(p.attack==='pns_usd4'){ let fwd=false, u2=r();
      if(n===2){eveK=1; fwd=u2<fMulti;}
      else if(n>=3){ const ok=r()<USD4[Math.min(n,63)]; eveSure=ok; fwd=ok&&u2<fMulti; }
      else if(n===1){ fwd=u2<fSingle; }
      pdet=fwd?etaB:0; }
    const det=r()<pdet, dark=r()<pd, click=det||dark, bb=r()<0.5?0:1;
    let out=r()<P0[bb][rb][rv]?0:1; if(r()<ed) out^=1; if(!det) out=r()<0.5?0:1;
    if(click) clicks++;
    const cand= bb===0?pz:px, keep= click && out!==cand, kA=keyBit(ab), kB=keyBit(1-bb);
    let eveKnows=false;
    if(p.attack==='intercept'){ const ec= eb===0?pz:px; eveKnows=(ev!==ec)&&(keyBit(1-eb)===kA); }
    else if(eveSure) eveKnows=true;
    else if(eveK>=1) eveKnows= r()<usdPair(eveK);
    const c=cnt[cls]; c.pulses++;
    if(keep){ c.kept++; if(kA!==kB) c.err++; if(cls===0){A.push(kA);B.push(kB);EV.push(eveKnows?1:0);} }
    if(cls===0&&(n===1||n===2)){ const s=byN[n]; s.p++; if(keep){s.k++; if(kA!==kB) s.e++;} }
  }
  return {cnt,byN,A,B,EV,clicks};
}
let UZ=3,WZ=3; function setZ(u,w){UZ=u;WZ=w;}
function fluct(rate,trials,u=UZ){const x=rate*trials; if(x<=0) return [0,u*u/Math.max(1,trials)]; const d=u/Math.sqrt(x); return [Math.max(0,rate*(1-d)),rate*(1+d)];}
function wilsonUpper(e,k,z=WZ){if(!k)return 0.5;const den=1+z*z/k,c=e+z*z/(2*k);return Math.min(0.5,(c+z*Math.sqrt(e*(1-e)/k+z*z/(4*k*k)))/den);}
function shuffle(n,r){const a=new Int32Array(n);for(let i=0;i<n;i++)a[i]=i;for(let i=n-1;i>0;i--){const j=Math.floor(r()*(i+1));const t=a[i];a[i]=a[j];a[j]=t;}return a;}
function cascade(a,b0,qber,r,passes=4){
  const n=a.length,b=Uint8Array.from(b0);let leak=0;const k1=Math.max(4,Math.min(n,Math.round(0.73/Math.max(qber,1e-3))));
  const perms=[],pos=[];for(let p=0;p<passes;p++){const pm=p===0?Int32Array.from({length:n},(_,i)=>i):shuffle(n,r);perms.push(pm);const ps=new Int32Array(n);for(let i=0;i<n;i++)ps[pm[i]]=i;pos.push(ps);}
  const par=(arr,pm,s,e)=>{let x=0;for(let t=s;t<e;t++)x^=arr[pm[t]];return x;};
  function binary(pm,s,e){while(e-s>1){const m=s+((e-s)>>1);leak++;if(par(a,pm,s,m)!==par(b,pm,s,m))e=m;else s=m;}return pm[s];}
  for(let p=0;p<passes;p++){const k=k1<<p,pm=perms[p];
    for(let s=0;s<n;s+=k){const e=Math.min(s+k,n);leak++;
      if(par(a,pm,s,e)!==par(b,pm,s,e)){const i=binary(pm,s,e);b[i]^=1;const q=[];for(let x=0;x<p;x++)q.push([x,i]);
        while(q.length){const [qq,j]=q.pop();const kk=k1<<qq,pp=pos[qq][j],ss=Math.floor(pp/kk)*kk,ee=Math.min(ss+kk,n);leak++;
          if(par(a,perms[qq],ss,ee)!==par(b,perms[qq],ss,ee)){const j2=binary(perms[qq],ss,ee);b[j2]^=1;for(let x=0;x<=p;x++)if(x!==qq)q.push([x,j2]);}}}}}
  return {b,leak};
}
function pipeline(sim,p){
  const res={}, A=Uint8Array.from(sim.A), B=Uint8Array.from(sim.B), nS=A.length, c0=sim.cnt[0];
  res.sifted=nS; res.qber=c0.kept?c0.err/c0.kept:0; res.eveFrac=sim.EV.length?sim.EV.reduce((x,y)=>x+y,0)/sim.EV.length:0;
  res.trueY1=sim.byN[1].p?sim.byN[1].k/sim.byN[1].p:0; res.trueY2=sim.byN[2].p?sim.byN[2].k/sim.byN[2].p:0;
  if(nS<200){res.status='abort';res.reason='too few conclusive bits';res.final=0;return res;}
  const r=mulberry32((p.seed+7)>>>0), idx=shuffle(nS,r), kpe=Math.max(100,Math.floor(0.1*nS));
  let e=0;for(let t=0;t<kpe;t++)if(A[idx[t]]!==B[idx[t]])e++;
  const eHat=e/kpe; res.eHat=eHat; res.eUp=wilsonUpper(eHat,kpe);
  const nK=nS-kpe, a=new Uint8Array(nK), b=new Uint8Array(nK);
  for(let t=0;t<nK;t++){a[t]=A[idx[kpe+t]];b[t]=B[idx[kpe+t]];}
  const mu=p.mu, P=[pois(mu,0),pois(mu,1),pois(mu,2)], Qm=c0.kept/c0.pulses;
  let t1=0,t2=0;
  if(p.decoy){ const ints=[mu,p.nu1,p.nu2,0], Ql=[],Qh=[],El=[],Eh=[];
    for(let k=0;k<4;k++){const c=sim.cnt[k], q=c.kept/Math.max(1,c.pulses), eq=c.err/Math.max(1,c.pulses);
      const [a1,b1]=fluct(q,c.pulses), [a2,b2]=fluct(eq,c.pulses); Ql.push(a1);Qh.push(b1);El.push(a2);Eh.push(b2);}
    const d=lpDecoy(ints,Ql,Qh,El,Eh,Ql[3],Qh[3]); res.decoy=d;
    t1=d.Y1*P[1]/Qm*priv1(d.e1); t2=d.Y2*P[2]/Qm*priv2(d.e2); }
  else { const om=Qm-(1-P[0]-P[1]-P[2])*0.25;
    if(om>0){const q2=Math.min(om,P[2]*0.25),q1=Math.min(om-q2,P[1]*0.25),eu=Math.min(0.5,res.eUp*Qm/om);t1=q1*priv1(eu)/Qm;t2=q2*priv2(eu)/Qm;} }
  res.t1=t1; res.t2=t2; res.frac=t1+t2;
  const ec=cascade(a,b,Math.max(eHat,0.005),r), leak=ec.leak+64; let resid=0;for(let t=0;t<nK;t++)if(a[t]!==ec.b[t])resid++;
  const margin=2*Math.log2(1e10), fin=Math.floor(nK*res.frac-leak-margin);
  Object.assign(res,{nKey:nK,leak,resid,margin,final:Math.max(0,fin),eveBits:Math.round(res.eveFrac*nK)});
  if(fin<=0){res.status='abort';res.reason=res.frac<=0?'no provable secret fraction':'reconciliation leakage exceeds the secret budget';return res;}
  if(resid>0){res.status='abort';res.reason='reconciliation failed';return res;}
  res.secMargin=Math.round(nK-fin-res.eveBits-leak); res.secPass=res.secMargin>=0; res.status='ok'; return res;
}
// Build the same parameter object the page builds from its controls
function makeParams(o){
  const base={mu:0.5,nu1:0.25,nu2:0.05,decoy:true,etaB:0.6,pd:1e-5,ed:0.01,attack:'none',N:1e6,seed:42,preset:'illus',L:0.001,lossdB:1.5};
  const q=Object.assign(base,o); const alpha=q.preset==='fiber'?0.21:0, loss=q.preset==='fiber'?0:q.lossdB;
  q.etaCh=Math.pow(10,-(alpha*q.L+loss)/10); q.eta=q.etaCh*q.etaB;
  if(q.nu1>=q.mu) q.nu1=Math.max(0.02,q.mu*0.6); if(q.nu2>=q.nu1) q.nu2=Math.max(0.01,q.nu1*0.4); return q;
}
module.exports={setZ,h2,priv1,priv2,phase2,USD4,usdPair,pois,bestA,maxD,rateA,yieldsA,simulate,pipeline,makeParams,GYS,lpDecoy};
