const S=require('./sarg_core.js'); const h2=S.h2;
const bis=(f,lo,hi)=>{for(let i=0;i<80;i++){const m=(lo+hi)/2; if(f(m)>0) lo=m; else hi=m;} return lo;};
const q1=bis(e=>S.priv1(e)-h2(e),1e-6,0.3), q2=bis(e=>S.priv2(e)-h2(e),1e-6,0.3);
const p=q=>3*q/(4*(1-q)); // from q=4p/(3+4p)
console.log(JSON.stringify({ebit1:q1,ebit2:q2,p1:p(q1),p2:p(q2)}));
