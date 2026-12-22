#!/bin/sh
# Rebuild the receiver layout. Run inside the kicad/kicad:10.0 image with the repo at /repo.
#   run.sh prepare WORKDIR   -> WORKDIR/b.kicad_pcb and b.dsn
#   (outside) xvfb-run java -jar freerouting-1.9.0.jar -da -de b.dsn -do R.ses -mp 60 -mt 1 -oit 5
#   run.sh finish WORKDIR SES OUT.kicad_pcb
set -e
T=/repo/hardware/tools/receiver-layout; P=/repo/hardware/Receiver; W=$2
case $1 in
prepare)
  kicad-cli sch export netlist --format kicadxml -o $W/net.xml $P/Receiver.kicad_sch
  # the autorouter gets slightly thinner power tracks than the project classes; the main power runs are hand-routed in route.py
  python3 - $P/Receiver.kicad_pro $W/b.kicad_pro <<'X'
import json,sys
d=json.load(open(sys.argv[1])); w={'Battery':.4,'Power':.4,'Mid':.25}
for c in d['net_settings']['classes']: c['track_width']=w.get(c['name'],c['track_width'])
json.dump(d,open(sys.argv[2],'w'),indent=2)
X
  cp $W/b.kicad_pro $W/p.json; python3 $T/build.py $W/net.xml $W/b.kicad_pcb; cp $W/p.json $W/b.kicad_pro
  python3 $T/route.py $W/b.kicad_pcb;;
finish) python3 $T/finish.py $W/b.kicad_pcb $3 $4;;
esac
