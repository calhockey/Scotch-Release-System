"""Planes, keep-outs and the hand-routed parts (buck-boost loop, USB pair), then a via for
every GND/3V3 pad. Usage: route.py board.kicad_pcb"""
import sys, os, math, pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pos, fanout
F,I1,I2,B=pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu
mm=pcbnew.FromMM; M=pcbnew.ToMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
b=pcbnew.LoadBoard(sys.argv[1])
b.SetLayerType(I1,pcbnew.LT_POWER); b.SetLayerType(I2,pcbnew.LT_POWER)
fp={f.GetReference():f for f in b.GetFootprints()}
def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def circ(x,y,r,n=32): return [(x+r*math.cos(2*math.pi*a/n),y+r*math.sin(2*math.pi*a/n)) for a in range(n)]
def zone(net,layers,pts,rule=None,name=''):
    z=pcbnew.ZONE(b); ls=pcbnew.LSET(); [ls.AddLayer(l) for l in layers]; z.SetLayerSet(ls)
    o=z.Outline(); o.NewOutline(); [o.Append(mm(x),mm(y)) for x,y in pts]
    if rule:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks('t' in rule); z.SetDoNotAllowVias('v' in rule); z.SetDoNotAllowZoneFills('z' in rule)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(b.FindNet(net)); z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.2))
        z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.3)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetZoneName(name); b.Add(z)
for z in fp['U1'].Zones(): z.SetLayerSet(pcbnew.LSET.AllCuMask(4))
x0,y0,x1,y1=pos.E1; allcu=[F,I1,I2,B]; e=0.5
for r in ((x0,y0,x1,y0+e),(x0,y1-e,x1,y1),(x0,y0,x0+e,y1),(x1-e,y0,x1,y1)): zone(None,allcu,rect(*r),'tv','edge')
for x,y,r in pos.NOTCH: zone(None,allcu,circ(x,y,r+e),'tv','notch')
zone(None,allcu,circ(*pos.BOSS[:2],pos.BOSS[2]+.35),'tv','catch_boss')
for i,(x,y) in enumerate(pos.HOLES,1): zone(None,[F,B],circ(x,y,2.3),'tvz','screw_H%d'%i)
bd=rect(x0,y0,x1,y1)
zone('GND',[I1],bd,name='GND_plane'); zone('+3V3',[I2],bd,name='3V3_plane'); zone('GND',[F],bd,name='GND_top'); zone('GND',[B],bd,name='GND_bot')
ux,uy=pos.P['U2'][:2]; uyE=uy; E22=(ux-9.4,uy-5.9,ux+9.4,uy+5.9)
zone(None,allcu,rect(E22[0],uy-4.95,E22[2],uy+4.95),'tv','E22_keepout')
zone(None,[B],rect(E22[0],uy-7.1,ux+8.9,uy+7.7),'t','E22_back')        # nothing passes behind the module body
zone(None,allcu,circ(*pos.PEG[:2],pos.PEG[2]+e),'tv','peg')
ux,uy=pos.P['U3'][:2]
zone(None,[F],rect(ux-5.0,uy-1.3,ux-0.55,uy+2.6),'z','TPS63802_AGND')
def pad(r,n): return next(p for p in fp[r].Pads() if p.GetNumber()==n)
P=lambda r,n:(M(pad(r,n).GetPosition().x),M(pad(r,n).GetPosition().y))
off=lambda p,dx,dy:(p[0]+dx,p[1]+dy)
for r,n in (('R3','1'),('U3','3'),('U3','8')): pad(r,n).SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)
for p in fp['J2'].Pads():
    if p.GetNumber()=='SH': p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
def tr(pts,w,net,layer=F):
    for a,c in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(b.FindNet(net)); t.SetLocked(True); b.Add(t)
def via(p,net,d=0.6,dr=0.3):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(*p)); v.SetWidth(mm(d)); v.SetDrill(mm(dr)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
# buck-boost loop (TI SLVSEU9D layout guide), as on the transmitter
q=P('U3','10'); tr([q,off(q,.45,0),off(q,.45,-.4)],.25,'/V_SYS'); tr([off(q,.45,-.4),off(q,.8,-.75),P('C4','1')],.4,'/V_SYS')
q=P('U3','9'); tr([q,off(q,.55,0)],.25,'Net-(U3-L1)'); tr([off(q,.55,0),P('L1','1')],.3,'Net-(U3-L1)')
q=P('U3','7'); tr([q,off(q,.55,0)],.25,'Net-(U3-L2)'); tr([off(q,.55,0),P('L1','2')],.3,'Net-(U3-L2)')
q=P('U3','6'); tr([q,off(q,.45,0),off(q,.45,.4)],.25,'+3V3'); tr([off(q,.45,.4),(149.5,125.2)],.4,'+3V3')
tr([P('R3','1'),P('U3','3')],.25,'GND'); tr([P('U3','3'),P('U3','8')],.25,'GND'); via(off(P('U3','3'),.7,.18),'GND',.45,.2)
# MODE link JP1 on the back: via between the pad rows
MD='Net-(JP1-C)'; tr([P('U3','2'),(148.15,122.08)],.2,MD); via((148.15,122.08),MD,.45,.2); tr([(148.15,122.08),(147.65,122.58),(147.65,124.0),P('JP1','2')],.15,MD,B)
tr([P('JP1','3'),(150.4,124.6),(150.95,125.15),(151.25,125.15)],.3,'+3V3',B); tr([P('JP1','1'),(146.9,125.1),(146.9,126.1)],.3,'GND',B); via((146.9,126.1),'GND')
tr([P('U3','4'),off(P('U3','4'),-.7,0),P('R4','1')],.2,'Net-(U3-FB)'); tr([P('R4','1'),P('R3','2')],.2,'Net-(U3-FB)')
for r,d in (('C4',-1.),('C5',1.)): via(off(P(r,'2'),0,d),'GND'); tr([P(r,'2'),off(P(r,'2'),0,d)],.4,'GND')
c=P('C5','1'); vs=[(151.25,125.15),(152.0,125.15),(151.25,125.95),(152.0,125.95)]     # four vias C5 -> 3V3 plane
tr([c,(152.0,125.5)],.8,'+3V3')
for v in vs: via(v,'+3V3'); tr([v,(v[0],125.5)],.4,'+3V3')
# USB pair, side by side on the top layer
p13,p14=P('U1','13'),P('U1','14')
tr([p13,(p13[0],125.35),(122.95,125.7),P('R27','1')],.2,'/USB_D-_U1'); tr([p14,P('R26','1')],.2,'/USB_D+_U1')
tr([P('R26','2'),(124.55,129.4),(126.1,130.95),(154.4,130.95),(155.75,129.6),(155.75,124.7),(156.2,124.25),P('U5','1'),P('U5','6'),(161.3,124.25),(161.5,124.45),P('J2','B6')],.2,'/USB_D+')
tr([P('R27','2'),(122.95,128.436),(125.914,131.4),(154.586,131.4),(156.2,129.786),(156.2,126.6),(156.65,126.15),P('U5','3'),P('U5','4'),(161.3,126.15),(161.5,125.95),P('J2','B7')],.2,'/USB_D-')
tr([P('J2','A7'),(161.8,P('J2','A7')[1]),(161.6,P('J2','A7')[1]+.2),(161.6,125.95)],.2,'/USB_D-')
tr([P('J2','B6'),(163.75,P('J2','B6')[1]),(163.75,P('J2','A6')[1]),P('J2','A6')],.2,'/USB_D+')
# E22 ground pads: a via just inside each pad row
for n in ('1','2','3','4','5','10','11','12','20','22'):
    q=P('U2',n); d=1.45 if q[1]<uyE else -1.45
    tr([q,off(q,0,d)],.3,'GND'); via(off(q,0,d),'GND')
# ESP32 3V3 pin to its caps
tr([P('U1','2'),(109.31,125.5),P('C2','1')],.4,'+3V3'); tr([(109.31,125.5),P('C3','1')],.4,'+3V3')
# E22 supply: R32, C8, then C9 touching pin 9; TXEN-DIO2 joined pad to pad
RF='/3V3_RF'; tr([P('R32','1'),(130.2,105.688),(130.6,105.288),(130.6,102.35),(130.2,101.95),P('C8','1')],.4,RF)
tr([(130.2,101.95),(130.9,101.25),P('C9','1'),P('U2','9')],.4,RF); tr([P('C9','2'),(136.8,101.25)],.4,'GND'); via((136.8,101.25),'GND',.45,.2)
tr([P('U2','8'),P('U2','7')],.3,'Net-(U2-DIO2)')
# VBUS from the connector: three vias and a spine on the back
for q,v in ((P('J2','A9'),(161.25,122.8)),(P('U5','5'),(160.9,125.2)),(P('J2','A4'),(161.1,127.6))): tr([q,v],.5,'/VBUS'); via(v,'/VBUS')
tr([(161.25,122.8),(160.9,125.2),(161.1,127.6),(161.1,130.9)],.8,'/VBUS',B)
for v in ((161.1,130.9),(161.9,130.9)): via(v,'/VBUS')
tr([(161.1,130.9),(161.9,130.9)],.8,'/VBUS',B); tr([(161.1,130.9),(161.9,130.9),(162.7,131.7),P('R6','1')],.4,'/VBUS'); tr([(161.3,131.0),P('D2','2')],.8,'/VBUS')
# battery path: J5 - Q3 - Q1 - charger. C7 and C6 touch U4's VDD and VBAT pins, ground vias under U4
tr([P('J5','1'),off(P('J5','1'),1,1.6),P('Q3','3')],.8,'/BATT_IN')
tr([P('Q1','3'),(154.6,135.3),P('Q3','2')],.6,'/V_BATT'); tr([(154.6,135.1),(161.73,135.1),(162.26,135.63),P('C6','2')],.5,'/V_BATT'); tr([(160.617,135.1),P('U4','3')],.5,'/V_BATT'); tr([P('U4','3'),P('C6','2')],.4,'/V_BATT')
via((155.4,135.1),'/V_BATT'); tr([(155.4,135.1),P('TP6','1')],.4,'/V_BATT',B)
tr([P('Q3','1'),(154.95,138.115),P('R7','2')],.4,'GND'); tr([P('R7','2'),(156.03,138.2),P('C7','2')],.3,'GND'); via((156.03,138.2),'GND',.45,.2)
tr([P('R7','1'),(156.01,137.05),(157.38,137.05),P('U4','5')],.2,'Net-(U4-PROG)')
tr([P('C7','1'),P('U4','4'),(159.13,136.05)],.5,'/VBUS')
for v in ((157.39,136.05),(159.13,136.05)): via(v,'/VBUS',.45,.2)
tr([(161.1,130.9),(161.1,134.6),(159.6,136.1),(157.39,136.1)],.6,'/VBUS',B)
tr([(161.1,130.9),(160.8,131.2),(156.0,131.2),(154.8,132.4),(153.2,132.4),P('Q1','1')],.3,'/VBUS')
tr([P('U4','2'),(158.28,137.0)],.4,'GND')
for x in (158.28,158.88,159.48): via((x,137.0),'GND',.45,.2)
tr([P('U4','2'),(161.48,137.05),P('C6','1')],.3,'GND')
# charge LED, and CC2
tr([P('U4','1'),(159.63,137.95),(159.48,138.1)],.2,'/STAT'); via((159.48,138.1),'/STAT',.45,.2)
tr([(159.48,138.1),(161.15,138.1),(161.95,137.3),(161.95,132.2),(162.4,131.75),(166.0,131.75)],.2,'/STAT',B); via((166.0,131.75),'/STAT',.45,.2); tr([(166.0,131.75),P('D1','1')],.2,'/STAT')
tr([P('R6','2'),(166.27,130.5),(168.1,130.5),(168.44,130.85),P('D1','2')],.2,'Net-(D1-A)')
tr([P('J2','B5'),(160.55,123.45),(160.25,123.15),P('R5','2')],.2,'Net-(J2-CC2)')
tr([P('R30','1'),P('R8','1'),(149.9,133.4),(152.16,133.4),P('Q1','1')],.25,'/VBUS')
# V_SYS trunk on the back: D2 and Q1 up to the regulator and the boost switch
for v in ((159.05,132.6),(159.05,133.8)): via(v,'/V_SYS'); tr([P('D2','1'),(159.05,133.2),v],.6,'/V_SYS')
S='/V_SYS'; tr([(159.05,132.6),(159.05,133.8)],.6,S,B); tr([(159.05,133.2),(153.6,133.2),(153.3,132.9),(153.3,123.6),(150.8,121.1),(150.8,119.75)],.8,S,B)
via((151.9,134.4),S); via((151.9,135.2),S); tr([P('Q1','2'),(151.9,134.8)],.5,S); tr([(151.9,134.4),(151.9,135.2)],.5,S); tr([(151.9,135.2),(151.9,134.2),(152.9,133.2),(153.6,133.2)],.8,S,B)
for v in ((150.8,119.75),(150.8,120.6),(153.3,128.2),(157.1,116.8)): via(v,S)
via((153.2,116.4),S,.45,.2)                                   # between U6's pin rows; H2's screw head is just below
tr([P('C4','1'),(150.8,119.75),(150.8,120.6)],.6,S); tr([(153.3,128.2),(152.975,128.6),P('R24','1')],.4,S); tr([(153.3,128.2),(153.3,129.6)],.4,S,B)
tr([(153.3,124.0),(156.8,120.5),(156.8,117.1),(157.1,116.8),(153.6,116.8),(153.2,116.4)],.4,S,B)
tr([(153.2,116.4),(153.2,115.85),(152.6,115.25),P('U6','1'),P('C15','1')],.4,S); tr([P('C14','2'),(157.1,116.8)],.4,S)
via((150.6,115.9),'GND'); tr([P('U6','2'),(150.9,116.2),(150.6,115.9)],.3,'GND')
# 20 V boost, all on the top layer. Small loops: U7 pin 1 - D7 - C18 - U7 ground; C16 - L2 - U7
BI,SW,VC,FB='/BOOST_IN','/BOOST_SW','/V_CAP','/BOOST_FB'
tr([P('U6','6'),(154.65,114.9),(154.65,111.6),(153.5,110.45),P('L2','1')],.6,BI); tr([(154.65,113.6),P('R35','1')],.4,BI)
tr([P('U6','5'),(155.35,116.2),(155.35,114.9),(155.53,114.72),(157.2,114.72),(157.375,114.545),P('R35','2')],.2,'/BOOST_QOD')
tr([P('L2','1'),(153.5,106.5),(153.262,106.2),P('U7','5')],.6,BI); tr([(153.5,106.625),P('C16','1')],.6,BI); tr([P('U7','5'),P('U7','4')],.3,BI)
tr([P('U7','1'),(155.7,106.0),P('L2','2')],.6,SW); tr([P('U7','1'),(156.7,105.15),P('D7','2')],.6,SW)
tr([P('D7','1'),(161.3,105.6),(162.9,107.2),P('C19','1')],1.0,VC); tr([P('D7','1'),(161.3,103.9),(162.125,103.0),P('C18','1')],.8,VC)
tr([P('U7','2'),(154.3,104.2)],.4,'GND'); [via(v,'GND',.45,.2) for v in ((154.9,104.2),(154.3,104.2))]
tr([P('U7','2'),(156.05,104.25),(156.85,103.45),(158.6,103.45),P('C18','2')],.35,'GND'); via((159.0,103.55),'GND'); via((158.25,103.2),'GND',.45,.2)
tr([P('U7','3'),(155.537,102.3),P('C17','2')],.2,FB); tr([P('C17','2'),P('R20','1')],.2,FB); tr([(155.537,102.57),(152.1,102.57),P('R19','2')],.2,FB)
via((160.45,103.0),VC,.45,.2); tr([P('D7','1'),(160.45,103.0)],.4,VC); via((157.55,102.6),VC,.45,.2); tr([P('C17','1'),(157.55,102.6)],.3,VC); via((151.6,105.6),VC,.45,.2); tr([P('R19','1'),(151.6,105.6)],.3,VC)
tr([(160.45,103.0),(159.65,102.2),(157.95,102.2),(157.55,102.6)],.25,VC,B); tr([(151.6,105.6),(155.2,109.2),(157.1,109.2)],.25,VC,B)
# LoRa bus: everything enters from the south, outside the module; four lanes on top, three on the back
def lane(u,x,y,e,net): q=P('U1',u); d=y-q[1]; f=P('U2',e); tr([q,(x,q[1]),(x+d,y),(f[0]-.35,y),(f[0],y-.35),f],.15,net)
lane('22',127.0,118.03,'13','/LoRa_DIO1'); lane('21',126.97,118.35,'14','/LoRa_BUSY'); lane('20',126.84,118.67,'15','/LoRa_RST'); lane('19',127.4,118.99,'16','/SPI_MISO')
tr([P('R29','2'),(130.8,119.6)],.2,'/SPI_MOSI'); via((130.8,119.6),'/SPI_MOSI'); tr([(130.8,119.6),(132.1,118.3),(138.65,118.3),(138.85,118.5)],.15,'/SPI_MOSI',B)
tr([P('R28','2'),(130.5,120.9)],.2,'/SPI_SCK'); via((130.5,120.9),'/SPI_SCK'); tr([(130.5,120.9),(132.75,118.65),(137.75,118.65),(138.25,119.15),(139.5,119.15),(140.12,118.53)],.15,'/SPI_SCK',B)
tr([P('U1','12'),(122.0,122.8)],.2,'/LoRa_NSS'); via((122.0,122.8),'/LoRa_NSS'); tr([(122.0,122.8),(129.7,122.8),(133.5,119.0),(137.6,119.0),(138.1,119.5),(140.4,119.5),(141.39,118.51)],.15,'/LoRa_NSS',B)
for x,n,e in ((138.85,'/SPI_MOSI','17'),(140.12,'/SPI_SCK','18'),(141.39,'/LoRa_NSS','19')): via((x,118.5),n,.45,.2); tr([(x,118.5),P('U2',e)],.2,n)
# LED feeds round the radio: past its pad row on the back, not behind the module body
A,D='Net-(D3-A)','Net-(D4-A)'
tr([P('R14','2'),(120.35,103.92),(121.87,103.92)],.2,A); via((121.87,103.92),A); tr([(121.87,103.92),(122.7,104.75),(127.97,104.75),(130.57,102.15),(151.6,102.15),(151.85,102.4),(154.6,102.4),(165.95,113.75),(165.95,118.05),(165.75,118.25)],.2,A,B)
via((165.75,118.25),A); tr([(165.75,118.25),(165.75,118.8),P('D3','2')],.2,A)
tr([P('R15','2'),(129.425,111.2),(130.5,110.1)],.2,D); via((130.5,110.1),D); tr([(130.5,110.1),(130.5,103.4),(131.4,102.5),(150.85,102.5),(151.9,103.55),(155.25,103.55),(165.35,113.65),(165.35,114.6)],.2,D,B)
via((165.35,114.6),D); tr([(165.35,114.6),(168.438,117.688),P('D4','2')],.2,D)
X='/LoRa_RXEN'; tr([P('U1','7'),(115.66,123.34),(118.1,120.9),(118.1,114.55)],.2,X); via((118.1,114.55),X); via((138.85,101.5),X); tr([(138.85,101.5),P('U2','6')],.2,X)
tr([(118.1,114.55),(120.8,111.85),(120.8,104.15),(121.75,103.2),(122.75,103.2),(123.9,104.35),(126.2,104.35),(128.75,101.8),(138.55,101.8),(138.85,101.5)],.2,X,B)
via((113.2,123.1),'/LATCH_SW'); tr([P('U1','5'),(113.2,123.1)],.2,'/LATCH_SW'); tr([(113.2,123.1),(118.85,128.75)],.2,'/LATCH_SW',B); via((118.85,128.75),'/LATCH_SW'); tr([(118.85,128.75),P('R17','2')],.2,'/LATCH_SW')
via((114.45,123.1),'/SOL_FIRE'); tr([P('U1','6'),(114.45,123.1)],.2,'/SOL_FIRE'); tr([(114.45,123.1),(120.0,128.65),(120.0,128.85)],.2,'/SOL_FIRE',B); via((120.0,128.85),'/SOL_FIRE',.45,.2)
tr([(120.0,128.85),(120.05,129.0),(120.05,130.4),(120.15,130.5),(121.6,130.5),(125.0,133.9),P('R33','1')],.2,'/SOL_FIRE')
tr([P('R22','1'),(120.5,126.375),(120.5,128.6),(120.9,129.0),P('R21','2')],.2,'/CAP_ADC'); tr([P('R1','2'),(116.75,126.05),(117.3,125.5),(117.6,125.5)],.25,'+3V3'); via((117.6,125.5),'+3V3',.45,.2)
# slow signals that cross the USB pair and V_CAP: fixed hops on the top layer
tr([P('U1','4'),(111.85,122.9)],.2,'/SOL_ARM'); via((111.85,122.9),'/SOL_ARM'); via((126.3,129.5),'/SOL_ARM')
tr([(111.85,122.9),(112.9,121.85),(114.75,121.85),(117.4,124.5),(119.4,124.5),(124.4,129.5),(126.3,129.5)],.2,'/SOL_ARM',B)
tr([(121.5,124.3),(126.0,124.3),(127.4,125.7),(127.4,130.0),(129.85,132.45),(132.3,132.45)],.2,'/USB_DET',B)
tr([(121.5,123.7),(126.4,123.7),(128.0,125.3),(128.0,129.6),(129.1,130.7),(132.3,130.7),(133.6,131.98)],.2,'/BATT_ADC',B)
tr([(126.3,129.5),(127.1,130.3),(140.2,130.3),(140.75,129.75),(140.75,128.2),(142.1,126.85),(142.1,121.2),(143.4,119.9),(144.65,119.9),(145.05,119.5),(145.05,118.8),(145.8,118.05),(151.1,118.05),P('U6','3')],.2,'/SOL_ARM')
via((133.6,131.98),'/BATT_ADC'); via((144.9,131.98),'/BATT_ADC'); tr([(133.6,131.98),(144.9,131.98)],.2,'/BATT_ADC')
tr([(144.9,131.98),(146.7,130.1)],.2,'/BATT_ADC',B); via((146.7,130.1),'/BATT_ADC'); tr([(146.7,130.1),P('R12','2')],.2,'/BATT_ADC')
via((132.3,132.45),'/USB_DET'); tr([(132.3,132.45),(132.45,132.6),(145.7,132.6),P('R30','2')],.2,'/USB_DET')
tr([P('J6','1'),(137.55,137.2),(138.1,137.2),(146.0,129.3),(149.0,129.3),(149.8,130.1)],.2,'Net-(J6-Pin_1)',B); via((149.8,130.1),'Net-(J6-Pin_1)'); tr([(149.8,130.1),(153.8,130.1),P('R24','2')],.2,'Net-(J6-Pin_1)')
# V_CAP feed on the back, C19 to D6 and J3 pin 2. SOL- is pin 1, at the end
tr([P('J3','2'),(113.2,133.8),(113.6,133.4),(135.7,133.4),(147.42,121.68),(147.42,120.78),(152.9,115.3),(153.8,115.3),(157.1,112.0),(157.1,109.0),(157.9,108.2),(158.9,108.2)],.8,VC,B)
for v in ((157.9,108.2),(158.9,108.2)): via(v,VC)
tr([P('C19','1'),(157.9,108.2)],.8,VC); via((157.1,111.6),VC); tr([P('R36','1'),(157.1,111.6)],.4,VC)
for v in ((121.3,133.4),(122.1,133.4)): via(v,VC)
tr([(121.3,133.4),(122.1,133.4)],.8,VC); tr([(121.7,133.4),P('D6','1')],.8,VC); tr([(121.3,133.4),(120.9,133.0),P('R21','1')],.3,VC)
# coil current: J3 - D6 - Q2, three ground vias at Q2's source
tr([P('D6','2'),P('Q2','3')],1.0,'/SOL_N')
for v in ((127.45,135.7),(127.45,137.4)): via(v,'/SOL_N'); tr([(127.45,136.4),v],.6,'/SOL_N')
tr([P('J3','1'),(111.2,137.2),(111.6,137.6),(127.45,137.6),(127.45,135.7)],1.0,'/SOL_N',B)
for v in ((130.55,134.95),(131.25,134.95),(131.75,135.65)): via(v,'GND'); tr([P('Q2','2'),v],.5,'GND')
# latch switch, clear of the solenoid pins
tr([P('J3','4'),(117.2,134.4),(118.2,133.4),(118.2,130.9),(117.36,130.06),P('D5','3'),(113.585,130.06),P('R16','2')],.2,'/LATCH_IN'); tr([(118.2,131.325),P('R17','1')],.2,'/LATCH_IN')
for v in ((161.85,115.4),(161.85,116.6),(165.25,115.4),(165.25,116.6)): via(v,'GND'); tr([(163.55,v[1]),v],.6,'GND')     # C19 return
# ESP32 exposed pad
cx,cy=pos.P['U1'][:2]
for dx,dy in ((-2.2,1.76),(-.8,1.76),(-2.2,3.16),(-.8,3.16)): via((cx+dy,cy-dx),'GND',.45,.2)
for v in ((150.72,103.9),(150.72,106.9),(150.72,110.4)): via(v,'GND',.45,.2)      # ground fence between the boost and the radio
keep=pos.keep()
if __name__=='__main__':
    print('fanout',fanout.run(b,skip={'U2','JP1',('R7','2'),('C7','2'),('U4','2'),('C2','1'),('C9','2'),('U7','2'),('U6','2'),('Q2','2'),('R3','1'),('U3','3'),('U3','8'),('U1','41'),('C4','2'),('C5','1'),('C5','2')},keep=keep))
    b.Save(sys.argv[1])
    zone(None,allcu,rect(*E22),'tv','E22_full')   # router only: nothing under the module
    for z in list(b.Zones()):
        if z.GetZoneName() in ('GND_top','GND_bot'): b.Remove(z)
    print('dsn',pcbnew.ExportSpecctraDSN(b,sys.argv[1].replace('.kicad_pcb','.dsn')))
