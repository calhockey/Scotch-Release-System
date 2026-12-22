"""Changes made after routed.ses was saved, applied by finish.py.
H2 moved from (157.2, 121.0) to (153.85, 119.85), because its screw would have met the hook pin's
hole in the latch bulkhead. The V_SYS feeds to C4, R24, U6 and C14 now go round it on the back,
V_CAP jogs to leave room for them, L1 moved 0.3 mm, and TP7 sits on C5's 3V3 vias."""
import pcbnew, pos
mm=pcbnew.FromMM; V=lambda p: pcbnew.VECTOR2I(mm(p[0]),mm(p[1]))
F,B=pcbnew.F_Cu,pcbnew.B_Cu
def apply(b):
    fp={f.GetReference():f for f in b.GetFootprints()}            # the session file also restores old positions
    fp['H2'].SetPosition(V(pos.HOLES[1]))
    for r in ('TP7','L1'): fp[r].SetPosition(V(pos.P[r][:2]))
    near=lambda q,p: abs(q.x/1e6-p[0])<.03 and abs(q.y/1e6-p[1])<.03
    inbox=lambda q: 150.6<q.x/1e6<157.5 and 115.3<q.y/1e6<129.4
    for t in list(b.GetTracks()):
        s,e=t.GetStart(),t.GetEnd(); n=t.GetNetname(); kill=False
        if n=='/V_SYS': kill=inbox(s) or inbox(e)
        elif n=='/V_CAP': kill=t.GetLayer()==B and (near(s,(135.7,133.4)) and near(e,(157.1,112)))
        elif n=='GND': kill=near(s,(150.95,116.2)) or near(e,(150.95,116.2))
        elif n=='+3V3': kill=t.GetLayer()==B and any(near(q,(151.3,122.6)) or near(q,(149.65,124.25)) for q in (s,e)) or near(s,(149.85,124.35)) or near(e,(149.85,124.35))
        if kill: b.Delete(t)
    def tr(net,pts,w,layer=F):
        for a,c in zip(pts,pts[1:]):
            t=pcbnew.PCB_TRACK(b); t.SetStart(V(a)); t.SetEnd(V(c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(b.FindNet(net)); b.Add(t)
    def via(net,p,d=.6,h=.3):
        v=pcbnew.PCB_VIA(b); v.SetPosition(V(p)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(b.FindNet(net)); b.Add(v)
    S='/V_SYS'
    for p in ((150.8,119.75),(150.8,120.6),(153.3,128.2),(157.1,116.8)): via(S,p)
    via(S,(153.2,116.4),.45,.2)                                   # between U6's pin rows
    tr(S,[(153.3,132.9),(153.3,123.6),(150.8,121.1),(150.8,119.75)],.8,B)
    tr(S,[(153.3,124.0),(156.8,120.5),(156.8,117.1),(157.1,116.8),(153.6,116.8),(153.2,116.4)],.4,B)
    tr(S,[(149.85,119.75),(150.8,119.75),(150.8,120.6)],.6)
    tr(S,[(153.3,128.2),(152.975,128.6),(152.975,129.3)],.4)
    tr(S,[(153.2,116.4),(153.2,115.85),(152.6,115.25),(152.062,115.25)],.4)
    tr(S,[(156.2,115.825),(157.1,116.8)],.4)
    tr('+3V3',[(149.5,124.0),(149.5,125.2)],.4)
    tr('/V_CAP',[(135.7,133.4),(147.6,121.5),(147.6,120.6),(152.9,115.3),(153.8,115.3),(157.1,112)],.8,B)
    via('GND',(150.6,115.9)); tr('GND',[(152.062,116.2),(150.9,116.2),(150.6,115.9)],.3)
