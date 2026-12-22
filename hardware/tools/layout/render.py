import json,sys,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
d=json.load(open(sys.argv[1])); rats='norats' not in sys.argv; Z=[float(v) for v in sys.argv[3:7]] if len(sys.argv)>=7 else [98,154,98,186]
fig,ax=plt.subplots(figsize=(9,9*(Z[3]-Z[2])/(Z[1]-Z[0])),dpi=110)
for e in d['edge']: ax.add_patch(Rectangle((e[0],e[1]),e[2]-e[0],e[3]-e[1],fill=False,ec='k',lw=1))
for t in d['tracks']:
    col={'F.Cu':'#c33','B.Cu':'#33c'}.get(t[0],'#3a3')
    ax.plot([t[1],t[3]],[t[2],t[4]],color=col,lw=t[5]*4.5,solid_capstyle='round',alpha=.7)
for v in d['vias']: ax.add_patch(plt.Circle((v[0],v[1]),v[2]/2,color='#880'))
for f in d['fp']:
    b=f['bb']
    if f['ref']!='U1' or True:
        bb=b if f['ref']!='U1' else [b[0]+15,b[1]+15,b[2]-15,b[3]]
        ax.add_patch(Rectangle((bb[0],bb[1]),bb[2]-bb[0],bb[3]-bb[1],fill=False,ec='#999' if f['cy'] else 'orange',lw=.6))
    for p in f['pads']:
        col='#888' if p[1]=='GND' else '#d4a017'
        ax.add_patch(Rectangle((p[2],p[3]),p[4]-p[2],p[5]-p[3],color=col,alpha=.8,lw=0))
    ax.text(f['x'],f['y'],f['ref'],fontsize=6,ha='center',va='center',color='b',weight='bold')
if rats:
  from collections import defaultdict
  N=defaultdict(list)
  for f in d['fp']:
    for p in f['pads']:
      if p[1] and not p[1].startswith('unconnected') and p[1] not in ('GND',):
        N[p[1]].append(((p[2]+p[4])/2,(p[3]+p[5])/2))
  for n,pts in N.items():
    if len(pts)<2: continue
    inn=[pts[0]]; out=pts[1:]
    while out:
      best=min(((a,c) for a in inn for c in out),key=lambda t:(t[0][0]-t[1][0])**2+(t[0][1]-t[1][1])**2)
      ax.plot([best[0][0],best[1][0]],[best[0][1],best[1][1]],color='g',lw=.4); inn.append(best[1]); out.remove(best[1])
ax.set_xlim(Z[0],Z[1]); ax.set_ylim(Z[3],Z[2]); ax.set_aspect('equal'); ax.grid(alpha=.2)
ax.set_xticks(range(int(Z[0]),int(Z[1]),2 if Z[1]-Z[0]<40 else 5)); ax.set_yticks(range(int(Z[2]),int(Z[3]),2 if Z[1]-Z[0]<40 else 5)); ax.tick_params(labelsize=6)
plt.tight_layout(); plt.savefig(sys.argv[2])
