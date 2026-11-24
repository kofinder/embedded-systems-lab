from coursekit.sim_core import IsaacSession
with IsaacSession("24_semantic_metadata") as sim:
    target=sim.cube("TargetCup",(0.2,0,0.6),0.3,(0.9,0.6,0.1))
    target.CreateAttribute("custom:class",sim.Sdf.ValueTypeNames.String).Set("cup")
    target.CreateAttribute("custom:instance_id",sim.Sdf.ValueTypeNames.Int).Set(7)
    sim.step(10)
