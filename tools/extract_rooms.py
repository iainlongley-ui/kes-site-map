"""Read room outlines from SCC vector floor plans (PDF).
Wall line work is drawn to a bitmap (text excluded). Each room code label seeds a region: the open space around it,
closing doorway gaps just enough (smallest closing radius) that the region holds only its own label. Regions are then
grown back by the same radius and vectorised.
Usage: python3 extract_rooms.py plan.pdf out.json [debug.png]"""
import sys,json,re
import numpy as np,cv2,pymupdf as fitz
CODE=re.compile(r'^[BGFSTMRLC]\d{4}[A-Z]?$')
S=3.0           # pixels per PDF point
def open_page(pdf):
    """First page, with any /Rotate baked into the content so text and line work share one coordinate frame
    (the 2020-21 new-build sheets are stored rotated 90 degrees)."""
    pg=fitz.open(pdf)[0]
    if pg.rotation:pg.remove_rotation()
    return pg
def wall_width(pg):
    """Wall strokes are the heaviest line weight that carries a real share of the drawing (door swings, windows, fittings are lighter)."""
    tot={}
    for d in pg.get_drawings():
        w=round(d.get('width') or 0,2)
        for it in d['items']:
            if it[0]=='l':tot[w]=tot.get(w,0)+((it[1].x-it[2].x)**2+(it[1].y-it[2].y)**2)**.5
            elif it[0] in('re','qu'):tot[w]=tot.get(w,0)+60
    if not tot:return 0
    mx=max(tot.values());return max(w for w,t in tot.items() if t>=0.10*mx)-0.01
def lines(pg):
    out=[];mw=wall_width(pg)
    for d in pg.get_drawings():
        if d['type']=='f' and d.get('color') is None: continue          # filled areas without a stroke (hatch/solid blocks) are ignored
        if (d.get('width') or 0)<mw: continue                          # door swings, windows, fittings, dimension lines
        for it in d['items']:
            k=it[0]
            if k=='l':out.append([(it[1].x,it[1].y),(it[2].x,it[2].y)])
            elif k=='re':
                r=it[1];out.append([(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1),(r.x0,r.y0)])
            elif k=='qu':
                q=it[1];out.append([(q.ul.x,q.ul.y),(q.ur.x,q.ur.y),(q.lr.x,q.lr.y),(q.ll.x,q.ll.y),(q.ul.x,q.ul.y)])
            elif k=='c' and (it[4].x-it[1].x)**2+(it[4].y-it[1].y)**2>400:   # long curves are curved walls; short ones are door swings
                p0,p1,p2,p3=it[1:5];pts=[]
                for i in range(9):
                    t=i/8;pts.append(((1-t)**3*p0.x+3*(1-t)**2*t*p1.x+3*(1-t)*t*t*p2.x+t**3*p3.x,(1-t)**3*p0.y+3*(1-t)**2*t*p1.y+3*(1-t)*t*t*p2.y+t**3*p3.y))
                out.append(pts)
    return out
def labels(pg,boxes=None):
    out=[]
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                t=s['text'].strip()
                if CODE.match(t):
                    x0,y0,x1,y1=s['bbox'];out.append((t,(x0+x1)/2,(y0+y1)/2))
                    if boxes is not None:boxes.append((t,(x0,y0,x1,y1)))
    return out
def leaders(pg,lab_boxes,mw):
    """Labels outside their room carry a thin leader line ending in a filled arrowhead: return label index -> point just inside the room."""
    thin=[];heads=[]
    for d in pg.get_drawings():
        if d['type'] in('f','fs') and d.get('fill') is not None and len(d['items'])<=4 and sum(d['fill'])<0.6:
            r=d['rect']
            if r.width<16 and r.height<16:
                v=[]
                for it in d['items']:
                    if it[0]=='l':v+=[(it[1].x,it[1].y),(it[2].x,it[2].y)]
                if v:heads.append(v)
        w=d.get('width') or 0
        if 0<w<mw+0.02 and d['type']=='s':
            for it in d['items']:
                if it[0]=='l' and ((it[1].x-it[2].x)**2+(it[1].y-it[2].y)**2)>100:thin.append((it[1].x,it[1].y,it[2].x,it[2].y))
    hv=[p for h in heads for p in h]
    out={}
    for li,(code,(x0,y0,x1,y1)) in enumerate(lab_boxes):
        best=None
        for (ax,ay,bx,by) in thin:
            for (px,py,qx,qy) in((ax,ay,bx,by),(bx,by,ax,ay)):
                if x0-4<=px<=x1+4 and y0-4<=py<=y1+4 and not(x0-4<=qx<=x1+4 and y0-4<=qy<=y1+4):
                    for hx,hy in hv:
                        dd=((hx-qx)**2+(hy-qy)**2)**.5
                        if dd<3 and (best is None or dd<best[0]):
                            ln=((qx-px)**2+(qy-py)**2)**.5 or 1
                            best=(dd,qx+(qx-px)/ln*3,qy+(qy-py)/ln*3)
        if best:out[li]=(best[1],best[2])
    return out
def close_envelope(wall,R=50):
    """Outside walls are broken by window and door openings far wider than an internal door. Find each building's
    envelope (walls closed by R pt: grown, holes filled, shrunk back) and draw its outline in as a wall, in place."""
    r=R*S;H,W=wall.shape
    near=(cv2.distanceTransform((wall==0).astype(np.uint8),cv2.DIST_L2,5)<=r).astype(np.uint8)
    ff=near.copy();mask=np.zeros((H+2,W+2),np.uint8)
    cv2.floodFill(ff,mask,(0,0),2)                      # outside (page corners are empty)
    solid=(ff!=2).astype(np.uint8)
    env=(cv2.distanceTransform(solid,cv2.DIST_L2,5)>r-1).astype(np.uint8)   # erode back: closed outline of the building
    cs,_=cv2.findContours(env,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(wall,cs,-1,255,2)
def extract(pdf,maxr=36,maxfrac=0.18):
    """Seeds are individual labels (codes repeat between buildings on one sheet). Returns per-seed masks."""
    pg=open_page(pdf);W,H=int(pg.rect.width*S)+2,int(pg.rect.height*S)+2
    wall=np.zeros((H,W),np.uint8)
    for pl in lines(pg):
        a=np.array([(x*S,y*S) for x,y in pl],np.int32).reshape(-1,1,2);cv2.polylines(wall,[a],False,255,1)
    raw=wall.copy()                 # line work as drawn: used to tell the drawings on a sheet apart
    close_envelope(wall)
    d_raw=cv2.distanceTransform((raw==0).astype(np.uint8),cv2.DIST_L2,3)
    k3=np.ones((3,3),np.uint8)
    def env_frac(msk,r):
        # share of the region's edge that is held only by the added envelope line, not by walls actually drawn.
        # Outdoor gaps between buildings enclosed by the envelope score high; real rooms (even fully glazed ones) low.
        ring=(cv2.dilate(msk.astype(np.uint8),k3)>0)&~msk
        if not ring.any():return 0
        return float((d_raw[ring]>r+2.5).mean())
    boxes=[];lab=labels(pg,boxes);mw=wall_width(pg)+0.01
    ld=leaders(pg,boxes,mw)          # keyed by label index
    seeds=[]
    for i,(c,x,y) in enumerate(lab):
        if i in ld:x,y=ld[i]
        seeds.append((i,c,int(x*S),int(y*S)))
    done={};rad={}
    for r in range(0,maxr+1):
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)) if r else None
        m=cv2.dilate(wall,k) if r else wall
        n,cc=cv2.connectedComponents((m==0).astype(np.uint8),connectivity=4)
        comp={}
        for i,c,x,y in seeds:
            if not(0<=y<H and 0<=x<W):continue
            if cc[y,x]==0:
                y0,y1,x0,x1=max(0,y-12),min(H,y+13),max(0,x-12),min(W,x+13);sub=cc[y0:y1,x0:x1]
                yy,xx=np.nonzero(sub)
                if not len(yy):continue
                j=np.argmin((yy+y0-y)**2+(xx+x0-x)**2);ci=sub[yy[j],xx[j]]
            else:ci=cc[y,x]
            if ci:comp.setdefault(ci,[]).append((i,c))
        sizes=np.bincount(cc.ravel(),minlength=n)
        for ci,ss in comp.items():
            if len({c for _,c in ss})!=1:continue          # more than one room code in this space: not closed yet
            ids=[i for i,_ in ss]
            if all(i in done for i in ids):continue
            if sizes[ci]>maxfrac*H*W:continue
            ys,xs=np.where(cc==ci)
            if xs.min()<=1 or ys.min()<=1 or xs.max()>=W-2 or ys.max()>=H-2:continue
            msk=(cc==ci)
            if env_frac(msk,r)>0.35:continue
            for i in ids:
                if i not in done:done[i]=msk;rad[i]=r
    # Second pass: some partitions are drawn as single thin lines. For labels still not placed, add every straight
    # line of 15 pt or more and try again (results flagged approximate: furniture lines can trim the room).
    approx=set()
    if len(done)<len(seeds):
        thin=wall.copy()
        for d in pg.get_drawings():
            for it in d['items']:
                if it[0]=='l' and ((it[1].x-it[2].x)**2+(it[1].y-it[2].y)**2)>225:
                    cv2.line(thin,(int(it[1].x*S),int(it[1].y*S)),(int(it[2].x*S),int(it[2].y*S)),255,1)
        for r in range(0,maxr+1,2):
            m=cv2.dilate(thin,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))) if r else thin
            n2,c2=cv2.connectedComponents((m==0).astype(np.uint8),connectivity=4)
            comp={}
            for i,c,x,y in seeds:
                if 0<=y<H and 0<=x<W and c2[y,x]:comp.setdefault(c2[y,x],[]).append((i,c))
            for ci,ss in comp.items():
                if len({c for _,c in ss})!=1:continue
                ids=[i for i,_ in ss if i not in done]
                if not ids:continue
                msk=(c2==ci)
                if msk.sum()>maxfrac*H*W:continue
                ys,xs=np.where(msk)
                if xs.min()<=1 or ys.min()<=1 or xs.max()>=W-2 or ys.max()>=H-2:continue
                if env_frac(msk,r)>0.35:continue
                for i in ids:done[i]=msk;rad[i]=max(r,2);approx.add(i)
    # Open-plan spaces (corridors, landings, lift lobbies) have no wall between their labels. Share each such space
    # between its remaining labels by nearest label, and flag those rooms as approximate.
    taken=np.zeros((H,W),bool)
    for m in {id(m):m for m in done.values()}.values():taken|=m
    sizes=np.bincount(cc.ravel(),minlength=n)
    left={}
    for i,c,x,y in seeds:
        if i in done or not(0<=y<H and 0<=x<W):continue
        ci=cc[y,x]
        if ci==0:
            y0,y1,x0,x1=max(0,y-12),min(H,y+13),max(0,x-12),min(W,x+13);sub=cc[y0:y1,x0:x1];yy,xx=np.nonzero(sub)
            if not len(yy):continue
            j=np.argmin((yy+y0-y)**2+(xx+x0-x)**2);ci=sub[yy[j],xx[j]];x,y=xx[j]+x0,yy[j]+y0
        left.setdefault(ci,[]).append((i,c,x,y))
    for ci,ss in left.items():
        if not ci or sizes[ci]>maxfrac*H*W:continue
        ys,xs=np.where(cc==ci)
        if xs.min()<=1 or ys.min()<=1 or xs.max()>=W-2 or ys.max()>=H-2:continue
        region=(cc==ci)&~taken
        if not region.any() or env_frac(cc==ci,maxr)>0.35 or region.sum()>0.03*H*W:continue
        z=np.ones((H,W),np.uint8)
        for k,(i,c,x,y) in enumerate(ss):z[y,x]=0
        _,lab_=cv2.distanceTransformWithLabels(z,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
        # label values follow the zero pixels in row-major order
        order=sorted(range(len(ss)),key=lambda k:(ss[k][3],ss[k][2]))
        for rank,k in enumerate(order):
            i=ss[k][0];m=region&(lab_==rank+1)
            if m.sum()>50:done[i]=m;rad[i]=maxr;approx.add(i)
    return pg,wall,raw,seeds,done,rad,approx
def to_polys(pg,wall,done,rad):
    """done/rad keyed by seed id. Seeds sharing one mask become one polygon (the first id)."""
    H,W=wall.shape;L=np.zeros((H,W),np.int32);ids={}
    seen=[]
    for s,m in done.items():
        dup=next((t for t,mm in seen if mm is m),None)
        if dup is None:seen.append((s,m));ids[s]=len(ids)+1
    free=(wall==0)
    for s in sorted(ids,key=lambda s:(rad[s],done[s].sum())):
        m=done[s]&(L==0);L[m]=ids[s]
    for it in range(max(rad.values(),default=0)):
        grown=L.copy()
        for s,i in ids.items():
            if it>=rad[s]:continue
            d=cv2.dilate((L==i).astype(np.uint8),np.ones((3,3),np.uint8))>0
            grown[d&free&(grown==0)&(L==0)]=i
        L=grown
    out={}
    for s,i in ids.items():
        m=(L==i).astype(np.uint8)
        cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        if not cs:continue
        cn=max(cs,key=cv2.contourArea);ap=cv2.approxPolyDP(cn,1.2,True).reshape(-1,2)
        if len(ap)<3:continue
        out[s]=[[round(x/S,2),round(y/S,2)] for x,y in ap]
    return out
TITLE=re.compile(r'^(.*?)\s*\((\d{5})\)\s*-\s*(Ground Floor|First Floor|Second Floor|Third Floor|Fourth Floor|Basement|Mezzanine|Roof)')
def titles(pg):
    out=[]
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']).strip()
            m=TITLE.match(t)
            if m:
                x0,y0,x1,y1=l['bbox'];out.append({'name':m.group(1).strip(),'scc':m.group(2),'floor':m.group(3).replace(' Floor',''),'x':(x0+x1)/2,'y':(y0+y1)/2,'x0':x0,'x1':x1,'y0':y0,'y1':y1})
    return out
PFX={'B':'Basement','G':'Ground','F':'First','S':'Second','T':'Third','M':'Mezzanine','R':'Roof','L':'Lower','C':'Ground'}
def sheet(pdf,gap=8):
    """-> drawings [{name,scc,floor,rooms{code:poly}}] in PDF points.
    Every room code label is its own seed. Rooms are grouped by floor letter, split into drawings by adjacency,
    and each drawing is matched to the nearest title for that floor."""
    pg,wall,raw,seeds,done,rad,approx=extract(pdf);polys=to_polys(pg,wall,done,rad)
    code={i:c for i,c,_,_ in seeds}
    T=[t for t in titles(pg) if t['floor']!='Roof']
    # Group by floor letter first (G0001 = Ground, F = First, S = Second ...), then split each floor's rooms into
    # drawings: rooms of one drawing share walls, so their outlines sit within `gap` pt of each other.
    def bb(p):a=np.array(p);return a[:,0].min(),a[:,1].min(),a[:,0].max(),a[:,1].max()
    def bgap(a,b):return max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3],0)
    B={s:bb(p) for s,p in polys.items()}
    def tdist(t,b):return bgap((t['x0'],t['y0'],t['x1'],t['y1']),b)
    assign={}
    floors={}
    for s in polys:floors.setdefault(PFX.get(code[s][0],'Ground'),[]).append(s)
    for fl,ss in floors.items():
        parent={s:s for s in ss}
        def f(x):
            while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
            return x
        for i,a_ in enumerate(ss):
            for b_ in ss[i+1:]:
                if bgap(B[a_],B[b_])<=gap:parent[f(a_)]=f(b_)
        groups={}
        for s in ss:groups.setdefault(f(s),[]).append(s)
        cand=[t for t in T if t['floor']==fl] or T
        if not cand:continue
        # each title takes the nearest drawing first (titles sit just under their own drawing); leftovers go to the nearest title
        pairs=sorted((min(tdist(t,B[s]) for s in g),gi,ti) for gi,g in groups.items() for ti,t in enumerate(cand))
        gt={};used=set()
        for d,gi,ti in pairs:
            if gi in gt or ti in used:continue
            gt[gi]=ti;used.add(ti)
        for d,gi,ti in pairs:
            if gi not in gt:gt[gi]=ti
        for gi,g in groups.items():
            for s in g:assign[s]=cand[gt[gi]]
    out={}
    for s,t in assign.items():
        key=(t['name'],t['scc'],t['floor'],round(t['x']),round(t['y']))
        d=out.setdefault(key,{'name':t['name'],'scc':t['scc'],'floor':t['floor'],'title_at':[round(t['x'],1),round(t['y'],1)],'rooms':{}})
        c=code[s]
        if c in d['rooms']:c=c+'#'+str(s)        # same code twice in one drawing: keep both, flag it
        d['rooms'][c]=polys[s]
        if s in approx:d.setdefault('approx',[]).append(c)
    labs=[c for _,c,_,_ in seeds]
    miss=[]
    for i,c,x,y in seeds:
        if i not in polys:miss.append({'code':c,'at':[round(x/S,1),round(y/S,1)]})
    return {'page':[pg.rect.width,pg.rect.height],'labels':labs,'drawings':list(out.values()),'missing':miss}
if __name__=='__main__':
    r=sheet(sys.argv[1])
    if len(sys.argv)>2:json.dump(r,open(sys.argv[2],'w'))
    for d in r['drawings']:print(' ',d['name'],d['scc'],d['floor'],'rooms',len(d['rooms']))
    print('  labels',len(r['labels']),'missing',len(r['missing']),[m['code'] for m in r['missing']])
