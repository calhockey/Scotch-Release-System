import pcbnew,math,collections
M=pcbnew.ToMM
b=pcbnew.LoadBoard('/s/work/routed/Scotch.kicad_pcb')
zones={z.GetZoneName():z for z in b.Zones() if not z.GetIsRuleArea()}
gnd=zones['GND_plane']; p3=zones['3V3_plane']
fast=['/SPI_SCK','/SPI_MOSI','/SPI_MISO','/SPI_SCK_U1','/SPI_MOSI_U1','/USB_D+','/USB_D-','/USB_D+_U1','/USB_D-_U1','/LoRa_NSS','/EPD_CS','/LoRa_DIO1','/EN','/LoRa_BUSY','/EPD_GDR']
gaps=collections.Counter(); vias=collections.Counter(); length=collections.Counter()
for t in b.GetTracks():
    n=t.GetNetname()
    if t.GetClass()=='PCB_VIA':
        vias[n]+=1; continue
    L=t.GetLayer(); ref=gnd if L==pcbnew.F_Cu else p3; rl=pcbnew.In1_Cu if L==pcbnew.F_Cu else pcbnew.In2_Cu
    s,e=t.GetStart(),t.GetEnd(); ln=M((e-s).EuclideanNorm()); length[(n,b.GetLayerName(L))]+=ln
    k=max(1,int(ln/0.25))
    for i in range(k+1):
        p=pcbnew.VECTOR2I(int(s.x+(e.x-s.x)*i/k),int(s.y+(e.y-s.y)*i/k))
        if not ref.HitTestFilledArea(rl,p): gaps[(n,b.GetLayerName(L))]+=ln/(k+1)
print('== length of signal track NOT over its reference plane (mm), top 25')
for (n,l),v in sorted(gaps.items(),key=lambda x:-x[1])[:25]:
    if v>0.3: print(f'{n:22s} {l} {v:5.1f} of {length[(n,l)]:.1f}')
print('== vias (layer changes) on fast nets')
for n in fast: print(n, vias[n], 'B.Cu mm', round(length[(n,'B.Cu')],1),'F.Cu mm',round(length[(n,'F.Cu')],1))
# parallel coupling: segments on same layer, different nets, centre distance <3W, both mostly parallel
segs=[(t.GetNetname(),t.GetLayer(),M(t.GetStart().x),M(t.GetStart().y),M(t.GetEnd().x),M(t.GetEnd().y),M(t.GetWidth())) for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
def coupled(a,c):
    ax,ay=a[4]-a[2],a[5]-a[3]; cx,cy=c[4]-c[2],c[5]-c[3]
    la=math.hypot(ax,ay); lc=math.hypot(cx,cy)
    if la<0.5 or lc<0.5: return 0
    if abs(ax*cy-ay*cx)/(la*lc)>0.1: return 0
    ux,uy=ax/la,ay/la
    d=abs((c[2]-a[2])*uy-(c[3]-a[3])*ux)
    if d>3*max(a[6],c[6]): return 0
    t1=(c[2]-a[2])*ux+(c[3]-a[3])*uy; t2=(c[4]-a[2])*ux+(c[5]-a[3])*uy
    lo,hi=max(0,min(t1,t2)),min(la,max(t1,t2))
    return max(0,hi-lo)
cp=collections.Counter()
for i,a in enumerate(segs):
    for c in segs[i+1:]:
        if a[0]!=c[0] and a[1]==c[1] and (a[0] in fast or c[0] in fast):
            v=coupled(a,c)
            if v: cp[tuple(sorted((a[0],c[0])))]+=v
print('== fast-net parallel runs closer than 3W (mm)')
for k,v in sorted(cp.items(),key=lambda x:-x[1])[:15]: print(k,round(v,1))
