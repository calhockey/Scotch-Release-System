import pcbnew,sys,json
P=json.load(open('/s/lay/pos.json'))
b=pcbnew.LoadBoard('/s/lay/src/Scotch.kicad_pcb')
mm=pcbnew.FromMM; V=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
b.SetCopperLayerCount(4)
for f in b.GetFootprints():
    r=f.GetReference()
    if r in P:
        x,y,rot=P[r][:3]
        f.SetOrientationDegrees(0); f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot)
    else: print('unplaced',r)
# outline
for d in list(b.GetDrawings()):
    if d.GetLayerName()=='Edge.Cuts': b.Remove(d)
X0,Y0,W,H,R=P['_board']
def seg(a,c):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
def arc(c,st,ang):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetCenter(V(*c)); s.SetStart(V(*st)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang,pcbnew.DEGREES_T)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
X1,Y1=X0+W,Y0+H
seg((X0+R,Y0),(X1-R,Y0)); seg((X1,Y0+R),(X1,Y1-R)); seg((X1-R,Y1),(X0+R,Y1)); seg((X0,Y1-R),(X0,Y0+R))
arc((X1-R,Y0+R),(X1-R,Y0),90); arc((X1-R,Y1-R),(X1,Y1-R),90); arc((X0+R,Y1-R),(X0+R,Y1),90); arc((X0+R,Y0+R),(X0,Y0+R),90)
b.Save('/s/work/Scotch.kicad_pcb')
import importlib.util
sys.path.insert(0,'/s/lay'); import setup
setup.run(b,X0,Y0,W,H)
b.Save('/s/work/Scotch.kicad_pcb')
