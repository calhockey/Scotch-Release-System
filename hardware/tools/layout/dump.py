import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1])
M=pcbnew.ToMM
out={'fp':[],'rats':[],'edge':[],'tracks':[],'vias':[]}
for f in b.GetFootprints():
    cy=f.GetCourtyard(pcbnew.F_CrtYd)
    bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False)
    pads=[]
    for p in f.Pads():
        pb=p.GetBoundingBox()
        pads.append([p.GetNumber(),p.GetNetname(),M(pb.GetLeft()),M(pb.GetTop()),M(pb.GetRight()),M(pb.GetBottom())])
    out['fp'].append({'ref':f.GetReference(),'x':M(f.GetPosition().x),'y':M(f.GetPosition().y),
      'bb':[M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())],'pads':pads,'cy':cy.OutlineCount()>0})
for d in b.GetDrawings():
    if d.GetLayerName()=='Edge.Cuts':
        bb=d.GetBoundingBox(); out['edge'].append([M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())])
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': out['vias'].append([M(t.GetPosition().x),M(t.GetPosition().y),M(t.GetWidth(pcbnew.F_Cu))])
    else: out['tracks'].append([t.GetLayerName(),M(t.GetStart().x),M(t.GetStart().y),M(t.GetEnd().x),M(t.GetEnd().y),M(t.GetWidth()),t.GetNetname()])
json.dump(out,open(sys.argv[2],'w'))
