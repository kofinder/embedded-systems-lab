from coursekit.sim_core import IsaacSession
with IsaacSession("20_prismatic_joint") as sim:
    sim.ground()
    sim.cube("Anchor",(0,0,1.0),0.35,(0.4,0.4,0.4),collision=True)
    sim.cube("Slider",(0.0,0.0,1.25),0.3,(0.2,0.8,0.5),dynamic=True,mass=0.3)
    sim.prismatic("LinearJoint","Anchor","Slider",axis="Z",limits=(-0.4,0.4))
    sim.step(120)
