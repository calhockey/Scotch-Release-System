"""Import the routed session, stitch the ground pours, fill. Usage: finish.py board.kicad_pcb R.ses out.kicad_pcb"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a=sys.argv
import pcbnew, fanout, labels, pos
b=pcbnew.LoadBoard(a[1]); print('import',pcbnew.ImportSpecctraSES(b,a[2]))
print('stitch',fanout.stitch(b,pos.keep(),pitch=2.0))
print('no room for',labels.run(b))
note=pcbnew.PCB_TEXT(b); note.SetText('C19: bond the can to the board\nwith neutral-cure silicone'); note.SetLayer(pcbnew.F_Fab); note.SetTextSize(pcbnew.VECTOR2I(700000,700000)); note.SetTextThickness(100000)
note.SetPosition(pcbnew.VECTOR2I_MM(163.55,112.2)); b.Add(note)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(a[3])
# stackup: JLCPCB's standard 4-layer 1.6 mm build, JLC04161H-7628
M='(type "%s") (thickness %s) (material "FR4") (epsilon_r %s) (loss_tangent 0.02)'
L=[('F.SilkS','(type "Top Silk Screen")'),('F.Paste','(type "Top Solder Paste")'),('F.Mask','(type "Top Solder Mask") (thickness 0.015) (epsilon_r 3.8)'),('F.Cu','(type "copper") (thickness 0.035)'),
   ('dielectric 1',M%('prepreg',.2104,4.4)),('In1.Cu','(type "copper") (thickness 0.0152)'),('dielectric 2',M%('core',1.065,4.6)),('In2.Cu','(type "copper") (thickness 0.0152)'),('dielectric 3',M%('prepreg',.2104,4.4)),
   ('B.Cu','(type "copper") (thickness 0.035)'),('B.Mask','(type "Bottom Solder Mask") (thickness 0.015) (epsilon_r 3.8)'),('B.Paste','(type "Bottom Solder Paste")'),('B.SilkS','(type "Bottom Silk Screen")')]
s=open(a[3]).read(); assert '(stackup' not in s
s=s.replace('\n\t(setup\n','\n\t(setup\n\t\t(stackup\n'+''.join('\t\t\t(layer "%s" %s)\n'%l for l in L)+'\t\t\t(copper_finish "HAL lead-free")\n\t\t\t(dielectric_constraints no)\n\t\t)\n',1)
open(a[3],'w').write(s); b=pcbnew.LoadBoard(a[3]); b.Save(a[3]); assert '(stackup' in open(a[3]).read()
