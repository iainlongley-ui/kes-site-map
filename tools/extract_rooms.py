"""Read room outlines from SCC vector floor plans (PDF).
Wall line work is drawn to a bitmap (text excluded). Each room code label seeds a region: the open space around it,
closing doorway gaps just enough (smallest closing radius) that the region holds only its own label. Regions are then
grown back by the same radius and vectorised.
Usage: python3 extract_rooms.py plan.pdf out.json [debug.png]"""
import sys,json,re
import numpy as np,cv2,pymupdf as fitz
CODE=re.compile(r'^[BGFSTMRLC]\d{4}[A-Z]?$')
S=3.0           # pixels per PDF point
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
    """Labels outside their room carry a thin leader line ending in a filled arrowhead: return code -> point just inside the room."""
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
    for code,(x0,y0,x1,y1) in lab_boxes:
        best=None
        for (ax,ay,bx,by) in thin:
            for (px,py,qx,qy) in((ax,ay,bx,by),(bx,by,ax,ay)):
                if x0-4<=px<=x1+4 and y0-4<=py<=y1+4 and not(x0-4<=qx<=x1+4 and y0-4<=qy<=y1+4):
                    for hx,hy in hv:
                        dd=((hx-qx)**2+(hy-qy)**2)**.5
                        if dd<3 and (best is None or dd<best[0]):
                            ln=((qx-px)**2+(qy-py)**2)**.5 or 1
                            best=(dd,qx+(qx-px)/ln*3,qy+(qy-py)/ln*3)
        if best:out[code]=(best[1],best[2])
    return out
def extract(pdf,maxr=36,maxfrac=0.18):
    pg=fitz.open(pdf)[0];W,H=int(pg.rect.width*S)+2,int(pg.rect.height*S)+2
    wall=np.zeros((H,W),np.uint8)
    for pl in lines(pg):
        a=np.array([(x*S,y*S) for x,y in pl],np.int32).reshape(-1,1,2);cv2.polylines(wall,[a],False,255,1)
    boxes=[];lab=labels(pg,boxes);ld=leaders(pg,boxes,wall_width(pg)+0.01)
    lab=[(c,ld[c][0],ld[c][1]) if c in ld else (c,x,y) for c,x,y in lab]
    pts=[(c,int(x*S),int(y*S)) for c,x,y in lab]
    done={};rad={}
    # drop the page frame / outer lines: a room must not touch the image border
    for r in range(0,maxr+1):
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)) if r else None
        m=cv2.dilate(wall,k) if r else wall
        n,cc=cv2.connectedComponents((m==0).astype(np.uint8),connectivity=4)
        # labels per component
        cnt={}
        for c,x,y in pts:
            if 0<=y<H and 0<=x<W:
                if cc[y,x]==0:                                   # label sits on a wall line: use the nearest open pixel
                    y0,y1,x0,x1=max(0,y-12),min(H,y+13),max(0,x-12),min(W,x+13);sub=cc[y0:y1,x0:x1]
                    yy,xx=np.nonzero(sub)
                    if not len(yy):continue
                    j=np.argmin((yy+y0-y)**2+(xx+x0-x)**2);i=sub[yy[j],xx[j]]
                else:i=cc[y,x]
                if i: cnt.setdefault(i,[]).append(c)
        sizes=np.bincount(cc.ravel(),minlength=n)
        for i,cs in cnt.items():
            if len(cs)!=1:continue
            c=cs[0]
            if c in done:continue
            if sizes[i]>maxfrac*H*W:continue
            ys,xs=np.where(cc==i)
            if xs.min()<=1 or ys.min()<=1 or xs.max()>=W-2 or ys.max()>=H-2:continue
            done[c]=(cc==i);rad[c]=r
    return pg,wall,lab,done,rad
def to_polys(pg,wall,done,rad):
    H,W=wall.shape;L=np.zeros((H,W),np.int32);ids={c:i+1 for i,c in enumerate(done)}
    free=(wall==0)
    for c in sorted(done,key=lambda c:(rad[c],done[c].sum())):
        m=done[c]&(L==0);L[m]=ids[c]
    for it in range(max(rad.values(),default=0)):
        grown=L.copy()
        for c,i in ids.items():
            r=rad[c]
            if it>=r:continue
            mk=((L==i).astype(np.uint8))
            d=cv2.dilate(mk,np.ones((3,3),np.uint8))>0
            take=d&free&(grown==0)&(L==0)
            grown[take]=i
        L=grown
    out={}
    for c,i in ids.items():
        m=(L==i).astype(np.uint8)
        cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        if not cs:continue
        cn=max(cs,key=cv2.contourArea);ap=cv2.approxPolyDP(cn,1.2,True).reshape(-1,2)
        if len(ap)<3:continue
        out[c]=[[round(x/S,2),round(y/S,2)] for x,y in ap]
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
def sheet(pdf,gap=12):
    """-> drawings [{name,scc,floor,rooms{code:poly}}] in PDF points. Pieces of line work are grouped by gap; each room goes to the nearest drawing title
    whose floor matches the room code's floor letter (G0001 = Ground, F0001 = First, S = Second, T = Third, B = Basement, M = Mezzanine)."""
    pg,wall,lab,done,rad=extract(pdf);polys=to_polys(pg,wall,done,rad)
    T=[t for t in titles(pg) if t['floor']!='Roof']
    def cen(p):a=np.array(p);return a[:,0].mean(),a[:,1].mean()
    # nearest title with the right floor; ties between two buildings' same floor are settled by the cluster of line work the room sits in
    H,W=wall.shape;k=int(gap*S)
    n,cc=cv2.connectedComponents((cv2.dilate(wall,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,2*k+1)))>0).astype(np.uint8),connectivity=8)
    def cl(x,y):
        px,py=int(x*S),int(y*S)
        return int(cc[py,px]) if 0<=py<H and 0<=px<W else 0
    boxes={}
    for i in range(1,n):
        ys,xs=np.where(cc==i)
        if len(xs)>40:boxes[i]=(xs.min()/S,ys.min()/S,xs.max()/S,ys.max()/S)
    def dist(t,b):
        dx=max(b[0]-t['x'],0,t['x']-b[2]);dy=max(b[1]-t['y'],0,t['y']-b[3]);return (dx*dx+dy*dy)**.5
    # cluster -> title, per floor letter
    assign={}
    seeds=[(c,cen(p)) for c,p in polys.items()]
    for c,(x,y) in seeds:
        fl=PFX.get(c[0]);cand=[t for t in T if t['floor']==fl or (fl=='Ground' and t['floor']=='Ground')]
        if not cand:continue
        ci=cl(x,y);b=boxes.get(ci)
        if b:t=min(cand,key=lambda t:dist(t,b)+0.02*((t['x']-x)**2+(t['y']-y)**2)**.5)
        else:t=min(cand,key=lambda t:(t['x']-x)**2+(t['y']-y)**2)
        assign[c]=t
    out={}
    for c,t in assign.items():
        key=(t['name'],t['scc'],t['floor'],round(t['x']),round(t['y']))
        d=out.setdefault(key,{'name':t['name'],'scc':t['scc'],'floor':t['floor'],'rooms':{}})
        d['rooms'][c]=polys[c]
    return {'page':[pg.rect.width,pg.rect.height],'labels':sorted({c for c,_,_ in lab}),'drawings':list(out.values()),'missing':sorted({c for c,_,_ in lab}-set(polys))}
if __name__=='__main__':
    r=sheet(sys.argv[1])
    if len(sys.argv)>2:json.dump(r,open(sys.argv[2],'w'))
    for d in r['drawings']:print(' ',d['name'],d['scc'],d['floor'],'rooms',len(d['rooms']))
    print('  labels',len(r['labels']),'missing',r['missing'])
