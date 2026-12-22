import pcbnew,math
M=pcbnew.ToMM
b=pcbnew.LoadBoard('/s/work/routed/Scotch.kicad_pcb')
fp={f.GetReference():f for f in b.GetFootprints()}
def P(r,n):
    for p in fp[r].Pads():
        if p.GetNumber()==n: return p.GetPosition()
def d(a,c): return round(M((a-c).EuclideanNorm()),1)
for cap,cp,ic,pin,what in [('C2','1','U1','2','ESP32 3V3 100nF'),('C3','1','U1','2','ESP32 3V3 22uF'),('C9','1','U2','9','E22 3V3_RF 100nF'),('C8','1','U2','9','E22 22uF'),('C6','2','U4','3','charger VBAT out'),('C7','1','U4','4','charger VIN'),('C4','1','U3','10','buck-boost VIN'),('C5','1','U3','6','buck-boost VOUT'),('C16','1','J1','15','EPD VCI'),('C17','1','J1','18','EPD VDD'),('U5','2','J2','A1','USB TVS GND to conn GND'),('U5','1','J2','A6','TVS to D+ pin'),('D5','3','J3','1','ARM clamp'),('D6','3','J3','2','FIRE clamp'),('C13','1','U1','4','ARM filter cap'),('C14','1','U1','6','FIRE filter cap'),('R28','1','U1','17','SCK series R'),('R29','1','U1','18','MOSI series R'),('C12','1','U1','39','ADC cap')]:
    print(f'{what:28s} {cap}.{cp} -> {ic}.{pin}: {d(P(cap,cp),P(ic,pin))} mm')
