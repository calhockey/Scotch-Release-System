import pcbnew
b=pcbnew.LoadBoard('/s/work/Scotch.kicad_pcb')
for z in list(b.Zones()):
    if z.GetZoneName() in ('GND_top','GND_bot'): b.Remove(z)
print(pcbnew.ExportSpecctraDSN(b,'/s/work/Scotch.dsn'))
