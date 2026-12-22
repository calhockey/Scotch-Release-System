import pcbnew,sys
sys.path.insert(0,'/s/lay'); import fanout
b=pcbnew.LoadBoard('/s/work/Scotch.kicad_pcb')
print('import',pcbnew.ImportSpecctraSES(b,'/s/work/Scotch.ses'))
fp={f.GetReference():f for f in b.GetFootprints()}
c=fp['U2'].GetPosition(); ux,uy=pcbnew.ToMM(c.x),pcbnew.ToMM(c.y)
eb=b.GetBoardEdgesBoundingBox(); X0,Y0=pcbnew.ToMM(eb.GetLeft()),pcbnew.ToMM(eb.GetTop()); X1=pcbnew.ToMM(eb.GetRight())
import setup
keep=[(ux-10.6,uy-6.0,ux+10.6,uy+6.0),(X0,Y0,X1,Y0+6.6)]+[(hx-3.8,hy-3.8,hx+3.8,hy+3.8) for hx,hy in setup.HOLES]
print('stitch',fanout.stitch(b,keep))
import silk
print('hidden refs',silk.run(b))
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/s/work/routed/Scotch.kicad_pcb')
