"""Import the routed session, stitch the ground pours, fill. Usage: finish.py board.kicad_pcb R.ses out.kicad_pcb"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a=sys.argv
import pcbnew, fanout, labels, pos, eco
b=pcbnew.LoadBoard(a[1]); print('import',pcbnew.ImportSpecctraSES(b,a[2]))
eco.apply(b)
print('stitch',fanout.stitch(b,pos.keep(),pitch=2.0))
print('no room for',labels.run(b))
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(a[3])
