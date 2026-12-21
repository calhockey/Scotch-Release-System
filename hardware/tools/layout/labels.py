import pcbnew,sys
mm=pcbnew.FromMM; M=pcbnew.ToMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
b=pcbnew.LoadBoard(sys.argv[1])
fp={f.GetReference():f for f in b.GetFootprints()}
for r,f in fp.items():
    if r.startswith('TP') or r in ('J3','J4','J5','J6','J2','SW1','SW2','D3','D4','D1','C5','R17'): f.Reference().SetVisible(False)
def pad(r,n):
    for p in fp[r].Pads():
        if p.GetNumber()==n: return M(p.GetPosition().x),M(p.GetPosition().y)
obst=[]
for f in b.GetFootprints():
    for p in f.Pads():
        bb=p.GetBoundingBox(); obst.append((M(bb.GetLeft())-0.2,M(bb.GetTop())-0.2,M(bb.GetRight())+0.2,M(bb.GetBottom())+0.2))
    for g in list(f.GraphicalItems())+[f.Reference()]:
        if g.GetLayer()==pcbnew.F_SilkS and (g.GetClass()!='PCB_FIELD' or g.IsVisible()):
            bb=g.GetBoundingBox(); obst.append((M(bb.GetLeft())-0.1,M(bb.GetTop())-0.1,M(bb.GetRight())+0.1,M(bb.GetBottom())+0.1))
eb=b.GetBoardEdgesBoundingBox(); E=(M(eb.GetLeft())+0.5,M(eb.GetTop())+6.8,M(eb.GetRight())-0.5,M(eb.GetBottom())-0.5)
miss=[]
def force(txt,x,y,size=0.8,ang=0):
    t=pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(V(size,size)); t.SetTextThickness(mm(0.15))
    t.SetTextAngleDegrees(ang); t.SetPosition(V(x,y)); b.Add(t); bb=t.GetBoundingBox()
    obst.append((M(bb.GetLeft())-0.1,M(bb.GetTop())-0.1,M(bb.GetRight())+0.1,M(bb.GetBottom())+0.1))
import math
LIM=99
def spiral(rmax=4.0):
    out=[]
    for i in range(1,int(rmax/0.3)+1):
        rr=i*0.3
        for k in range(16): out.append((rr*math.cos(k*math.pi/8),rr*math.sin(k*math.pi/8)))
    return out
SP=spiral(6.0)
def label(txt,x,y,size=0.8,cands=((0,0),),just=0):
    cands=list(cands)+SP
    t=pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(V(size,size)); t.SetTextThickness(mm(0.15 if size<1 else 0.18))
    for ang,dx,dy in [(a,dx,dy) for a in (0,90) for dx,dy in cands]:
        t.SetTextAngleDegrees(ang)
        t.SetPosition(V(x+dx,y+dy)); bb=t.GetBoundingBox()
        r=(M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom()))
        if r[0]<E[0] or r[2]>E[2] or r[1]<E[1] or r[3]>E[3]: continue
        if any(not (r[2]<=o[0] or o[2]<=r[0] or r[3]<=o[1] or o[3]<=r[1]) for o in obst): continue
        if (dx*dx+dy*dy)**.5>LIM: continue
        b.Add(t); obst.append((r[0]-0.1,r[1]-0.1,r[2]+0.1,r[3]+0.1)); return True
    miss.append(txt); return False
ring=[(0,-1.9),(0,1.9),(-2.6,0),(2.6,0),(0,-2.6),(0,2.6),(-3.4,0),(3.4,0),(-2.2,-1.9),(2.2,-1.9),(-2.2,1.9),(2.2,1.9),(0,-3.2),(0,3.2),(-4.2,0),(4.2,0)]
# test pads: name next to each pad
x,y=pad('TP6','1'); force('VBAT',x-2.1,y,0.8,90)
x,y=pad('TP7','1'); force('3V3',x,y+2.2,0.8)
for r,n in [('TP1','TX'),('TP2','RX'),('TP3','GND'),('TP4','VBUS'),('TP5','VSYS'),('TP8','PWREN'),('TP9','EN'),('TP10','BOOT'),('TP11','GND')]:
    x,y=pad(r,'1'); label(n,x,y,0.8,ring)
# connectors
x,y=pad('J5','1'); force('+',x,y-3.2,1.0); x2,y2=pad('J5','2'); force('-',x2,y2-3.2,1.0); force('BATT',(x+x2)/2,y-4.4,0.8)
x,y=pad('J6','1'); x2,_=pad('J6','2'); force('PWR SW',(x+x2)/2,y-2.4,0.8)
x,y=pad('J3','2'); force('ARM FIRE GND',x,y+3.55,0.8)
x,y=pad('J2','A6'); label('USB',x,y,1.0,[(2.0,-7.2),(2.0,7.2),(3.0,-7.2),(3.0,7.2),(-0.5,-7.0)])
for i,t in enumerate(['3V3','IO2','IO39','IO40','IO41','IO42','IO47','GND'],1):
    x,y=pad('J4',str(i))
    tb=pcbnew.PCB_TEXT(b); tb.SetText(t); tb.SetLayer(pcbnew.B_SilkS); tb.SetMirrored(True)
    tb.SetTextSize(V(0.8,0.8)); tb.SetTextThickness(mm(0.15)); tb.SetPosition(V(x-2.9,y)); b.Add(tb)

for r,t in (('SW2','BOOT'),('D1','CHG'),('J1','E-PAPER'),('U2','LORA')):
    f=fp[r]; x,y=M(f.GetPosition().x),M(f.GetPosition().y)
    if r=='J1': label(t,x,y,1.0,[(0,4.6),(0,5.3),(-11.5,1),(11.5,1)])
    elif r=='U2': label(t,x,y,1.0,[(0,0)])
    else: label(t,x,y,0.8,ring+[(-5.5,0),(5.5,0)])
f=fp['SW1']; force('RST',M(f.GetPosition().x)+2.1,M(f.GetPosition().y)+2.7,0.8)
for r,tx in (('D3','RED'),('D4','GRN')):
    f=fp[r]; force(tx,M(f.GetPosition().x)+3.1,M(f.GetPosition().y),0.8)
label('SCOTCH TRANSMITTER',110.5,163,1.0,[(0,0),(0,2),(0,-2)])
label('v0.1 2026-12',110.5,165,0.8,[(0,0),(0,1.5),(0,2.5),(2,0)])
print('missed',miss)
b.Save(sys.argv[2])
