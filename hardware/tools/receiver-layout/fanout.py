import pcbnew, math
mm=pcbnew.FromMM; M=pcbnew.ToMM
def run(b, nets=('GND','+3V3'), skip=(), vd=0.6, vdr=0.3, keep=()):
    """Drop a via next to every SMD pad on plane nets (short stub), avoiding other copper."""
    pads=sorted((p for f in b.GetFootprints() for p in f.Pads()),key=lambda p:(p.GetParentFootprint().GetReference(),p.GetNumber(),p.GetPosition().x,p.GetPosition().y))
    vias=[(M(t.GetPosition().x),M(t.GetPosition().y)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
    segs=[(M(t.GetStart().x),M(t.GetStart().y),M(t.GetEnd().x),M(t.GetEnd().y),M(t.GetWidth()),t.GetNetname()) for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
    eb=b.GetBoardEdgesBoundingBox(); E=(M(eb.GetLeft()),M(eb.GetTop()),M(eb.GetRight()),M(eb.GetBottom()))
    pb=[]
    for p in pads:
        bb=p.GetBoundingBox(); pb.append((M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom()),p.GetNetname(),p))
    def dseg(px,py,x1,y1,x2,y2):
        dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        t=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L))
        return math.hypot(px-x1-t*dx,py-y1-t*dy)
    def ok(x,y,net,own):
        r=vd/2
        if x-r<E[0]+0.5 or x+r>E[2]-0.5 or y-r<E[1]+0.5 or y+r>E[3]-0.5: return False
        for k in keep:
            if k[0]-r<x<k[2]+r and k[1]-r<y<k[3]+r: return False
        for (l,t,rr,bo,n,p) in pb:
            gap=0.2 if n!=net else 0.1
            if p is own: continue
            dx=max(l-x,0,x-rr); dy=max(t-y,0,y-bo)
            if math.hypot(dx,dy)<r+gap: return False
        for vx,vy in vias:
            if math.hypot(vx-x,vy-y)<vd+0.25: return False
        for s in segs:
            if s[5]!=net and dseg(x,y,*s[:4])<r+s[4]/2+0.2: return False
        return True
    def stub_ok(cx,cy,x,y,net,own,w):
        for i in range(1,8):
            px=cx+(x-cx)*i/8; py=cy+(y-cy)*i/8
            for (l,t,rr,bo,n,p) in pb:
                if p is own or n==net: continue
                dx=max(l-px,0,px-rr); dy=max(t-py,0,py-bo)
                if math.hypot(dx,dy)<w/2+0.2: return False
        return True
    added=0
    for p in pads:
        n=p.GetNetname()
        if n not in nets or p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD: continue
        ref=p.GetParentFootprint().GetReference()
        if (ref,p.GetNumber()) in skip or ref in skip: continue
        c=p.GetPosition(); cx,cy=M(c.x),M(c.y)
        bb=p.GetBoundingBox(); hw=M(bb.GetWidth())/2; hh=M(bb.GetHeight())/2
        # direction preference: away from footprint centre
        fc=p.GetParentFootprint().GetPosition(); ax,ay=cx-M(fc.x),cy-M(fc.y)
        base=math.atan2(ay,ax) if (ax or ay) else 0
        done=False
        for dist in (0.0,0.3,0.6,1.0,1.5):
            for k in (0,1,-1,2,-2,3,-3,4):
                a=base+k*math.pi/4
                ex=hw*abs(math.cos(a))+hh*abs(math.sin(a))
                d=ex+vd/2+0.15+dist
                x=cx+d*math.cos(a); y=cy+d*math.sin(a)
                x=round(x*20)/20; y=round(y*20)/20
                sw=0.2 if min(hw,hh)<0.25 else 0.3
                if ok(x,y,n,p) and stub_ok(cx,cy,x,y,n,p,sw):
                    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y))); v.SetWidth(mm(vd)); v.SetDrill(mm(vdr)); v.SetNet(p.GetNet()); b.Add(v)
                    t=pcbnew.PCB_TRACK(b); t.SetStart(c); t.SetEnd(v.GetPosition()); t.SetWidth(mm(sw)); t.SetLayer(pcbnew.F_Cu); t.SetNet(p.GetNet()); b.Add(t)
                    vias.append((x,y)); segs.append((cx,cy,x,y,0.3,n)); added+=1; done=True; break
            if done: break
        if not done: print('no fanout for',ref,p.GetNumber(),n)
    return added

def stitch(b, keep, pitch=3.0, vd=0.6, vdr=0.3, net='GND'):
    pads=sorted((p for f in b.GetFootprints() for p in f.Pads()),key=lambda p:(p.GetParentFootprint().GetReference(),p.GetNumber(),p.GetPosition().x,p.GetPosition().y))
    vias=[(M(t.GetPosition().x),M(t.GetPosition().y)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
    segs=[(M(t.GetStart().x),M(t.GetStart().y),M(t.GetEnd().x),M(t.GetEnd().y),M(t.GetWidth())) for t in b.GetTracks() if t.GetClass()!='PCB_VIA']
    cys=[]
    for f in b.GetFootprints():
        if f.GetReference()=='U1':
            bb=f.GetBoundingBox(False,False); c=f.GetPosition()
            cys.append((M(c.x)-9.2,M(c.y)-12.9,M(c.x)+9.2,M(c.y)+13.0)); continue
        cy=f.GetCourtyard(pcbnew.F_CrtYd)
        bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False,False)
        cys.append((M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())))
    eb=b.GetBoardEdgesBoundingBox(); E=(M(eb.GetLeft()),M(eb.GetTop()),M(eb.GetRight()),M(eb.GetBottom()))
    def dseg(px,py,x1,y1,x2,y2):
        dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        t=0 if L==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L))
        return math.hypot(px-x1-t*dx,py-y1-t*dy)
    n=b.FindNet(net); r=vd/2; added=0
    y=E[1]+1.5
    while y<E[3]-1.0:
        x=E[0]+1.5
        while x<E[2]-1.0:
            good=True
            for k in keep+cys:
                if k[0]-r-0.1<x<k[2]+r+0.1 and k[1]-r-0.1<y<k[3]+r+0.1: good=False;break
            if good:
                for p in pads:
                    bb=p.GetBoundingBox()
                    dx=max(M(bb.GetLeft())-x,0,x-M(bb.GetRight())); dy=max(M(bb.GetTop())-y,0,y-M(bb.GetBottom()))
                    if math.hypot(dx,dy)<r+0.3: good=False;break
            if good and any(math.hypot(vx-x,vy-y)<vd+0.6 for vx,vy in vias): good=False
            if good and any(dseg(x,y,*s[:4])<r+s[4]/2+0.25 for s in segs): good=False
            if good:
                v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y))); v.SetWidth(mm(vd)); v.SetDrill(mm(vdr)); v.SetNet(n); b.Add(v)
                vias.append((x,y)); added+=1
            x+=pitch
        y+=pitch
    return added
