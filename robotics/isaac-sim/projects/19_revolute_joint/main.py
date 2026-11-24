from coursekit.sim_core import IsaacSession
with IsaacSession("19_revolute_joint") as sim:
    sim.ground()
    sim.cube("Anchor",(0,0,1.5),0.25,(0.6,0.6,0.6),collision=True)
    sim.cube("Arm",(0.25,0,1.2),0.5,(0.1,0.4,0.9),dynamic=True,mass=0.7)
    sim.revolute("Shoulder","Anchor","Arm",axis="Y",limits=(-75,75))
    sim.step(180)
