const fs=require('fs');const {JSDOM,VirtualConsole}=require('jsdom');
let html=fs.readFileSync(process.argv[3],'utf8');
const unclamped=process.argv[2]==='raw';
if(unclamped) html=html.split('Math.min(105,').join('Math.min(1e9,');
const vc=new VirtualConsole();const errs=[];vc.on('jsdomError',e=>errs.push(String(e.message).slice(0,120)));
const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,url:'https://example.test/',virtualConsole:vc,
 beforeParse(w){w.matchMedia=w.matchMedia||(()=>({matches:false,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}}));w.HTMLCanvasElement.prototype.getContext=()=>null;w.scrollTo=()=>{};}});
const w=dom.window;
setTimeout(()=>{
 let out={errs:errs.slice(0,3)};
 try{
  const A=w.eval('typeof AGENTS!=="undefined"?AGENTS:null');
  const keys=w.eval('typeof ORDER_KEYS!=="undefined"?ORDER_KEYS:Object.keys(AGENTS)');
  out.nAgents=keys.length;
  const k0=keys[0];const a0=A[k0];
  out.sampleKeys=Object.keys(a0);
  const vs=a0.variants||a0.builds||null;out.hasVariants=!!vs;
  if(vs){out.variantKeys=Object.keys(vs[0]);out.fieldKeys=Object.keys(vs[0].fields[0]);}
  const rows=[];
  for(const k of keys){const a=A[k];const vars=a.variants||[];
   vars.forEach((v,i)=>{try{
     const base={};v.fields.forEach(f=>base[f.key]=f.maxVal);
     const p0=v.score(base).pct;
     let mx=p0,mxk='';v.fields.forEach(f=>{const t={...base};t[f.key]=f.maxVal*1.3;const p=v.score(t).pct;if(p>mx){mx=p;mxk=f.key;}});
     const all={};v.fields.forEach(f=>all[f.key]=f.maxVal*1.1);const pAll=v.score(all).pct;
     rows.push({id:k,i,name:(v.label||v.name||'').toString().slice(0,18),p0:+p0.toFixed(2),maxSingle:+mx.toFixed(2),pAll110:+pAll.toFixed(2),nFields:v.fields.length});
   }catch(e){rows.push({id:k,i,err:String(e.message).slice(0,60)});}});}
  out.rows=rows;
 }catch(e){out.fatal=String(e.stack||e).slice(0,400);}
 console.log(JSON.stringify(out));process.exit(0);
},1500);
