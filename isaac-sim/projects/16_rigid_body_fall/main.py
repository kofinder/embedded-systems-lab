from coursekit.sim_core import IsaacSession
with IsaacSession("16_rigid_body_fall") as sim:
    sim.ground()
    sim.cube("FallingCube",(0,0,2.0),0.35,(0.2,0.7,0.3),dynamic=True,mass=1.0)
    sim.step(180)
