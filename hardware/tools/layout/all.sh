#!/bin/sh
set -e
cd /home/user/lay
python3 pos.py
cp pro.master /home/user/work/Scotch.kicad_pro
/home/user/kd sh -c "python3 place.py && python3 dsn.py" 2>&1 | grep -v "memory leak" | tail -8
cd /home/user/work && rm -f Scotch.ses
timeout ${FRT:-400} xvfb-run -a java -jar /home/user/fr19.jar -de Scotch.dsn -do Scotch.ses -mp ${MP:-25} -mt 1 > fr.log 2>&1 || true
grep -i "completed" fr.log | tail -2
cp /home/user/work/Scotch.kicad_pro /home/user/work/routed/
cd /home/user/lay && /home/user/kd sh -c "python3 imp.py && kicad-cli pcb drc --format json -o /s/work/routed/drc.json /s/work/routed/Scotch.kicad_pcb && python3 dump.py /s/work/routed/Scotch.kicad_pcb d2.json" 2>&1 | grep -v "memory leak"|tail -4
python3 drcsum.py
