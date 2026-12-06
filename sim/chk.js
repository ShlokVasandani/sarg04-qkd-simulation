const S=require('./sarg_core.js');
function zero(f){let lo=1e-6,hi=0.45;for(let i=0;i<80;i++){const m=(lo+hi)/2;if(f(m)>0)lo=m;else hi=m;}return lo;}
const e1=zero(S.priv1), e2=zero(S.priv2);
console.log('priv1 zero',e1,'priv2 zero',e2);
const p=e=>{ // e=4p/(3+4p) -> p=3e/(4(1-e))
  return 3*e/(4*(1-e));};
console.log('p1',p(e1),'p2',p(e2));
// upper-bound distances
const G=S.GYS;
function E(n,L,ed){const eta=Math.pow(10,-G.alpha*L/10)*G.etaB;const Y=S.yieldsA(eta,G.pd,ed);return Y.E[n];}
function bis(f,target){let lo=0,hi=400;for(let i=0;i<60;i++){const m=(lo+hi)/2;if(f(m)<target)lo=m;else hi=m;}return lo;}
console.log('L(e1=1/3)',bis(L=>E(1,L,0.033),1/3),'L(e2=0.2265)',bis(L=>E(2,L,0.033),0.2265));
require('fs').writeFileSync('chk_results.json',JSON.stringify({L_e1:bis(L=>E(1,L,0.033),1/3),L_e2:bis(L=>E(2,L,0.033),0.2265)},null,1));
