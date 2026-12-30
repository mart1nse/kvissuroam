// What a change to one kind of piece's program costs a card: its text beside others of it, on the very same drawings, taking turns, the quickest of each.
// Whole frames differ by a third from run to run here; this tells 3 % apart. Give it the machine to itself.
//   node tools/program-cost.cjs name=pavement has=stM v=/tmp/variants.cjs [city=helsinki pos=366,9945,0 q=riga=1 port=5198 r=7 settle=40]
// name: which pieces, has: a word that program's own text has (either may be left out: all pieces of the one program are timed).
// v: a file with `module.exports = { asis: (frag, vert) => frag, other: (frag, vert) => a changed text, or [frag, vert] }`; the first is the measure.
// `diff`: how far the picture moves from the first one's (sum, the most, how many figures).
const { chromium } = require('playwright');
const arg=(k,d)=>{const a=process.argv.find(x=>x.startsWith(k+'='));return a?a.slice(k.length+1):d};
const V=require(require('path').resolve(arg('v','')));
(async()=>{
 const q=arg('q',''),pos=arg('pos','366,9945,0').split(',').map(Number),W=+arg('w',960),H=+arg('h',540),R=+arg('r',7),city=arg('city','helsinki');
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const ctx=await b.newContext({viewport:{width:W,height:H}});
 await ctx.addInitScript(()=>{localStorage.setItem('kvissuroam.car','f40');localStorage.setItem('kvissuroam.gfx','high')});
 const p=await ctx.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto(`http://127.0.0.1:${arg('port','5198')}/?nointro&city=${city}&dynres=0&hold=0&strain=0&shadercheck=1${q?'&'+q:''}`,{timeout:240000});
 await p.waitForFunction(()=>window.__game?.car&&__game.world?.ready(__game.car.x,__game.car.z),null,{timeout:400000});
 await p.evaluate(async(pos)=>{const g=__game;g.startDriving();await g.world.loadAround(pos[0],pos[1],260);g.place({x:pos[0],z:pos[1],yaw:pos[2]*Math.PI/180});},pos);
 await p.waitForTimeout(+arg('settle',40)*1000);
 const srcs=await p.evaluate(([nm,has])=>{const g=__game,R=g.renderer,gl=R.getContext(),r=[];window.__name=new RegExp(nm);window.__progs=[];
  g.scene.traverse(o=>{if(!o.material||!__name.test(o.name))return;for(const m of [o.material].flat()){const pr=R.properties.get(m).currentProgram;if(!pr||__progs.includes(pr.program))continue;
   const t=[gl.getShaderSource(pr.fragmentShader),gl.getShaderSource(pr.vertexShader)];if(t[0]&&t[0].includes(has)){r.push(t);__progs.push(pr.program)}}});return r},[arg('name','.'),arg('has','')]);
 if(!srcs.length){console.log('no such program is drawn here');await b.close();return}
 const names=Object.keys(V),vs=srcs.map(src=>{const o={};for(const k of names){const f=V[k](src[0],src[1]);const [a,c]=Array.isArray(f)?f:[f,src[1]];o[k]=[a,c];}return o});
 for(const k of names)if(vs.every((o,i)=>o[k][0]===srcs[i][0]&&o[k][1]===srcs[i][1]))console.log('as it stands:',k);
 const out=await p.evaluate(({vs:all_vs,R:rounds})=>new Promise(res=>{
  const R=__game.renderer,gl=R.getContext(),px=new Uint8Array(4),all=new Map(),errs=[];
  let ready=false,state=0;const T={},P={};
  const rb=R.renderBufferDirect;
  const mk=(cur)=>{const progs={},vs=all_vs[__progs.indexOf(cur)];const at=[];const na=gl.getProgramParameter(cur,gl.ACTIVE_ATTRIBUTES);for(let i=0;i<na;i++){const a=gl.getActiveAttrib(cur,i);at.push([a.name,gl.getAttribLocation(cur,a.name)])}
   for(const k in vs){const pr=gl.createProgram();for(const [t,s] of [[gl.FRAGMENT_SHADER,vs[k][0]],[gl.VERTEX_SHADER,vs[k][1]]]){const sh=gl.createShader(t);gl.shaderSource(sh,s);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))errs.push(k+': '+gl.getShaderInfoLog(sh));gl.attachShader(pr,sh)}
    for(const [n,l] of at)if(l>=0)gl.bindAttribLocation(pr,l,n);gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS)){errs.push(k+' link '+gl.getProgramInfoLog(pr));continue}progs[k]=pr}all.set(cur,progs)};
  const copy=(cur,pr)=>{const n=gl.getProgramParameter(pr,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const u=gl.getActiveUniform(pr,i);for(let j=0;j<u.size;j++){const nm=u.size>1?u.name.replace('[0]','['+j+']'):u.name;const l0=gl.getUniformLocation(cur,nm),l=gl.getUniformLocation(pr,nm);if(!l||!l0)continue;const v=gl.getUniform(cur,l0);
    switch(u.type){case gl.FLOAT:gl.uniform1f(l,v);break;case gl.FLOAT_VEC2:gl.uniform2fv(l,v);break;case gl.FLOAT_VEC3:gl.uniform3fv(l,v);break;case gl.FLOAT_VEC4:gl.uniform4fv(l,v);break;case gl.FLOAT_MAT3:gl.uniformMatrix3fv(l,false,v);break;case gl.FLOAT_MAT4:gl.uniformMatrix4fv(l,false,v);break;case gl.BOOL:gl.uniform1i(l,v?1:0);break;case gl.INT_VEC4:gl.uniform4iv(l,v);break;case gl.UNSIGNED_INT:gl.uniform1ui(l,v);break;default:gl.uniform1i(l,v)}}}};
  const wait=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);
  let inside=false,total=0;const de=gl.drawElements.bind(gl);
  const pics={},diff={};
  gl.drawElements=(m,c,t,o)=>{if(!inside||!__progs.includes(gl.getParameter(gl.CURRENT_PROGRAM)))return de(m,c,t,o);
   de(m,c,t,o);
   const cur=gl.getParameter(gl.CURRENT_PROGRAM);if(!all.has(cur))mk(cur);const progs=all.get(cur);
   const vp=gl.getParameter(gl.VIEWPORT),n=vp[2]*vp[3]*4;
   const grab=()=>{const a=new Uint8Array(n);gl.readPixels(0,0,vp[2],vp[3],gl.RGBA,gl.UNSIGNED_BYTE,a);return a};
   let base=null;
   for(let r=0;r<rounds;r++)for(const k in progs){gl.useProgram(progs[k]);if(r===0)copy(cur,progs[k]);wait();const t0=performance.now();de(m,c,t,o);wait();const d=performance.now()-t0;const key=total+'';(T[k]??={});(T[k][key]??=[]).push(d);
     if(r===0){const g=grab();if(!base)base=g;else{let s=0,mx=0,ch=0;for(let i=0;i<n;i++){const e=Math.abs(g[i]-base[i]);if(e){s+=e;ch++;if(e>mx)mx=e}}const D=diff[k]??=[0,0,0];D[0]+=s;D[1]=Math.max(D[1],mx);D[2]+=ch}}}
   gl.useProgram(cur);total++;};
    R.renderBufferDirect=(cam,sc,geo,mat,obj,grp)=>{const rt=R.getRenderTarget();const main=!cam.isOrthographicCamera&&rt&&rt.width>=innerWidth*0.45&&__name.test(obj.name)&&!/Depth/.test(mat.type)&&cam===__game.camera&&window.__on;if(main){inside=true}rb.call(R,cam,sc,geo,mat,obj,grp);inside=false};
  const raf=window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame=f=>raf(t=>{if(f.name==='frame'){if(window.__on){window.__on=false;if(total){res({T,errs,total,diff});return}}else window.__on=true;}f(t)});
 }),{vs,R});
 out.errs.forEach(e=>console.log(e));
 const sum=k=>Object.values(out.T[k]).reduce((s,a)=>s+Math.min(...a),0),B=sum(names[0]);
 console.log('drawings',out.total);for(const k of names)if(out.T[k])console.log(k.padEnd(14),sum(k).toFixed(1).padStart(7),(100*(sum(k)/B-1)).toFixed(0).padStart(5)+'%','diff',JSON.stringify(out.diff[k]));
 await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
