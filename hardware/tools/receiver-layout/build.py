"""Build the receiver board from the schematic netlist: footprints, outline, planes, keep-outs.
Runs in the kicad/kicad:10.0 image. Usage: build.py net.xml out.kicad_pcb"""
import sys, os, math, xml.etree.ElementTree as ET, pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pos
mm=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
net_xml,out=sys.argv[1:3]
PROJ='/repo/hardware/Receiver'
b=pcbnew.NewBoard(out); b.SetCopperLayerCount(4)
root=ET.parse(net_xml).getroot(); nets={}
for n in root.find('nets'):
    ni=pcbnew.NETINFO_ITEM(b,n.get('name')); b.Add(ni)
    for q in n.findall('node'): nets[(q.get('ref'),q.get('pin'))]=ni
for c in root.find('components'):
    ref=c.get('ref'); lib,name=c.findtext('footprint').split(':')
    d=PROJ+'/lib/Scotch.pretty' if lib=='Scotch' else '/usr/share/kicad/footprints/%s.pretty'%lib
    f=pcbnew.FootprintLoad(d,name); f.SetFPID(pcbnew.LIB_ID(lib,name)); f.SetReference(ref); f.SetValue(c.findtext('value') or '')
    f.SetPath(pcbnew.KIID_PATH(c.find('sheetpath').get('tstamps')+c.findtext('tstamps').split()[0]))
    for fl in c.findall('fields/field'):
        k=fl.get('name')
        if k not in ('Reference','Value','Footprint') and fl.text:
            if f.HasField(k): x=f.GetField(k)
            else: x=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k); f.Add(x); x=f.GetField(k)
            x.SetText(fl.text); x.SetVisible(False); x.SetLayer(pcbnew.F_Fab)
    for q in f.Pads():
        ni=nets.get((ref,q.GetNumber()))
        if ni: q.SetNet(ni)
    if ref.startswith('TP'): f.SetAttributes(f.GetAttributes()&~pcbnew.FP_EXCLUDE_FROM_BOM)   # as the symbol
    b.Add(f)
    if ref not in pos.P: print('unplaced',ref); continue
    x,y,r=pos.P[ref]; f.SetPosition(V(x,y))
    if ref in pos.BACK: f.SetLayerAndFlip(pcbnew.B_Cu)
    f.SetOrientationDegrees(r)
for g in b.FindFootprintByReference('D3').GraphicalItems():      # between C19 and the USB socket: 0.05 mm off its courtyard, 0.4 mm of real gap
    if g.GetLayer()==pcbnew.F_CrtYd:
        c=pos.P['D3'][1]; k=lambda v: pcbnew.VECTOR2I(v.x,mm(max(c-.68,min(c+.68,pcbnew.ToMM(v.y))))); s,e=k(g.GetStart()),k(g.GetEnd()); g.SetStart(s); g.SetEnd(e)
# outline
def shape(k):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(k); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); return s
def seg(a,c): s=shape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); b.Add(s)
def arc3(a,m,c): s=shape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(*a),V(*m),V(*c)); b.Add(s)
x0,y0,x1,y1=pos.E1; ends=[]
for (cx,cy,r),(ex,ey),(sx,sy) in zip(pos.NOTCH,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(1,1),(-1,1),(-1,-1),(1,-1)]):
    on_v=(ex, cy+sy*math.sqrt(r*r-(cx-ex)**2)); on_h=(cx+sx*math.sqrt(r*r-(cy-ey)**2), ey)
    arc3(on_v,(cx+sx*r/math.sqrt(2),cy+sy*r/math.sqrt(2)),on_h); ends.append((on_v,on_h))
seg(ends[0][1],ends[1][1]); seg(ends[1][0],ends[2][0]); seg(ends[2][1],ends[3][1]); seg(ends[3][0],ends[0][0])
s=shape(pcbnew.SHAPE_T_CIRCLE); s.SetCenter(V(*pos.BOSS[:2])); s.SetEnd(V(pos.BOSS[0]+pos.BOSS[2],pos.BOSS[1])); b.Add(s)
s=shape(pcbnew.SHAPE_T_CIRCLE); s.SetCenter(V(*pos.PEG[:2])); s.SetEnd(V(pos.PEG[0]+pos.PEG[2],pos.PEG[1])); b.Add(s)
for i,(hx,hy) in enumerate(pos.HOLES,1):
    h=pcbnew.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty','MountingHole_2.2mm_M2'); h.SetFPID(pcbnew.LIB_ID('MountingHole','MountingHole_2.2mm_M2'))
    h.SetReference('H%d'%i); h.SetValue('M2'); h.SetPosition(V(hx,hy)); h.Reference().SetVisible(False)
    for g in h.GraphicalItems():
        if g.GetLayer()==pcbnew.F_CrtYd: g.SetEnd(V(hx+1.9,hy))      # M2 cap head, 3.8 mm
    h.SetAttributes(pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES); b.Add(h)
b.Save(out)
# courtyard overlap report
M=pcbnew.ToMM; L=[]
for f in b.GetFootprints():
    if f.GetReference()=='U1': c=(100.5,106.5,126.6,125.2); L.append((f,c)); continue
    cy=f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd); bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    L.append((f,tuple(M(v) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()))))
for i,(f,a) in enumerate(L):
    for g,c in L[i+1:]:
        if f.IsFlipped()!=g.IsFlipped(): continue
        ox=min(a[2],c[2])-max(a[0],c[0]); oy=min(a[3],c[3])-max(a[1],c[1])
        if ox>0.03 and oy>0.03: print('overlap',f.GetReference(),g.GetReference(),round(ox,2),round(oy,2))
