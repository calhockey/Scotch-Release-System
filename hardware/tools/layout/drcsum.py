import json,collections,sys
d=json.load(open('/home/user/work/routed/drc.json'))
V=[v for v in d['violations'] if v['severity']=='error']
print(collections.Counter(v['type'] for v in V)); print('warnings',collections.Counter(v['type'] for v in d['violations'] if v['severity']!='error'))
print('unconnected',len(d['unconnected_items']))
if '-v' in sys.argv:
  for v in V: print(v['type'],'|',' || '.join(i['description']+' @'+str((round(i['pos']['x'],1),round(i['pos']['y'],1))) for i in v['items']))
  for u in d['unconnected_items']: print('UNC',' | '.join(i['description']+' @'+str((round(i['pos']['x'],1),round(i['pos']['y'],1))) for i in u['items']))
