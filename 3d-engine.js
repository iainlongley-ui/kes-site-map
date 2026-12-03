/* KES 3D building viewer — ported from the standalone "KES 3D Room Maps" tool.
   Self-contained: everything lives inside this IIFE so it can't collide with
   index.html's own globals (which already has its own D, K, etc). Exposes
   window.KES3D.open(groupKey, records, opts) / .close().
   opts: { onFloor(ourFloorName), onRoom(code, ourFloorName) } — fired when the
   person picks a floor or taps a room inside the 3D view, so index.html can
   offer "view this as the flat plan" at the right spot. */
(function(){
'use strict';
const WD='#c99a62',DK='#4a4d52',MT='#7d828a',WH='#f4f6f7',ST='#b9c0c7',BL='#2f5f9e',OR='#d9772e';
const leg=(w,d,h,c)=>[[-w/2,0,.05,d,0,h,c],[w/2,0,.05,d,0,h,c]];
const seat=(c,f)=>[...leg(.34,.34,.42,f||DK),[0,0,.42,.42,.42,.47,c],[0,-.19,.42,.05,.47,.86,c]];
const desk=(top,x)=>[...leg(1.12,.52,.7,MT),[0,0,1.2,.6,.7,.75,top],...(x||[])];
const loo=y=>[[0,y,.36,.5,0,.42,WH],[0,y+.3,.46,.18,.35,.9,WH]];
const LIB={desk2:desk(WD),ictdesk:desk('#d9d3c5',[[-.3,.1,.44,.05,.85,1.15,'#15181d'],[.3,.1,.44,.05,.85,1.15,'#15181d'],[-.3,-.1,.4,.15,.75,.77,DK],[.3,-.1,.4,.15,.75,.77,DK]]),labdesk:desk('#5c6168',[[0,.15,.08,.08,.75,.98,'#c9a227']]),chair:seat(BL),cchair:seat(OR,MT),tchair:seat('#23262b'),swivel:[[0,0,.5,.07,0,.06,DK],[0,0,.07,.5,0,.06,DK],[0,0,.07,.07,0,.44,DK],[0,0,.48,.48,.44,.52,'#33373d'],[0,-.22,.46,.07,.52,1.05,'#33373d']],tdesk:[[.52,0,.48,.66,0,.72,'#8a5a34'],[-.75,0,.05,.66,0,.72,'#8a5a34'],[0,0,1.6,.75,.72,.77,'#a06c42'],[-.25,.05,.08,.08,.77,.9,DK],[-.25,.05,.55,.05,.9,1.24,'#15181d']],bb:[[0,0,.44,.05,.9,2.1,'#24473a'],[0,-.04,.44,.06,.86,.9,ST]],bs:[[0,0,.44,.05,.9,2.1,'#24473a'],[0,-.05,.44,.04,1.05,2.02,'#101318'],[0,-.075,.4,.01,1.1,1.97,'#bfe0f5']],dtable:[...leg(1.6,.6,.72,MT),[0,0,1.8,.75,.72,.77,'#e8e2d2']],counter:[[0,0,.6,.6,0,.86,ST],[0,0,.62,.65,.86,.92,'#dfe4e8']],island:[[0,0,.72,.72,0,.86,ST],[0,0,.8,.8,.86,.92,'#dfe4e8']],range:[[0,0,.9,.68,0,.9,'#9aa1a9'],[0,-.35,.7,.02,.2,.7,'#222'],[0,0,.86,.62,.9,.93,'#222'],[0,.1,.96,.7,1.8,2.1,ST]],fridge:[[0,0,.7,.68,0,1.9,'#e3e7ea'],[.25,-.36,.04,.03,.8,1.5,DK]],boiler:[[0,0,.82,.86,0,.12,DK],[0,0,.86,.9,.12,1.65,'#d3d7dc'],[0,-.46,.7,.03,.2,1.5,'#b8322a'],[0,-.49,.3,.02,1.05,1.35,'#222'],[0,.15,.2,.2,1.65,2.65,MT],[.25,-.2,.08,.08,1.65,2.2,'#b8322a'],[-.25,-.2,.08,.08,1.65,2.2,'#2f5f9e']],cyl:[[0,0,.7,.7,0,.1,DK,8],[0,0,.66,.66,.1,1.6,'#b87333',8],[0,0,.4,.4,1.6,1.75,'#a0622b',8],[0,0,.07,.07,1.75,2.15,'#b87333']],pipes:[[0,0,.5,.1,2.12,2.22,'#b8322a'],[0,.1,.5,.08,1.9,1.98,'#2f5f9e']],cab:[[0,0,.8,.42,0,1.9,'#a7adb4'],[0,-.22,.02,.02,.05,1.85,DK],[-.2,-.22,.18,.02,1.4,1.55,'#e8c32b']],sink:[[0,0,.55,.45,0,.62,ST],[0,0,.65,.5,.62,.85,WH],[0,.18,.05,.05,.85,1.12,MT]],shelf:[[-.43,0,.04,.4,0,1.8,MT],[.43,0,.04,.4,0,1.8,MT],[0,0,.86,.4,.3,.34,MT],[0,0,.86,.4,.85,.89,MT],[0,0,.86,.4,1.4,1.44,MT],[-.18,0,.3,.28,.89,1.15,'#c89b5a'],[.2,0,.25,.28,.34,.6,BL]],odesk:[...leg(1.32,.62,.71,MT),[0,0,1.4,.7,.71,.75,'#d8c3a0'],[0,.17,.07,.07,.75,.9,DK],[0,.17,.56,.04,.87,1.22,'#15181d'],[0,-.12,.42,.15,.75,.77,DK],[.52,.05,.22,.3,.75,.79,WH]],filing:[[0,0,.48,.58,0,1.3,'#8f969e'],[0,-.3,.2,.02,.35,.38,DK],[0,-.3,.2,.02,.78,.81,DK],[0,-.3,.2,.02,1.15,1.18,DK]],bookcase:[[0,0,.9,.34,0,1.8,'#9a7650'],[-.2,-.18,.36,.02,1.35,1.65,'#a33'],[.2,-.18,.38,.02,1.35,1.62,BL],[0,-.18,.76,.02,.85,1.15,'#3a7a4a'],[-.1,-.18,.55,.02,.35,.65,'#c9a227']],mtable:[[0,0,.12,.12,0,.72,DK],[0,0,.82,1.2,.72,.77,'#a06c42']],sofa:[[0,0,1.8,.8,0,.42,'#4d6b7c'],[0,-.31,1.8,.18,.42,.88,'#42606f'],[-.82,.08,.16,.62,.42,.62,'#42606f'],[.82,.08,.16,.62,.42,.62,'#42606f']],ctable:[...leg(.7,.4,.42,DK),[0,0,.9,.55,.42,.47,WD]],stall:[[-.45,0,.04,1.42,.15,2,'#3f7fa6'],[.45,0,.04,1.42,.15,2,'#3f7fa6'],[-.37,-.7,.14,.04,.15,2,'#3f7fa6'],[.39,-.7,.1,.04,.15,2,'#3f7fa6'],[-.52+.22,-.42,.04,.56,.2,1.95,'#6aa6c9'],...loo(.2)],loo:loo(-.05),basin:[[0,.08,.14,.14,0,.72,WH],[0,0,.55,.44,.72,.86,WH],[0,-.02,.4,.28,.86,.865,'#9ec7dc'],[0,.15,.05,.05,.86,1,MT],[0,.21,.46,.02,1.12,1.8,'#b7d6e6']],lend:[[0,0,.7,.55,0,1.0,'#8a5a34'],[0,0,.72,.66,1.0,1.07,'#d8c3a0']],lendpc:[[0,0,.7,.55,0,1.0,'#8a5a34'],[0,0,.72,.66,1.0,1.07,'#d8c3a0'],[0,-.02,.06,.06,1.07,1.18,DK],[0,-.02,.46,.04,1.18,1.48,'#15181d']],carrel:[...leg(1.0,.6,.71,MT),[0,0,1.1,.7,.71,.75,WD],[0,.33,1.1,.04,.75,1.25,'#4d6b7c'],[-.53,.1,.04,.46,.75,1.2,'#4d6b7c'],[.53,.1,.04,.46,.75,1.2,'#4d6b7c'],[0,.1,.4,.04,.82,1.1,'#15181d']],stack:[[0,0,.9,.55,0,1.8,'#9a7650'],[-.2,-.29,.38,.02,1.3,1.65,'#a33'],[.22,-.29,.36,.02,1.3,1.6,BL],[0,-.29,.78,.02,.8,1.12,'#3a7a4a'],[-.1,-.29,.55,.02,.3,.62,'#c9a227'],[.2,.29,.38,.02,1.3,1.65,'#3a7a4a'],[-.22,.29,.36,.02,1.3,1.6,'#c9a227'],[0,.29,.78,.02,.8,1.12,BL],[.1,.29,.55,.02,.3,.62,'#a33']],lowcase:[[0,0,.9,.34,0,.85,'#9a7650'],[-.2,-.18,.36,.02,.48,.76,'#a33'],[.2,-.18,.38,.02,.48,.74,BL],[0,-.18,.76,.02,.1,.4,'#3a7a4a'],[0,0,.94,.38,.85,.89,'#d8c3a0']],rtable:[...leg(1.3,.7,.72,MT),[0,0,1.5,.9,.72,.77,WD],[-.3,.1,.22,.3,.77,.8,'#a33'],[.35,-.15,.3,.22,.77,.79,WH]],hoop:[[0,-1.2,.14,2.4,3.4,3.52,MT],[0,0,1.8,.06,2.9,3.95,'#f4f6f8'],[0,.04,.6,.02,3.08,3.5,'#c33'],[0,.05,.5,.02,3.14,3.44,'#f4f6f8'],[0,.37,.3,.3,2.65,3.03,'#ffffff',8],[0,.37,.46,.46,3.03,3.09,OR,8]],bench:[...leg(.8,.34,.4,DK),[0,0,.9,.4,.4,.47,WD],[0,-.2,.9,.04,1.55,1.65,WD]],shower:[[0,0,.9,.9,0,.1,WH],[-.45,0,.04,.9,.1,2,'#9fc3d4'],[0,.43,.04,.05,.1,2.05,MT],[0,.35,.15,.15,2,2.06,MT]]};

function makeInstance(root){
  // --- DOM ---
  root.innerHTML = '<div class="k3d-wrap">'
    +'<canvas class="k3d-canvas"></canvas>'
    +'<div class="k3d-topbar"><select class="k3d-floor"></select>'
      +'<button class="k3d-btn k3d-bldinfo">ℹ Building info</button>'
      +'<button class="k3d-btn k3d-flat" hidden>Flat floor plan</button>'
      +'<button class="k3d-btn k3d-close">✕ Close</button></div>'
    +'<div class="k3d-title"></div>'
    +'<div class="k3d-info"></div>'
    +'<div class="k3d-controls">'
      +'<div class="k3d-scale"></div>'
      +'<label>Rotate<input class="k3d-r" type="range" min="-180" max="180" value="35"></label>'
      +'<label>Tilt<input class="k3d-t" type="range" min="20" max="90" value="48"></label>'
      +'<label>Zoom<input class="k3d-z" type="range" min="30" max="400" value="100"></label>'
      +'<label class="k3d-storeyrow">Storey <span class="k3d-hv"></span><input class="k3d-h" type="range" min="2" max="4.5" step="0.1" value="2.7"></label>'
      +'<div class="k3d-btnrow">'
        +'<button class="k3d-btn k3d-lab">Labels on/off</button>'
        +'<button class="k3d-btn k3d-rf" hidden>Lift roof off</button>'
        +'<button class="k3d-btn k3d-fu" hidden>Furniture on/off</button>'
        +'<button class="k3d-btn k3d-top">Top view</button>'
        +'<button class="k3d-btn k3d-rs">Reset</button>'
        +'<button class="k3d-btn k3d-all" hidden>← Back to building</button>'
      +'</div>'
    +'</div></div>';
  const $=(sel)=>root.querySelector(sel);
  const V=$('.k3d-canvas'), X=V.getContext('2d');
  const elR=$('.k3d-r'), elT=$('.k3d-t'), elZ=$('.k3d-z'), elH=$('.k3d-h'), elHv=$('.k3d-hv');
  const elFloor=$('.k3d-floor'), elFlat=$('.k3d-flat'), elClose=$('.k3d-close'), elTitle=$('.k3d-title'), elBldInfo=$('.k3d-bldinfo');
  const elInfo=$('.k3d-info'), elLab=$('.k3d-lab'), elRf=$('.k3d-rf'), elFu=$('.k3d-fu'), elTop=$('.k3d-top'), elRs=$('.k3d-rs'), elAll=$('.k3d-all');

  let A=[], D=null, M, span, C=[0,0], furn=true, lab=true, hit=[], sel=-1, solid=false, roofOn=true, back=null, onFloor=null, onRoom=null, onClose=null, onInfo=null, groupKey='', links=null, roomInfo=null;
  const linkText=code=>links&&links[code];
  const sc=()=>D.s, wh=()=>D.roof?span*sc()*.012:+elH.value;
  const ext=()=>{const xs=D.w.flatMap(w=>[w[0],w[2]]),ys=D.w.flatMap(w=>[w[1],w[3]]);M=[(Math.min(...xs)+Math.max(...xs))/2,(Math.min(...ys)+Math.max(...ys))/2];span=Math.max(Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys))};

  function draw(){
    const d=devicePixelRatio||1,W=V.clientWidth,H=V.clientHeight;V.width=W*d;V.height=H*d;X.setTransform(d,0,0,d,0,0);
    if(D.ext){const sky=X.createLinearGradient(0,0,0,H);sky.addColorStop(0,'#cfe3f2');sky.addColorStop(1,'#eef1f4');X.fillStyle=sky;X.fillRect(0,0,W,H)}
    else{X.clearRect(0,0,W,H)}
    const a=elR.value*Math.PI/180,t=elT.value*Math.PI/180,R=D.r?D.r[sel]:null,
      sp=R?Math.max(rspan(R),wh()/sc()*2):D.ext?Math.max(span*1.25,wh()*D.st/sc()*3.2):span,
      k=Math.min(W,H)/sp*(R?.72:1.05)*elZ.value/100,S=sc(),h=wh()/S,ca=Math.cos(a),sa=Math.sin(a),ct=Math.cos(t),st=Math.sin(t);
    const P=(x,y,z)=>{x-=C[0];y-=C[1];const u=x*ca-y*sa,v=x*sa+y*ca;return[W/2+u*k,H/2+(v*st-z*ct)*k,v*ct+z*st,v]};
    const path=q=>{q.forEach((p,i)=>i?X.lineTo(p[0],p[1]):X.moveTo(p[0],p[1]));X.closePath()};
    if(D.ext&&!R){const xs=D.w.flatMap(w=>[w[0],w[2]]),ys=D.w.flatMap(w=>[w[1],w[3]]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),cx=(x0+x1)/2,cy=(y0+y1)/2,pad=Math.max(x1-x0,y1-y0)*.55;
      X.beginPath();path([[cx-pad,cy-pad],[cx+pad,cy-pad],[cx+pad,cy+pad],[cx-pad,cy+pad]].map(p=>P(p[0],p[1],-.01)));X.fillStyle='#c7d8ac';X.fill();
      for(const[tx,ty]of[[x0,y0],[x1,y0],[x0,y1],[x1,y1]].map(([tx,ty])=>{const dx=tx-cx,dy=ty-cy,L=Math.hypot(dx,dy)||1,off=pad*.3;return[tx+dx/L*off,ty+dy/L*off]})){
        const base=P(tx,ty,0),top=P(tx,ty,3/S),tw=.16/S*k;
        X.beginPath();X.moveTo(base[0]-tw,base[1]);X.lineTo(base[0]+tw,base[1]);X.lineTo(top[0]+tw*.6,top[1]);X.lineTo(top[0]-tw*.6,top[1]);X.closePath();X.fillStyle='#8a6a42';X.fill();
        const r1=1.3/S*k,r2=.95/S*k;
        X.beginPath();X.arc(top[0]-r1*.3,top[1]-r1*.5,r1,0,7);X.fillStyle='#5f8a4a';X.fill();
        X.beginPath();X.arc(top[0]+r2*.5,top[1]-r2*.2,r2,0,7);X.fillStyle='#6f9a55';X.fill()}}
    for(const[c,rings]of(R?[[R.col,[R.p]]]:D.f)){X.beginPath();rings.forEach(r=>path(r.map(p=>P(p[0],p[1],0))));X.fillStyle=c;X.fill('evenodd')}
    for(const r of(R?[R]:D.r)){if(!r||!r.mk)continue;for(const[c,w,p]of r.mk){X.beginPath();p.forEach((v,i)=>{const q=P(v[0],v[1],0);i?X.lineTo(q[0],q[1]):X.moveTo(q[0],q[1])});X.strokeStyle=c;X.lineWidth=Math.max(.5,w*k/S);X.stroke()}}
    const F=[];let al=1;const face=(x1,y1,x2,y2,z1,z2,fill,line,br)=>{const bl=[];if(br)for(let z=Math.ceil(br[0]*S/.3)*.3/S;z<br[1];z+=.3/S)bl.push([P(x1,y1,z),P(x2,y2,z)]);const q=[P(x1,y1,z1),P(x2,y2,z1),P(x2,y2,z2),P(x1,y1,z2)];F.push([D.ext?(q[0][2]+q[1][2]+q[2][2]+q[3][2])/4:(q[0][3]+q[1][3])/2,q,fill,line,al,bl])};
    const list=R?R.w.map(([i,ox,oy,g])=>{const w=D.w[i].slice();w[4]=g;w[7]=ox*sa+oy*ca>.2&&st<.98;return w}):D.w;
    const h0=D.ext?h*D.st:R&&R.ht?h*R.ht/2.7:h,shh=(c,f)=>'#'+[1,3,5].map(i=>Math.round(parseInt(c.substr(i,2),16)*f).toString(16).padStart(2,'0')).join('');
    const OUT=D.k=='cream'?'#eadcb4':'#a9482f',IN='#f5ecd2';
    for(const w of list){const h_=w[7]?Math.min(h0,.15/S):h0;al=w[7]&&!solid?.25:1;const ang=Math.atan2(w[3]-w[1],w[2]-w[0])+a,lit=.86+.14*Math.abs(Math.cos(ang));
      const out=(w[5]||w[6])&&(D.ext||w[5]*sa+w[6]*ca>0),base=shh(out?OUT:IN,lit),brick=out&&D.k!='cream'&&(k/S)>9;
      const band=(z1,z2,c,line)=>{if(z2-z1<=0)return;face(w[0],w[1],w[2],w[3],z1,z2,c,line,brick&&c==base?[z1,z2]:0)};
      const storeys=D.ext?D.st:1,HH=h0/storeys;
      for(let n=0;n<storeys;n++){const z=n*HH,top=Math.min(h_,z+HH),last=n==storeys-1||top>=h_,sill=z+.9/S,head=z+2.3/S;if(z>=h_)break;
        if(w[4]==1){const trim='#e2dbc7',led=Math.min(.07/S,(sill-z)/3);
          band(z,Math.min(top,sill-led),base,0);band(Math.min(top,sill-led),Math.min(top,sill),trim,0);
          band(sill,Math.min(top,head),'#3d86c6',0);
          band(Math.min(top,head),Math.min(top,head+led),trim,0);band(Math.min(top,head+led),top,base,last)}
        else if(w[4]==2&&n==0){band(z,Math.min(top,2.1/S),'#4a3528',0);band(2.1/S,top,base,last)}
        else band(z,top,base,last)}}
    elHv.textContent=R&&R.ht?'Walls '+(+elH.value*R.ht/2.7).toFixed(1)+' m':D.ext?(+elH.value).toFixed(1)+' m':D.roof?'Roof edge':(+elH.value).toFixed(1)+' m';
    if(furn&&!D.ext){const ppm=k/S,hex=(c,f)=>{if(c.length<7)c='#'+[...c.slice(1)].map(x=>x+x).join('');return shh(c,f)};
      for(const r of(R?[R]:D.r)){if(!r||!r.o)continue;for(const[tt,ox,oy,fx,fy]of r.o){const def=LIB[tt];if(!def)continue;const c0=P(ox,oy,0);if(c0[0]<-60||c0[0]>W+60||c0[1]<-80||c0[1]>H+80)continue;
        const wp=(x,y,z)=>P(ox+(-fy*x+fx*y)/S,oy+(fx*x+fy*y)/S,z/S);
        let key=c0[3];if(tt=='bb'||tt=='bs'||tt=='basin'){const fv=-(fx*sa+fy*ca);key+=(fv>0?.4:-.4)/S}
        const parts=[];for(const[x,y,w,dd,z0,z1,col,n]of def){if(ppm<7&&(w*dd<.1&&!(tt=='bb'||tt=='bs')))continue;
          const base=n?[...Array(n)].map((_,i)=>{const g=i/n*6.2832;return[x+Math.cos(g)*w/2,y+Math.sin(g)*dd/2]}):[[x-w/2,y-dd/2],[x+w/2,y-dd/2],[x+w/2,y+dd/2],[x-w/2,y+dd/2]];
          const top=base.map(p=>wp(p[0],p[1],z1)),faces=[];
          if(ppm>=5)base.forEach((p,i)=>{const q=base[(i+1)%base.length],mx=(p[0]+q[0])/2-x,my=(p[1]+q[1])/2-y,wx=-fy*mx+fx*my,wy=fx*mx+fy*my,nv=wx*sa+wy*ca,nu=wx*ca-wy*sa,L=Math.hypot(wx,wy)||1;if(nv>0&&st<.99)faces.push([[wp(p[0],p[1],z0),wp(q[0],q[1],z0),top[(i+1)%base.length],top[i]],hex(col,.72+.14*Math.abs(nu)/L)])});
          faces.push([top,hex(col,1)]);const m=wp(x,y,(z0+z1)/2);parts.push([m[2],faces])}
        parts.sort((m,n)=>m[0]-n[0]);F.push([key,null,parts,0,1])}}}
    F.sort((m,n)=>m[0]-n[0]);X.lineWidth=.7;X.strokeStyle='#555';
    for(const[,q,f,l,o,bl]of F){X.globalAlpha=o;if(!q){for(const[,faces]of f)for(const[p,c]of faces){X.beginPath();path(p);X.fillStyle=c;X.fill();X.strokeStyle='rgba(30,30,30,.35)';X.lineWidth=.4;X.stroke()}continue}
      X.beginPath();path(q);X.fillStyle=f;X.fill();X.lineWidth=.6;X.strokeStyle=f;X.stroke();
      if(bl&&bl.length){X.strokeStyle='#d3a594';X.lineWidth=.5;X.beginPath();for(const[m,n]of bl){X.moveTo(m[0],m[1]);X.lineTo(n[0],n[1])}X.stroke()}
      X.lineWidth=.7;X.strokeStyle='#555';if(l){X.beginPath();X.moveTo(q[3][0],q[3][1]);X.lineTo(q[2][0],q[2][1]);X.moveTo(q[0][0],q[0][1]);X.lineTo(q[1][0],q[1][1]);X.stroke()}}
    X.globalAlpha=1;
    if(R&&R.wm&&st<.99){const xs=R.p.map(v=>v[0]),ys=R.p.map(v=>v[1]),mx=(Math.min(...xs)+Math.max(...xs))/2,my=(Math.min(...ys)+Math.max(...ys))/2,f=+elH.value/2.7;
      for(const[c,w,p,q]of R.wm){const ex=(p[0]+q[0])/2-mx,ey=(p[1]+q[1])/2-my,side=Math.abs(p[0]-q[0])<1?[Math.sign(ex),0]:[0,Math.sign(ey)];if(side[0]*sa+side[1]*ca>.2)continue;const A_=P(p[0],p[1],p[2]*f/S),B=P(q[0],q[1],q[2]*f/S);X.beginPath();X.moveTo(A_[0],A_[1]);X.lineTo(B[0],B[1]);X.strokeStyle=c;X.lineWidth=Math.max(1,w*k/S);X.stroke()}}
    const L=D.roof?0:5/S*k;X.fillStyle='#222';X.fillRect(12,H-14,L,3);X.textAlign='left';X.font='11px Arial';if(L)X.fillText('5 m',12,H-19);
    X.globalAlpha=1;
    if(D.ext&&roofOn){const e=h0;if(D.kind=='pitched'){const RR=[];for(const c of D.rf){const flat=Math.abs(c[0][2]+c[2][2]-c[1][2]-c[3][2])<.02,tr=flat?[c]:Math.abs(c[0][2]-c[2][2])>Math.abs(c[1][2]-c[3][2])?[[c[0],c[1],c[2]],[c[0],c[2],c[3]]]:[[c[0],c[1],c[3]],[c[1],c[2],c[3]]];
        for(const t of tr){const[p,q_,r]=t,u=[(q_[0]-p[0])*S,(q_[1]-p[1])*S,q_[2]-p[2]],v=[(r[0]-p[0])*S,(r[1]-p[1])*S,r[2]-p[2]];let n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const L_=Math.hypot(...n)*Math.sign(n[2]||1)||1;n=n.map(x=>x/L_);const rx=n[0]*ca-n[1]*sa,ry=n[0]*sa+n[1]*ca,f=Math.max(.72,Math.min(1.22,1+.4*rx+.18*ry+.5*(n[2]-.85)));const q=t.map(p=>P(p[0],p[1],e+p[2]/S));RR.push([q.reduce((s,p)=>s+p[2],0)/q.length,q,shh('#646c76',f)])}}
        RR.sort((m,n)=>m[0]-n[0]);for(const[,q,f]of RR){X.beginPath();path(q);X.fillStyle=f;X.fill();X.strokeStyle=f;X.lineWidth=.8;X.stroke()}}
      else{const lv=D.kind=='living';for(const p of D.fp){X.beginPath();path(p.map(v=>P(v[0],v[1],e)));X.fillStyle=lv?'#6f9446':'#a3a6aa';X.fill();X.strokeStyle=D.k=='cream'?'#cdbd92':'#7c3322';X.lineWidth=2.5;X.stroke();
        if(lv){X.save();X.clip();const xs=p.map(v=>v[0]),ys=p.map(v=>v[1]),x0=Math.min(...xs),y0=Math.min(...ys),wx=Math.max(...xs)-x0,wy=Math.max(...ys)-y0;for(let i=0;i<900;i++){const q=P(x0+(i*.618034%1)*wx,y0+(i*.754877%1)*wy,e);X.fillStyle=['#86ad55','#557a35','#9a9a50'][i%3];X.beginPath();X.arc(q[0],q[1],Math.max(1,.22/S*k),0,7);X.fill()}X.restore()}
        else{X.save();X.clip();const xs=p.map(v=>v[0]),ys=p.map(v=>v[1]),x0=Math.min(...xs),y0=Math.min(...ys),x1=Math.max(...xs),y1=Math.max(...ys),step=1.1/S;X.strokeStyle='rgba(60,64,70,.18)';X.lineWidth=1;X.beginPath();for(let o=-( y1-y0);o<(x1-x0);o+=step){const a1=P(x0+o,y0,e),b1=P(x0+o+(y1-y0),y1,e);X.moveTo(a1[0],a1[1]);X.lineTo(b1[0],b1[1])}X.stroke();X.restore()}}}}
    hit=[];
    if(R){return}
    if(lab){X.textAlign='center';X.font='bold 11px Arial';X.lineWidth=3;X.strokeStyle='#fff';X.fillStyle='#111';const used=[];
      D.l.forEach(([c,n,x,y],ri)=>{const lt=linkText(c),p=P(x,y,1),s=lt||(k>3.2?c+' '+n:c),w=X.measureText(s).width;const b=[p[0]-w/2,p[1]-10,p[0]+w/2,p[1]+3];if(used.some(u=>b[0]<u[2]&&b[2]>u[0]&&b[1]<u[3]&&b[3]>u[1]))return;used.push(b);
        if(lt){X.save();X.fillStyle='#1d4e8c';X.strokeText(s,p[0],p[1]);X.fillText(s,p[0],p[1]);X.restore()}
        else{X.strokeText(s,p[0],p[1]);X.fillText(s,p[0],p[1])}
        hit.push([b,ri])})}
  }
  function rspan(R){const x=R.p.map(p=>p[0]),y=R.p.map(p=>p[1]);return Math.max(Math.max(...x)-Math.min(...x),Math.max(...y)-Math.min(...y))*1.15}
  const inside=(x,y,p)=>{let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++)if((p[i][1]>y)!=(p[j][1]>y)&&x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0])c=!c;return c};

  function open_(i){const R=D.r[i];if(!R){elInfo.textContent=D.l[i][0]+' '+D.l[i][1]+': no reliable outline yet, so no single-room view.';return}
    back=[[...C],elZ.value];sel=i;const x=R.p.map(p=>p[0]),y=R.p.map(p=>p[1]);C=[(Math.min(...x)+Math.max(...x))/2,(Math.min(...y)+Math.max(...y))/2];elZ.value=100;elAll.hidden=false;
    const lb=D.l[i],lt=linkText(lb[0]);elTitle.textContent=lt?lb[0]+' – '+lt:lb[0]+' '+lb[1];
    const dims=D.roof?'':'Overall about '+(R.d[0]*D.s).toFixed(1)+' × '+(R.d[1]*D.s).toFixed(1)+' m, floor '+Math.round(R.a*D.s*D.s)+' m²';
    const extra=roomInfo&&roomInfo(lb[0]);
    elInfo.textContent=[dims,extra].filter(Boolean).join(' · ');
    draw();
    if(onRoom)onRoom(D.l[i][0], D.ourFloor||null)}
  function close_(){if(sel<0)return;sel=-1;C=back[0];elZ.value=back[1];elAll.hidden=true;
    elTitle.textContent=D.b+' – '+D.fl;
    elInfo.textContent=D.ext?'Outside view. Drag to rotate and tilt, pinch or scroll to zoom. Heights and roof shape are estimated.':'Drag to rotate and tilt. Pinch/scroll to zoom, two fingers to move. Tap a room to view it on its own.';
    draw()}

  const T=new Map();let moved=0;
  V.onpointerdown=e=>{V.setPointerCapture(e.pointerId);T.set(e.pointerId,[e.clientX,e.clientY]);moved=0};
  V.onpointermove=e=>{const o=T.get(e.pointerId);if(!o)return;const n=[e.clientX,e.clientY],dx=n[0]-o[0],dy=n[1]-o[1];moved+=Math.abs(dx)+Math.abs(dy);
    if(T.size==1){elR.value=((+elR.value-dx*.5+540)%360)-180;elT.value=Math.max(20,Math.min(90,+elT.value+dy*.5))}
    else{const q=[...T].find(p=>p[0]!=e.pointerId)[1],d0=Math.hypot(o[0]-q[0],o[1]-q[1]),d1=Math.hypot(n[0]-q[0],n[1]-q[1]);elZ.value=elZ.value*d1/(d0||1);
      const a=elR.value*Math.PI/180,k=Math.min(V.clientWidth,V.clientHeight)/(sel<0?span:rspan(D.r[sel]))*(sel<0?1.05:.72)*elZ.value/100,u=dx/2/k,v=dy/2/k/Math.sin(elT.value*Math.PI/180);
      C[0]-=u*Math.cos(a)+v*Math.sin(a);C[1]-=-u*Math.sin(a)+v*Math.cos(a)}
    T.set(e.pointerId,n);draw()};
  V.onpointerup=V.onpointercancel=e=>{if(moved<8&&T.size==1&&sel<0&&e.type=='pointerup'){const b=V.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;
      let m=hit.find(h=>x>h[0][0]-6&&x<h[0][2]+6&&y>h[0][1]-6&&y<h[0][3]+6),i=m?m[1]:-1;
      if(i<0&&!D.ext){const a=elR.value*Math.PI/180,k=Math.min(V.clientWidth,V.clientHeight)/span*1.05*elZ.value/100,u=(x-V.clientWidth/2)/k,v=(y-V.clientHeight/2)/k/Math.sin(elT.value*Math.PI/180),gx=C[0]+u*Math.cos(a)+v*Math.sin(a),gy=C[1]-u*Math.sin(a)+v*Math.cos(a);let best=1e9;D.r.forEach((R,j)=>{if(R&&R.a<best&&inside(gx,gy,R.p)){best=R.a;i=j}})}
      if(i>=0)open_(i)}
    T.delete(e.pointerId)};
  V.onwheel=e=>{e.preventDefault();elZ.value=elZ.value*(e.deltaY<0?1.1:.9);draw()};
  elAll.onclick=close_;
  elFu.onclick=()=>{furn=!furn;draw()};
  elRf.onclick=()=>{roofOn=!roofOn;elRf.textContent=roofOn?'Lift roof off':'Put roof on';draw()};
  [elR,elT,elZ,elH].forEach(e=>e.oninput=draw);
  elLab.onclick=()=>{lab=!lab;draw()};
  elTop.onclick=()=>{elR.value=0;elT.value=90;draw()};
  elRs.onclick=()=>{sel=-1;elAll.hidden=true;C=[...M];elR.value=35;elT.value=48;elZ.value=100;elH.value=2.7;draw()};
  elClose.onclick=()=>{root.innerHTML='';root.classList.remove('k3d-open');if(onClose)onClose()};
  elBldInfo.onclick=()=>{if(onInfo)onInfo()};

  function show(i){D=A[i];roofOn=true;solid=false;elRf.hidden=!D.ext;elFu.hidden=!!D.ext;elRf.textContent='Lift roof off';
    elFlat.hidden=!!D.ext||!D.ourFloor;
    elTitle.textContent=D.b+' – '+D.fl;
    elInfo.textContent=D.ext?'Outside view. Drag to rotate and tilt, pinch or scroll to zoom. Heights and roof shape are estimated.':'Drag to rotate and tilt. Pinch/scroll to zoom, two fingers to move. Tap a room to view it on its own.';
    ext();elRs.onclick();
    if(onFloor && !D.ext)onFloor(D.ourFloor||null)}

  elFloor.onchange=()=>show(+elFloor.value);
  elFlat.onclick=()=>{if(onFloor)onFloor(D.ourFloor||null,true)};

  return {
    load(gk, records, opts){
      groupKey=gk;A=records;onFloor=(opts&&opts.onFloor)||null;onRoom=(opts&&opts.onRoom)||null;onClose=(opts&&opts.onClose)||null;onInfo=(opts&&opts.onInfo)||null;links=(opts&&opts.links)||null;roomInfo=(opts&&opts.roomInfo)||null;
      elFloor.innerHTML='';
      A.forEach((rec,j)=>{if(rec.fl!=='Outside and roof')elFloor.add(new Option(rec.fl.replace('Floor -1','Basement/Lower').replace(/^Floor /,'Floor '), j))});
      const extIdx=A.findIndex(r=>r.fl==='Outside and roof');
      show(extIdx>=0?extIdx:0);
      if(extIdx>=0)elFloor.value='';
    },
    showFloorByOurName(name){
      const j=A.findIndex(r=>r.ourFloor===name);
      if(j>=0){show(j);elFloor.value=j}
    }
  };
}

window.KES3D = {
  _cache:{},
  _instance:null,
  async open(root, groupKey, dataUrl, opts){
    root.classList.add('k3d-open');
    if(!this._cache[groupKey]){
      root.innerHTML='<div class="k3d-loading">Loading 3D model…</div>';
      try{
        const res = await fetch(dataUrl);
        if(!res.ok)throw new Error('3D data not found for '+groupKey);
        this._cache[groupKey] = await res.json();
      }catch(e){root.classList.remove('k3d-open');root.innerHTML='';throw e}
    }
    this._instance = makeInstance(root);
    this._instance.load(groupKey, this._cache[groupKey], opts);
    return this._instance;
  },
  close(root){root.innerHTML='';root.classList.remove('k3d-open');this._instance=null}
};
})();
