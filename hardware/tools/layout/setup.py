import pcbnew
mm=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
HOLES=[(104.0,178.0),(148.5,145.5),(104.0,154.0),(147.6,180.1)]
def run(b,X0,Y0,W,H):
    b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER); b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    b.SetLayerName(pcbnew.In1_Cu,'In1.Cu'); b.SetLayerName(pcbnew.In2_Cu,'In2.Cu')
    for z in list(b.Zones()): b.Remove(z)
    for t in list(b.GetTracks()): b.Remove(t)
    fp={f.GetReference():f for f in b.GetFootprints()}
    # antenna keepout on every copper layer
    for z in fp['U1'].Zones():
        z.SetLayerSet(pcbnew.LSET.AllCuMask(4))
    def rect(x0,y0,x1,y1): return [V(x0,y0),V(x1,y0),V(x1,y1),V(x0,y1)]
    def zone(net,layers,pts,prio=0,rule=None,name=''):
        z=pcbnew.ZONE(b)
        ls=pcbnew.LSET()
        for l in layers: ls.AddLayer(l)
        z.SetLayerSet(ls)
        o=z.Outline(); o.NewOutline()
        for p in pts: o.Append(p.x,p.y)
        if rule:
            z.SetIsRuleArea(True)
            z.SetDoNotAllowTracks('t' in rule); z.SetDoNotAllowVias('v' in rule); z.SetDoNotAllowZoneFills('z' in rule)
            z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        else:
            z.SetNet(b.FindNet(net)); z.SetAssignedPriority(prio)
            z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.2))
            z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetZoneName(name)
        b.Add(z); return z
    bd=rect(X0,Y0,X0+W,Y0+H)
    import math
    for f in [f for f in b.GetFootprints() if f.GetReference().startswith('H')]: b.Remove(f)
    for i,(hx,hy) in enumerate(HOLES,1):
        h=pcbnew.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty','MountingHole_3.2mm_M3')
        h.SetReference('H%d'%i); h.SetValue('M3'); h.SetPosition(V(hx,hy)); h.Reference().SetVisible(False); b.Add(h)
        zone(None,[pcbnew.F_Cu,pcbnew.B_Cu],[V(hx+3.6*math.cos(a*math.pi/12),hy+3.6*math.sin(a*math.pi/12)) for a in range(24)],rule='tv',name='boss_H%d'%i)
    allcu=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]
    e=0.55
    for r in ((X0,Y0,X0+W,Y0+e),(X0,Y0+H-e,X0+W,Y0+H),(X0,Y0,X0+e,Y0+H),(X0+W-e,Y0,X0+W,Y0+H)):
        zone(None,allcu,rect(*r),rule='tv',name='edge')
    zone('GND',[pcbnew.In1_Cu],bd,0,name='GND_plane')
    zone('+3V3',[pcbnew.In2_Cu],bd,0,name='3V3_plane')
    zone('GND',[pcbnew.F_Cu],bd,0,name='GND_top')
    zone('GND',[pcbnew.B_Cu],bd,0,name='GND_bot')
    # E22: no tracks/vias under module body, no 3V3 plane under it
    u2=fp['U2'].GetBoundingBox(False,False)
    c=fp['U2'].GetPosition(); 
    ex=(pcbnew.ToMM(c.x),pcbnew.ToMM(c.y))
    zone(None,[pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu],rect(ex[0]-9.4,ex[1]-5.9,ex[0]+9.4,ex[1]+5.9),rule='tv',name='E22_keepout')
    zone(None,[pcbnew.In2_Cu],rect(ex[0]-10.3,ex[1]-7.0,ex[0]+10.3,ex[1]+7.0),rule='z',name='E22_no_3V3')
    # TPS63802 quiet ground island (AGND + FB) - no top pour
    u3=fp['U3'].GetPosition(); ux,uy=pcbnew.ToMM(u3.x),pcbnew.ToMM(u3.y)
    zone(None,[pcbnew.F_Cu],rect(ux-5.0,uy-1.3,ux-0.55,uy+2.6),rule='z',name='TPS63802_AGND')
    for ref,num in (('R3','1'),('U3','3'),('U3','2'),('U3','8')):
        for p in fp[ref].Pads():
            if p.GetNumber()==num: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)
    for p in fp['J2'].Pads():
        if p.GetNumber()=='SH': p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    def pad(ref,num):
        for p in fp[ref].Pads():
            if p.GetNumber()==num: return p
    def tr(pts,w,net,layer=pcbnew.F_Cu):
        n=b.FindNet(net)
        for a,c in zip(pts,pts[1:]):
            t=pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(n); b.Add(t)
    def via(p,net,d=0.6,dr=0.3):
        v=pcbnew.PCB_VIA(b); v.SetPosition(p); v.SetWidth(mm(d)); v.SetDrill(mm(dr)); v.SetNet(b.FindNet(net)); b.Add(v)
    P=lambda r,n: pad(r,n).GetPosition()
    off=lambda p,dx,dy: pcbnew.VECTOR2I(p.x+mm(dx),p.y+mm(dy))
    # TPS63802 power loop (TI SLVSEU9 layout guidelines)
    tr([P('U3','10'),off(P('U3','10'),0.45,0),off(P('U3','10'),0.45,-0.4)],0.25,'/V_SYS'); tr([off(P('U3','10'),0.45,-0.4),off(P('U3','10'),0.8,-0.75),P('C4','1')],0.4,'/V_SYS')
    tr([P('U3','9'),off(P('U3','9'),0.55,0)],0.25,'Net-(U3-L1)'); tr([off(P('U3','9'),0.55,0),P('L1','1')],0.3,'Net-(U3-L1)')
    tr([P('U3','7'),off(P('U3','7'),0.55,0)],0.25,'Net-(U3-L2)'); tr([off(P('U3','7'),0.55,0),P('L1','2')],0.3,'Net-(U3-L2)')
    tr([P('U3','6'),off(P('U3','6'),0.45,0),off(P('U3','6'),0.45,0.4)],0.25,'+3V3'); tr([off(P('U3','6'),0.45,0.4),off(P('U3','6'),0.8,0.75),P('C5','1')],0.4,'+3V3')
    # quiet ground: R3 -> AGND pin3 -> GND pin2, joined to power GND pin8 at one point
    tr([P('R3','1'),P('U3','3')],0.25,'GND')
    tr([P('U3','3'),P('U3','2')],0.25,'GND')
    tr([P('U3','3'),P('U3','8')],0.25,'GND')
    via(off(P('U3','3'),0.95,0),'GND',0.45,0.2)
    tr([P('U3','4'),off(P('U3','4'),-0.7,0),P('R4','1')],0.2,'Net-(U3-FB)')
    tr([P('R4','1'),P('R3','2')],0.2,'Net-(U3-FB)')
    # GND vias at the cap grounds
    for r in ('C4','C5'):
        via(off(P(r,'2'),0.0,(-1.0 if r=='C4' else 1.0)),'GND')
        tr([P(r,'2'),off(P(r,'2'),0.0,(-1.0 if r=='C4' else 1.0))],0.4,'GND')

    import fanout
    for n in ('8','17'):
        q=P('J1',n); via(off(q,0,1.45),'GND',0.45,0.2); tr([q,off(q,0,1.45)],0.2,'GND')
    ux,uy=pcbnew.ToMM(fp['U2'].GetPosition().x),pcbnew.ToMM(fp['U2'].GetPosition().y)
    keep=[(ux-9.4,uy-5.9,ux+9.4,uy+5.9),(X0,Y0,X0+W,Y0+6.3)]+[(hx-3.7,hy-3.7,hx+3.7,hy+3.7) for hx,hy in HOLES]
    # ESP32 exposed pad: 4 thermal vias
    c=fp['U1'].GetPosition(); cx,cy=pcbnew.ToMM(c.x),pcbnew.ToMM(c.y)
    for dx,dy in ((-2.2,1.76),(-0.8,1.76),(-2.2,3.16),(-0.8,3.16)):
        via(V(cx+dx,cy+dy),'GND',0.45,0.2)
    print('fanout',fanout.run(b,skip={('R3','1'),('U3','2'),('U3','3'),('U3','8'),('U1',''),('U1','41')},keep=keep))
