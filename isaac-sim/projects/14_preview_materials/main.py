from coursekit.sim_core import IsaacSession
with IsaacSession("14_preview_materials") as sim:
    prim=sim.cube("PaintedPart",(0,0,0.8),0.55,(0.5,0.5,0.5))
    sim.preview_material(prim,"PaintRed",(0.9,0.1,0.1),0.25)
    sim.step(20)
