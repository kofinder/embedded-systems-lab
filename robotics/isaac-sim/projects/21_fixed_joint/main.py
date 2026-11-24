from coursekit.sim_core import IsaacSession
with IsaacSession("21_fixed_joint") as sim:
    sim.ground()
    sim.cube("MainBody",(0,0,1.5),0.5,(0.4,0.5,0.8),dynamic=True,mass=2.0)
    sim.cube("Payload",(0.4,0,1.5),0.25,(0.9,0.7,0.2),dynamic=True,mass=0.3)
    sim.fixed("PayloadMount","MainBody","Payload")
    sim.step(120)
