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
zone(None,allcu,circ(*pos.BOSS[:2],pos.BOSS[2]+e),'tv','catch_boss')
for i,(x,y) in enumerate(pos.HOLES,1): zone(None,[F,B],circ(x,y,2.3),'tvz','screw_H%d'%i)
bd=rect(x0,y0,x1,y1)
zone('GND',[I1],bd,name='GND_plane'); zone('+3V3',[I2],bd,name='3V3_plane'); zone('GND',[F],bd,name='GND_top'); zone('GND',[B],bd,name='GND_bot')
ux,uy=pos.P['U2'][:2]; uyE=uy; E22=(ux-9.4,uy-5.9,ux+9.4,uy+5.9)
zone(None,allcu,rect(E22[0],uy-4.95,E22[2],uy+4.95),'tv','E22_keepout')
zone(None,allcu,circ(*pos.PEG[:2],pos.PEG[2]+e),'tv','peg')
ux,uy=pos.P['U3'][:2]
zone(None,[F],rect(ux-5.0,uy-1.3,ux-0.55,uy+2.6),'z','TPS63802_AGND')
def pad(r,n): return next(p for p in fp[r].Pads() if p.GetNumber()==n)
P=lambda r,n:(M(pad(r,n).GetPosition().x),M(pad(r,n).GetPosition().y))
off=lambda p,dx,dy:(p[0]+dx,p[1]+dy)
for r,n in (('R3','1'),('U3','3'),('U3','2'),('U3','8')): pad(r,n).SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)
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
q=P('U3','6'); tr([q,off(q,.45,0),off(q,.45,.4)],.25,'+3V3'); tr([off(q,.45,.4),off(q,.8,.75),P('C5','1')],.4,'+3V3')
tr([P('R3','1'),P('U3','3')],.25,'GND'); tr([P('U3','3'),P('U3','2')],.25,'GND'); tr([P('U3','3'),P('U3','8')],.25,'GND'); via(off(P('U3','3'),.95,0),'GND',.45,.2)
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
# E22 supply along the top edge
q=P('U2','9'); tr([P('C9','1'),(129.9,101.4),(134.45,101.4),off(q,0,-.9),q],.4,'/3V3_RF'); tr([P('C9','1'),(128.3,102.9),(128.3,104.6),P('C8','1')],.4,'/3V3_RF')
tr([P('C8','1'),(130.1,106.4),(130.1,108.2),P('R32','1')],.4,'/3V3_RF')
# VBUS from the connector: three vias and a spine on the back
for q,v in ((P('J2','A9'),(161.25,122.8)),(P('U5','5'),(160.9,125.2)),(P('J2','A4'),(161.1,127.6))): tr([q,v],.5,'/VBUS'); via(v,'/VBUS')
tr([(161.25,122.8),(160.9,125.2),(161.1,127.6),(161.1,130.9)],.8,'/VBUS',B)
for v in ((161.1,130.9),(161.9,130.9)): via(v,'/VBUS')
tr([(161.1,130.9),(161.9,130.9)],.8,'/VBUS',B); tr([(161.1,130.9),(161.9,130.9),(162.7,131.7),P('R6','1')],.4,'/VBUS'); tr([(161.1,127.6),(161.1,129.0),P('C7','1')],.6,'/VBUS'); tr([(161.3,131.0),P('D2','2')],.8,'/VBUS')
# battery path: J5 - Q3 - Q1 - charger
tr([P('J5','1'),off(P('J5','1'),1,1.6),off(P('Q3','3'),0,0)],.8,'/BATT_IN')
tr([P('Q1','3'),(155.1,135.3),(154.42,135.7),P('Q3','2')],.6,'/V_BATT'); tr([(155.1,135.1),(161.5,135.1),P('U4','3')],.5,'/V_BATT'); tr([(156.42,135.1),P('C6','2')],.6,'/V_BATT')
tr([P('Q3','1'),(155.4,138.0),P('C6','1')],.4,'GND')
tr([P('R7','1'),P('U4','5')],.25,'Net-(U4-PROG)'); tr([P('R7','2'),(158.6,136.8),(159.2,137.0)],.25,'GND'); via((159.2,137.0),'GND')
tr([P('U4','4'),(160.8,136.05)],.4,'/VBUS'); via((160.8,136.05),'/VBUS'); tr([(161.1,130.9),(161.1,135.85),(160.8,136.05)],.8,'/VBUS',B)
tr([(161.1,130.9),(160.8,131.2),(156.0,131.2),(154.8,132.4),(153.7,132.4),P('Q1','1')],.3,'/VBUS')
tr([P('U4','2'),(160.9,137.2)],.3,'GND'); via((160.9,137.2),'GND')
# charge LED, and CC2
tr([P('U4','1'),(160.95,138.05)],.2,'/STAT'); via((160.95,138.05),'/STAT',.45,.2)
tr([(160.95,138.05),(161.95,137.05),(161.95,132.2),(162.4,131.75),(166.0,131.75)],.2,'/STAT',B); via((166.0,131.75),'/STAT',.45,.2); tr([(166.0,131.75),P('D1','1')],.2,'/STAT')
tr([P('R6','2'),(166.27,130.5),(168.1,130.5),(168.44,130.85),P('D1','2')],.2,'Net-(D1-A)')
tr([P('J2','B5'),(160.55,123.45),(160.25,123.15),P('R5','2')],.2,'Net-(J2-CC2)')
tr([P('R30','1'),P('R8','1'),(150.05,133.4),(152.6,133.4),P('Q1','1')],.25,'/VBUS')
# V_SYS trunk on the back: D2 and Q1 up to the regulator and the boost switch
for v in ((159.05,132.6),(159.05,133.8)): via(v,'/V_SYS'); tr([P('D2','1'),(159.05,133.2),v],.6,'/V_SYS')
tr([(159.05,132.6),(159.05,133.8)],.6,'/V_SYS',B); tr([(159.05,133.2),(153.6,133.2),(153.3,132.9),(153.3,119.6)],.8,'/V_SYS',B)
via((151.9,134.4),'/V_SYS'); via((151.9,135.2),'/V_SYS'); tr([P('Q1','2'),(151.9,134.8)],.5,'/V_SYS'); tr([(151.9,134.4),(151.9,135.2)],.5,'/V_SYS'); tr([(151.9,135.2),(151.9,134.2),(152.9,133.2),(153.6,133.2)],.8,'/V_SYS',B)
for v in ((151.2,119.6),(152.0,119.6)): via(v,'/V_SYS')
tr([P('C4','1'),(152.0,119.6)],.6,'/V_SYS'); tr([(153.3,119.6),(151.2,119.6)],.8,'/V_SYS',B)
# LoRa bus
tr([P('U1','22'),(126.9,P('U1','22')[1]),(130.2,117.0)],.2,'/LoRa_DIO1'); via((130.2,117.0),'/LoRa_DIO1')
q=P('U2','13'); tr([(130.2,117.0),(130.4,117.2),(q[0]-1.7,117.2),(q[0],115.5)],.2,'/LoRa_DIO1',B); via((q[0],115.5),'/LoRa_DIO1'); tr([(q[0],115.5),q],.2,'/LoRa_DIO1')
tr([P('U1','21'),(127.0,P('U1','21')[1]),(130.14,118.1),(134.6,118.1),P('U2','14')],.2,'/LoRa_BUSY')
tr([P('U1','20'),(127.6,P('U1','20')[1]),(129.83,118.47),(135.8,118.47),P('U2','15')],.2,'/LoRa_RST')
tr([P('U1','19'),(128.11,P('U1','19')[1]),(129.44,118.84),(136.8,118.84),P('U2','16')],.2,'/SPI_MISO')
tr([P('R29','2'),(130.8,119.6)],.2,'/SPI_MOSI'); via((130.8,119.6),'/SPI_MOSI'); tr([(130.8,119.6),(132.55,117.85),(138.4,117.85),(138.84,117.4),(138.84,115.5)],.2,'/SPI_MOSI',B); via((138.84,115.5),'/SPI_MOSI'); tr([(138.84,115.5),P('U2','17')],.2,'/SPI_MOSI')
tr([P('U1','12'),(122.0,122.8)],.2,'/LoRa_NSS'); via((122.0,122.8),'/LoRa_NSS'); tr([(122.0,122.8),(129.7,122.8),(133.85,118.65),(140.9,118.65),(141.39,118.15),(141.39,115.5)],.2,'/LoRa_NSS',B); via((141.39,115.5),'/LoRa_NSS'); tr([(141.39,115.5),P('U2','19')],.2,'/LoRa_NSS')
tr([P('R28','2'),(130.5,120.9)],.2,'/SPI_SCK'); via((130.5,120.9),'/SPI_SCK'); tr([(130.5,120.9),(130.6,120.9),(133.25,118.25),(139.7,118.25),(140.12,117.8),(140.12,115.5)],.2,'/SPI_SCK',B); via((140.12,115.5),'/SPI_SCK'); tr([(140.12,115.5),P('U2','18')],.2,'/SPI_SCK')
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
# V_CAP feed on the back, C19 to J3
tr([P('J3','1'),(112.9,133.4),(135.7,133.4),(157.1,112.0),(157.1,108.6)],.8,'/V_CAP',B); via((157.1,108.6),'/V_CAP'); via((158.1,108.6),'/V_CAP')
tr([(157.1,108.6),(158.1,108.6)],.8,'/V_CAP',B); tr([(157.1,108.6),P('C19','1')],.8,'/V_CAP'); tr([P('D7','1'),(157.1,108.6)],.6,'/V_CAP')
# coil current: J3 - D6 - Q2
tr([P('J3','1'),(112.9,133.45),(120.3,133.45),P('D6','1')],.8,'/V_CAP')
tr([P('D6','2'),P('Q2','3')],1.0,'/SOL_N')
for v in ((127.45,135.7),(127.45,137.4)): via(v,'/SOL_N'); tr([(127.45,136.4),v],.6,'/SOL_N')
tr([P('J3','2'),(113.2,137.6),(127.45,137.6),(127.45,135.7)],1.0,'/SOL_N',B)
for v in ((161.85,115.4),(161.85,116.6),(165.25,115.4),(165.25,116.6)): via(v,'GND'); tr([(163.55,v[1]),v],.6,'GND')     # C19 return
# ESP32 exposed pad
cx,cy=pos.P['U1'][:2]
for dx,dy in ((-2.2,1.76),(-.8,1.76),(-2.2,3.16),(-.8,3.16)): via((cx+dy,cy-dx),'GND',.45,.2)
keep=pos.keep()
if __name__=='__main__':
    print('fanout',fanout.run(b,skip={'U2',('R7','2'),('U4','2'),('C2','1'),('R3','1'),('U3','2'),('U3','3'),('U3','8'),('U1','41'),('C4','2'),('C5','1'),('C5','2')},keep=keep))
    b.Save(sys.argv[1])
    zone(None,allcu,rect(*E22),'tv','E22_full')   # router only: nothing under the module
    for z in list(b.Zones()):
        if z.GetZoneName() in ('GND_top','GND_bot'): b.Remove(z)
    print('dsn',pcbnew.ExportSpecctraDSN(b,sys.argv[1].replace('.kicad_pcb','.dsn')))
