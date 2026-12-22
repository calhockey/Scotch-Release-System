import pcbnew,math,collections,sys
M=pcbnew.ToMM; b=pcbnew.LoadBoard(sys.argv[1])
Z={z.GetZoneName():z for z in b.Zones() if not z.GetIsRuleArea()}
L=collections.Counter();G=collections.Counter();Vn=collections.Counter();W=collections.defaultdict(collections.Counter)
for t in b.GetTracks():
    n=t.GetNetname()
    if t.GetClass()=='PCB_VIA': Vn[n]+=1; continue
    s,e=t.GetStart(),t.GetEnd(); l=M((e-s).EuclideanNorm()); la=t.GetLayer(); nm=b.GetLayerName(la)
    L[n,nm]+=l; W[n][round(M(t.GetWidth()),2)]+=round(l,1)
    ref,rl=(Z['GND_plane'],pcbnew.In1_Cu) if la==pcbnew.F_Cu else (Z['3V3_plane'],pcbnew.In2_Cu)
    k=max(1,int(l/.25))
    for i in range(k+1):
        p=pcbnew.VECTOR2I(int(s.x+(e.x-s.x)*i/k),int(s.y+(e.y-s.y)*i/k))
        if not ref.HitTestFilledArea(rl,p): G[n,nm]+=l/(k+1)
print('inner tracks',[k for k in L if k[1].startswith('In')])
print('not over plane >0.8mm',{k:round(v,1) for k,v in G.items() if v>.8})
for n in ['/V_SYS','/VBUS','/V_BATT','/BATT_IN','+3V3','/3V3_RF','/V_CAP','/SOL_N','/BOOST_IN','/BOOST_SW']: print(n,dict(W[n]),'vias',Vn[n])
for n in ['/USB_D+','/USB_D-','/USB_D+_U1','/USB_D-_U1','/SPI_SCK','/SPI_MOSI','/SPI_MISO','/LoRa_NSS','/BATT_ADC','/CAP_ADC','/BOOST_FB']: print(n,round(L[n,'F.Cu'],1),round(L[n,'B.Cu'],1),'vias',Vn[n])
F={f.GetReference():f for f in b.GetFootprints()}
def P(r,n): return [p for p in F[r].Pads() if p.GetNumber()==n][0].GetPosition()
for c,n,u,m in [('C2','1','U1','2'),('C3','1','U1','2'),('C9','1','U2','9'),('C8','1','U2','9'),('C4','1','U3','10'),('C5','1','U3','6'),('C6','2','U4','3'),('C7','1','U4','4'),('C12','1','U1','39'),('C20','1','U1','9'),('C13','1','U1','5'),('C15','1','U6','1'),('C16','1','U7','5'),('D7','2','U7','1'),('C18','1','D7','1'),('C25','1','U3','1'),('R36','1','C19','1'),('U5','6','J2','B6'),('D5','3','J3','4'),('R28','1','U1','17')]: print(f'{c}-{u}.{m} {M((P(c,n)-P(u,m)).EuclideanNorm()):.1f}',end='; ')
