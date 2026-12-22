import pcbnew
mm=pcbnew.FromMM; M=pcbnew.ToMM
def run(b):
    pads=[]
    for f in b.GetFootprints():
        for p in f.Pads():
            bb=p.GetBoundingBox(); pads.append((M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())))
    # other silk graphics (footprint outlines on silk)
    silk=[]
    for f in b.GetFootprints():
        for g in f.GraphicalItems():
            if g.GetLayer()==pcbnew.F_SilkS and g.GetClass()!='PCB_TEXT':
                bb=g.GetBoundingBox(); silk.append((M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())))
    eb=b.GetBoardEdgesBoundingBox(); E=(M(eb.GetLeft())+0.3,M(eb.GetTop())+6.8,M(eb.GetRight())-0.3,M(eb.GetBottom())-0.3)
    placed=[]; hidden=[]
    def inter(a,c,g=0.0): return not (a[2]+g<=c[0] or c[2]+g<=a[0] or a[3]+g<=c[1] or c[3]+g<=a[1])
    fps=sorted(b.GetFootprints(),key=lambda f:-M(f.GetBoundingBox(False,False).GetWidth()))
    for f in fps:
        t=f.Reference(); t.SetTextAngleDegrees(0)
        t.SetTextSize(pcbnew.VECTOR2I(mm(0.8),mm(0.8))); t.SetTextThickness(mm(0.15))
        cy=f.GetCourtyard(pcbnew.F_CrtYd)
        bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False,False)
        L,T,R,B=M(bb.GetLeft()),M(bb.GetTop()),M(bb.GetRight()),M(bb.GetBottom())
        cx,cy_=(L+R)/2,(T+B)/2
        ok=False
        for (x,y) in ((cx,T-0.55),(cx,B+0.55),(L-0.2-len(f.GetReference())*0.4,cy_),(R+0.2+len(f.GetReference())*0.4,cy_),(cx,cy_),(L,T-0.55),(R,T-0.55),(L,B+0.55),(R,B+0.55)):
            t.SetPosition(pcbnew.VECTOR2I(mm(x),mm(y)))
            tb=t.GetBoundingBox(); r=(M(tb.GetLeft()),M(tb.GetTop()),M(tb.GetRight()),M(tb.GetBottom()))
            if r[0]<E[0] or r[2]>E[2] or r[1]<E[1] or r[3]>E[3]: continue
            if any(inter(r,p,0.15) for p in pads): continue
            if any(inter(r,p,0.1) for p in placed): continue
            if any(inter(r,s,0.05) for s in silk): continue
            ok=True; placed.append(r); break
        if not ok:
            t.SetVisible(False); hidden.append(f.GetReference())
    return hidden
