"""Silkscreen: connector, LED and test pad names, then part references wherever they fit.
Text never sits on pads, vias holes, other silk or the board edge. run(board) returns what did not fit."""
import math, pcbnew, pos
mm=pcbnew.FromMM; M=pcbnew.ToMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
def box(i,g=0.): bb=i.GetBoundingBox(); return (M(bb.GetLeft())-g,M(bb.GetTop())-g,M(bb.GetRight())+g,M(bb.GetBottom())+g)
SP=[(0,0)]+[(r*.3*math.cos(k*math.pi/8),r*.3*math.sin(k*math.pi/8)) for r in range(1,24) for k in range(16)]
def run(b):
    F,B=pcbnew.F_SilkS,pcbnew.B_SilkS; miss=[]
    fp={f.GetReference():f for f in b.GetFootprints()}
    ob={F:[],B:[]}
    for f in fp.values():
        f.Reference().SetVisible(False)
        for p in f.Pads():
            for s,c in ((F,pcbnew.F_Cu),(B,pcbnew.B_Cu)):
                if p.IsOnLayer(c) or p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH): ob[s].append(box(p,.2))
        for g in f.GraphicalItems():
            if g.GetLayer() in ob and g.GetClass()!='PCB_TEXT': ob[g.GetLayer()].append(box(g,.1))
    x0,y0,x1,y1=pos.E1
    rounds=[(x,y,r+.35) for x,y,r in pos.NOTCH+[pos.BOSS,pos.PEG]]+[(x,y,2.1) for x,y in pos.HOLES]
    def ok(r,l,tight):
        if r[0]<x0+.4 or r[1]<y0+.4 or r[2]>x1-.4 or r[3]>y1-.4: return False
        for x,y,q in rounds:
            if math.hypot(max(r[0]-x,0,x-r[2]),max(r[1]-y,0,y-r[3]))<q: return False
        return not any(r[0]<o[2] and o[0]<r[2] and r[1]<o[3] and o[1]<r[3] for o in ob[l])
    def put(t,x,y,l,lim,size,angs=(0,90)):
        t.SetLayer(l); t.SetTextSize(V(size,size)); t.SetTextThickness(mm(.15)); t.SetMirrored(l==B)
        for dx,dy in SP:
            if math.hypot(dx,dy)>lim: break
            for a in angs:
                t.SetTextAngleDegrees(a); t.SetPosition(V(x+dx,y+dy)); r=box(t)
                if ok(r,l,0): ob[l].append((r[0]-.1,r[1]-.1,r[2]+.1,r[3]+.1)); return True
        return False
    def label(s,x,y,l=F,lim=4.,size=.8,angs=(0,90)):
        t=pcbnew.PCB_TEXT(b); t.SetText(s)
        if put(t,x,y,l,lim,size,angs): b.Add(t)
        else: miss.append(s)
    def pad(r,n): p=next(p for p in fp[r].Pads() if p.GetNumber()==n).GetPosition(); return M(p.x),M(p.y)
    at=lambda r:(M(fp[r].GetPosition().x),M(fp[r].GetPosition().y))
    H=(0,)
    x,y=pad('J5','1'); label('+BATT-',x+1,y-3,F,3,angs=H); label('+',x-1.6,y,B,2.5,1.2,H); label('-',x+3.6,y,B,2.5,1.2,H)
    x,y=pad('J6','1'); label('PWR SW',x+.75,y-2.6,F,4,angs=H)
    for n,s in zip('1234',('S-','S+','GND','LT')): x,y=pad('J3',n); label(s,x,y+2.4,B,3.5,angs=(90,0))
    x,y=pad('J3','2'); label('SOL',x+2,y-3,F,9)
    x,y=at('J2'); label('USB',x,y,F,6,1.)
    x,y=at('U2'); label('LORA',x,y,F,3,1.2,H); label('SCOTCH RECEIVER',x,y,B,3,1.2,H); label('v0.2  2026-12',x,y+2.5,B,3,.8,H)
    for r,s in (('SW2','BOOT'),('SW1','RST'),('D1','CHG'),('D3','RED'),('D4','GRN')):
        x,y=at(r); label(s,x,y,B if fp[r].IsFlipped() else F,4.5)
    for r,s in (('TP1','TX'),('TP2','RX'),('TP3','GND'),('TP4','VBUS'),('TP5','VSYS'),('TP6','VBAT'),('TP7','3V3'),('TP8','PWREN'),('TP9','EN'),('TP10','BOOT'),('TP11','GND'),('TP12','VCAP 20V')):
        label(s,*at(r),B,4.5)
    label('MODE',*at('JP1'),B,4)
    for i,s in enumerate(('3V3','15','39','40','41','42','47','GND'),1): x,y=pad('J4',str(i)); label(s,x,y+1.6,B,1.8,.8,(90,0))
    for f in sorted(fp.values(),key=lambda f:-f.GetBoundingBox(False).GetArea()):
        r=f.GetReference()
        if r[0] in 'JH' or r[:2] in ('TP','SW'): continue
        t=f.Reference(); c=f.GetBoundingBox(False).GetCenter()
        if put(t,M(c.x),M(c.y),F,2.4,.8): t.SetVisible(True)
        else: miss.append(r)
    for f in fp.values():      # library text below the fab's minimum
        for g in f.GraphicalItems():
            if g.GetClass()=='PCB_TEXT' and g.GetLayer() in (F,B): g.SetTextSize(V(.8,.8)); g.SetTextThickness(mm(.15))
    return miss
